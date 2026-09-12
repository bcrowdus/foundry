# Guide 04: Data Access — SQLAlchemy ORM + PostgreSQL

## Scope

SQLAlchemy's async ORM as the default data access layer, PostgreSQL as the default database, and
Alembic for migrations.

**The default shape:** service functions that take an `AsyncSession` and use it directly. The
`AsyncSession` is your unit of work — it tracks changes and commits them as one transaction. A
Repository abstraction layer is available but is *not* the default; see the threshold at the bottom
of this guide.

---

## Base Entity

Every domain entity inherits from a shared `Entity` base carrying identity and audit timestamps.

```python
# app/shared/entity.py
from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Entity(Base):
    __abstract__ = True

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
```

`__abstract__ = True` tells SQLAlchemy this class maps no table of its own — subclasses inherit the
columns. `server_default=func.now()` puts timestamp generation in the database rather than the
application, so rows created by migrations or direct SQL get correct values too.

**Always use `DateTime(timezone=True)`.** A naive datetime column silently loses the offset and is
the single most common source of data corruption in this layer.

---

## Domain Entity

```python
# app/invoices/model.py
from decimal import Decimal
from datetime import date
from sqlalchemy import String, Numeric, Date
from sqlalchemy.orm import Mapped, mapped_column
from app.shared.entity import Entity


class Invoice(Entity):
    __tablename__ = "invoices"

    vendor: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    invoice_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_paid: Mapped[bool] = mapped_column(default=False, nullable=False)
    external_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)
```

**Use `Numeric` for money, never `Float`.** `Numeric` maps to Python's `Decimal` and stores exact
values; a binary float cannot represent `0.10` exactly and the error compounds across a sum.

The `Mapped[...]` annotation drives both the type checker and the column's nullability —
`Mapped[str | None]` and `nullable=True` must agree, or the two will disagree about reality.

---

## Session Setup

```python
# app/shared/database.py
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.shared.settings import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.database_url,   # postgresql+asyncpg://user:pass@host/dbname
    pool_size=10,
    max_overflow=20,
    echo=settings.debug,
)

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency — yields a session scoped to one request.

    The surrounding session.begin() commits on clean exit and rolls back on exception.
    """
    async with async_session_factory() as session:
        async with session.begin():
            yield session
```

Three settings that matter:

- **`postgresql+asyncpg://`** — the driver must be an async one. A sync driver (`psycopg2`) in an
  async application blocks the event loop and silently destroys concurrency.
- **`expire_on_commit=False`** — by default SQLAlchemy expires every object after commit, so the
  next attribute access triggers a fresh query. In an async context that lazy load raises. Turning
  it off lets you return ORM objects after the transaction closes.
- **`session.begin()`** — this context manager owns the transaction: commit on success, rollback on
  exception. You do not need a `try/except` here; `async with` already does it.

---

## Service Functions — Direct SQLAlchemy (Default)

Write service functions that take the session as their first parameter and use it directly. This is
readable, testable, and needs no extra abstraction layer.

```python
# app/invoices/service.py
from decimal import Decimal
from datetime import date
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.invoices.model import Invoice


async def get_invoice(session: AsyncSession, invoice_id: UUID) -> Invoice | None:
    return await session.get(Invoice, invoice_id)


async def get_unpaid_invoices(session: AsyncSession) -> list[Invoice]:
    result = await session.execute(
        select(Invoice)
        .where(Invoice.is_paid.is_(False))
        .order_by(Invoice.invoice_date)
    )
    return list(result.scalars().all())


async def get_invoices_for_period(
    session: AsyncSession, start: date, end: date
) -> list[Invoice]:
    result = await session.execute(
        select(Invoice).where(Invoice.invoice_date.between(start, end))
    )
    return list(result.scalars().all())


async def create_invoice(
    session: AsyncSession,
    vendor: str,
    amount: Decimal,
    invoice_date: date,
) -> Invoice:
    if not vendor:
        raise ValueError("vendor is required")
    if amount <= Decimal("0"):
        raise ValueError("amount must be positive")

    invoice = Invoice(vendor=vendor, amount=amount, invoice_date=invoice_date)
    session.add(invoice)
    await session.flush()   # assigns the id without committing
    return invoice


async def mark_paid(session: AsyncSession, invoice_id: UUID) -> Invoice | None:
    invoice = await session.get(Invoice, invoice_id)
    if invoice is None:
        return None
    invoice.is_paid = True
    return invoice
```

Three conventions in the above:

**`.is_(False)`, not `== False`.** A linter will flag `== False` as a comparison bug, and `not
Invoice.is_paid` does the wrong thing entirely — it evaluates the column object's truthiness in
Python rather than generating SQL.

**Service functions never commit.** `flush()` sends the INSERT and populates the primary key while
leaving the transaction open. The caller — `get_session()` — owns the commit. This is what makes two
service calls in one request atomic.

**`mark_paid` never calls `save`.** The session tracks the loaded object; mutating an attribute is
enough for SQLAlchemy to emit the UPDATE at flush time. There is no explicit save step.

---

## Relationships and the N+1 Problem

Lazy loading is the default, and in async code it *raises* rather than silently querying — which is
a feature. You must state up front what you intend to load.

```python
from sqlalchemy.orm import relationship, selectinload

class Invoice(Entity):
    __tablename__ = "invoices"
    line_items: Mapped[list["LineItem"]] = relationship(back_populates="invoice")


# Bad — lazy load inside a loop is N+1 (and raises in async)
invoices = await get_unpaid_invoices(session)
for invoice in invoices:
    total = sum(item.amount for item in invoice.line_items)   # one query per invoice

# Good — eager load in the original query
result = await session.execute(
    select(Invoice)
    .where(Invoice.is_paid.is_(False))
    .options(selectinload(Invoice.line_items))
)
```

Use `selectinload` for collections (a second query with `IN`) and `joinedload` for many-to-one
(a `LEFT JOIN`). `selectinload` avoids the row multiplication that `joinedload` causes on
collections.

---

## FastAPI Integration

```python
# app/invoices/router.py
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.database import get_session
from app.invoices import service
from app.invoices.schemas import InvoiceResponse, CreateInvoiceRequest

router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: UUID,
    session: AsyncSession = Depends(get_session),
) -> InvoiceResponse:
    invoice = await service.get_invoice(session, invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return InvoiceResponse.from_entity(invoice)


@router.post("/", response_model=InvoiceResponse, status_code=201)
async def create_invoice(
    request: CreateInvoiceRequest,
    session: AsyncSession = Depends(get_session),
) -> InvoiceResponse:
    invoice = await service.create_invoice(
        session,
        vendor=request.vendor,
        amount=request.amount,
        invoice_date=request.invoice_date,
    )
    return InvoiceResponse.from_entity(invoice)
```

---

## Raw SQL — When the ORM Adds Friction

Use `text()` for CTEs, window functions, aggregations across many joins, or PostgreSQL-specific
operations. This is not a defeat; expressing a reporting query in ORM syntax is often less readable
than the SQL it generates.

```python
from sqlalchemy import text

async def get_payment_summary(session: AsyncSession, year: int) -> list[dict]:
    result = await session.execute(
        text("""
            SELECT
                vendor,
                COUNT(*) AS invoice_count,
                SUM(amount) AS total_amount,
                SUM(CASE WHEN is_paid THEN amount ELSE 0 END) AS paid_amount
            FROM invoices
            WHERE EXTRACT(YEAR FROM invoice_date) = :year
            GROUP BY vendor
            ORDER BY total_amount DESC
        """),
        {"year": year},
    )
    return [dict(row._mapping) for row in result]
```

**Always bind parameters** (`:year` plus a params dict). Never build SQL with f-strings or
`%`-formatting — that is SQL injection, and it applies to raw `text()` exactly as it does anywhere
else.

---

## Migrations with Alembic

```bash
# Setup once
alembic init alembic

# Generate after model changes
alembic revision --autogenerate -m "add invoices table"

# Apply
alembic upgrade head

# Roll back one step
alembic downgrade -1
```

**Always read the generated migration before applying it.** `--autogenerate` compares model metadata
to the live schema and gets several things wrong on a regular basis: it does not detect column
renames (it emits a drop plus an add, which loses the data), it often misses server-default and type
changes, and it will not create indexes you did not declare on the model.

---

## When to Add a Repository Layer

The Repository abstraction earns its complexity when:

- You need an **in-memory fake** for tests — not just a mock, but a working implementation you can
  assert against, so business logic can be tested with no database at all.
- The team is large enough that **explicit interface contracts** between layers carry their weight.
- You genuinely need to **swap the data store**.

For small teams and single-datastore applications: skip it. The session from `Depends(get_session)`
is your unit of work, and service functions are your queries. Adding a repository that only forwards
to the session is indirection without a payoff.

---

## PostgreSQL Quick Reference

| Feature | SQLAlchemy approach |
|---|---|
| UUID primary keys | `mapped_column(primary_key=True, default=uuid4)` |
| Timezone timestamps | `DateTime(timezone=True)` — always; never naive datetimes |
| Money | `Numeric(10, 2)` → `Decimal`; never `Float` |
| JSON / JSONB | `from sqlalchemy.dialects.postgresql import JSONB` |
| Upsert | `from sqlalchemy.dialects.postgresql import insert` → `.on_conflict_do_update(...)` |
| Enum | `mapped_column(Enum(MyEnum))` with a Python `enum.Enum` |
| Array | `from sqlalchemy.dialects.postgresql import ARRAY` |
| Case-insensitive text | `CITEXT` extension, or a functional index on `lower(col)` |
| Full-text search | `func.to_tsvector` / `func.plainto_tsquery` with a GIN index |
