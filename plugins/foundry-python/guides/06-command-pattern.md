# Guide 06: Command Intent Pattern

## Scope

Expressing "a thing the system can be asked to do" as a named, typed, validated object — and the
threshold at which that needs a formal CommandBus behind it.

**The default:** a Pydantic model named after the intent, plus a single async service function that
carries it out. That gives you single responsibility, testability, validation at the boundary, and a
named intent that shows up in stack traces and logs — with none of the ceremony of a bus.

The full CommandBus is an escalation path, not a starting point.

---

## The Lightweight Version (Default)

A well-named Pydantic model communicates intent. A focused async function handles it.

```python
# app/invoices/commands.py
from decimal import Decimal
from datetime import date
from uuid import UUID
from pydantic import BaseModel, Field


class MatchReceiptToInvoiceCommand(BaseModel):
    receipt_id: UUID
    external_transaction_id: str
    amount: Decimal = Field(gt=0)
    payment_date: date


class PushInvoiceToTrackerCommand(BaseModel):
    invoice_id: UUID
    board_id: str
    group_id: str


class MarkInvoicePaidCommand(BaseModel):
    invoice_id: UUID
    payment_reference: str
```

Name commands as **imperative verb phrases** — `MatchReceiptToInvoice`, not `ReceiptMatcher` or
`MatchData`. The name is the documentation, and it is what you will read in a log line six months
from now.

Put validation that belongs to the *shape* of the request in the model (`Field(gt=0)`,
`min_length`); leave validation that requires the database (does this invoice exist? is it already
paid?) to the service function. Pydantic cannot see your data, only your types.

```python
# app/invoices/service.py
from sqlalchemy.ext.asyncio import AsyncSession
from app.invoices.commands import (
    MatchReceiptToInvoiceCommand,
    PushInvoiceToTrackerCommand,
)
from app.invoices.model import Invoice, ReimbursementDocument
from app.invoices.exceptions import InvoiceNotFoundError
from app.integrations.tracker import TrackerClient


async def match_receipt_to_invoice(
    command: MatchReceiptToInvoiceCommand,
    session: AsyncSession,
) -> ReimbursementDocument:
    """Find the matching invoice and create the reimbursement document.

    Raises InvoiceNotFoundError when no invoice matches the receipt.
    """
    invoice = await _find_matching_invoice(session, command)
    if invoice is None:
        raise InvoiceNotFoundError(command.receipt_id)

    document = ReimbursementDocument(
        invoice_id=invoice.id,
        receipt_id=command.receipt_id,
        amount=command.amount,
    )
    session.add(document)
    return document


async def push_invoice_to_tracker(
    command: PushInvoiceToTrackerCommand,
    session: AsyncSession,
    tracker_client: TrackerClient,
) -> str:
    """Push an invoice to the external tracker. Returns the created item ID."""
    invoice = await session.get(Invoice, command.invoice_id)
    if invoice is None:
        raise InvoiceNotFoundError(command.invoice_id)

    item_id = await tracker_client.create_item(
        board_id=command.board_id,
        group_id=command.group_id,
        name=invoice.vendor,
        amount=invoice.amount,
    )
    invoice.external_ref = item_id
    return item_id
```

`TrackerClient` here is a `Protocol` the service depends on without knowing it is HTTP — see
[13-http-clients.md](13-http-clients.md) for building one.

Note there is no re-check of `command.amount > 0` in the service function — the model already
guaranteed it. Duplicating a Pydantic constraint in the body means one of the two will eventually
drift.

---

## FastAPI Integration

The command model doubles as the request body schema. FastAPI parses and validates it before your
function is entered, and it appears in the generated OpenAPI document for free.

```python
# app/invoices/router.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.database import get_session
from app.invoices.commands import MatchReceiptToInvoiceCommand
from app.invoices import service

router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.post("/match-receipt", status_code=201)
async def match_receipt(
    command: MatchReceiptToInvoiceCommand,
    session: AsyncSession = Depends(get_session),
) -> MatchReceiptResponse:
    document = await service.match_receipt_to_invoice(command, session)
    return MatchReceiptResponse(document_id=document.id)
```

**When the command should not be the HTTP body:** if the request carries fields the caller must not
control — a tenant ID from the auth token, a server-side timestamp — keep a separate request schema
and build the command inside the handler. Binding the command straight to the body in that case
lets a caller set fields you never intended to expose.

---

## Result Model (Optional)

When a service function can fail in a way that is a normal business outcome rather than an error,
returning a result communicates that better than raising.

**The distinction:** raise for what the caller cannot anticipate (the database is down, the invoice
genuinely does not exist). Return a result for outcomes the caller is expected to handle (already
paid, outside the approval window). Exceptions for control flow that the caller *always* catches is
just a slower `if`.

```python
# app/shared/result.py
from dataclasses import dataclass


@dataclass(frozen=True)
class Result:
    success: bool
    error: str | None = None

    @classmethod
    def ok(cls) -> "Result":
        return cls(success=True)

    @classmethod
    def fail(cls, reason: str) -> "Result":
        return cls(success=False, error=reason)
```

```python
async def mark_invoice_paid(
    command: MarkInvoicePaidCommand,
    session: AsyncSession,
) -> Result:
    invoice = await session.get(Invoice, command.invoice_id)
    if invoice is None:
        return Result.fail(f"Invoice {command.invoice_id} not found")
    if invoice.is_paid:
        return Result.fail("Invoice is already paid")

    invoice.is_paid = True
    invoice.payment_reference = command.payment_reference
    return Result.ok()
```

For a result that carries a value, make it generic so the payload stays typed:

```python
from typing import Generic, TypeVar

T = TypeVar("T")

@dataclass(frozen=True)
class Result(Generic[T]):
    success: bool
    value: T | None = None
    error: str | None = None
```

---

## Testing

Typed command models plus injected dependencies make these tests short.

```python
# tests/invoices/test_service.py
import pytest
from unittest.mock import AsyncMock
from decimal import Decimal
from datetime import date
from uuid import uuid4
from pydantic import ValidationError
from app.invoices.commands import MatchReceiptToInvoiceCommand
from app.invoices.exceptions import InvoiceNotFoundError
from app.invoices import service


@pytest.fixture
def session() -> AsyncMock:
    return AsyncMock()


def _command() -> MatchReceiptToInvoiceCommand:
    return MatchReceiptToInvoiceCommand(
        receipt_id=uuid4(),
        external_transaction_id="TXN123",
        amount=Decimal("250.00"),
        payment_date=date(2025, 3, 1),
    )


async def test_match_receipt_raises_when_invoice_not_found(session: AsyncMock) -> None:
    session.get.return_value = None

    with pytest.raises(InvoiceNotFoundError):
        await service.match_receipt_to_invoice(_command(), session)


def test_command_rejects_non_positive_amount() -> None:
    with pytest.raises(ValidationError):
        MatchReceiptToInvoiceCommand(
            receipt_id=uuid4(),
            external_transaction_id="TXN123",
            amount=Decimal("0"),
            payment_date=date(2025, 3, 1),
        )
```

The second test is the one people skip. Validation living in the model is only trustworthy if
something asserts it, and it is far cheaper to test there than through the service.

Note the fixed `date(2025, 3, 1)` rather than `date.today()` — a test whose input changes daily
eventually fails on a boundary you did not think about.

---

## Escalation: When to Add a Formal CommandBus

Add the bus when at least one of these is true:

| Signal | Why the bus helps |
|---|---|
| **Multiple independent handlers** per command — business logic, audit log, event publisher, each its own class | The bus fans out; without it, one function calls all three and owns all three reasons to change |
| **Deferred or queued execution** — submitted now, run later | The command must be a serializable value, separate from its execution |
| **Undo / redo** | Requires commands to be reified objects with an inverse |
| **Large team** | Explicit registration makes handler ownership discoverable |

```python
# Full CommandBus — only when the above applies
from typing import Protocol
from app.shared.result import Result
from app.shared.exceptions import CommandHandlerNotFoundError


class Command(Protocol):
    ...


class CommandHandler(Protocol):
    async def execute(self, command: Command) -> Result: ...


class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[type, list[CommandHandler]] = {}

    def register(self, command_type: type, handler: CommandHandler) -> None:
        self._handlers.setdefault(command_type, []).append(handler)

    async def submit(self, command: Command) -> list[Result]:
        handlers = self._handlers.get(type(command), [])
        if not handlers:
            raise CommandHandlerNotFoundError(type(command))
        return [await handler.execute(command) for handler in handlers]
```

**The cost the bus imposes**, so the trade is explicit: you lose static traceability. "Find all
references" no longer answers "what runs when this command is submitted", the type checker cannot
verify that a handler matches its command, and a stack trace goes through the bus rather than from
caller to callee. That is a real price, and it is worth paying only when fan-out or deferral is a
genuine requirement.

If you adopt the bus, dispatch runs handlers sequentially above and lets the first failure abort the
rest. Decide deliberately whether a failing audit handler should prevent the business handler's work
from being reported — and if not, gather results instead of letting the exception propagate.
