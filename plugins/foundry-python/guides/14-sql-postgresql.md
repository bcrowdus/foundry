# Guide 14: SQL and PostgreSQL

## Scope

PostgreSQL behaviour that the access layer does not abstract away — correctness concerns that hold
whether you reach the database through the ORM, through SQLAlchemy Core, or through raw `text()`.

[04-data-access.md](04-data-access.md) chooses the *layer*. This guide covers what the database
itself does regardless of that choice: how values reach it safely, how money survives the round
trip, who owns the commit, what an upsert means, and where an invariant belongs.

**The rule that shapes everything below: the database is a participant, not a persistence
mechanism.** A constraint it enforces holds for every writer — your endpoint, a migration, a
colleague at a `psql` prompt, a job you have not written yet. A rule enforced only in Python holds
for exactly the traffic that came through your code.

---

## Parameters Are a Law, Not a Guide

**Values travel as bind parameters. Always. No exceptions.**

```python
# Good — the value never touches the SQL string
await session.execute(
    text("SELECT * FROM invoices WHERE vendor = :vendor AND status = :status"),
    {"vendor": vendor, "status": status},
)

# Bad — even when the value "obviously" came from an enum
await session.execute(
    text(f"SELECT * FROM invoices WHERE vendor = '{vendor}'")
)
```

Named placeholders (`:vendor`) with a dict, not positional `?`. The named form survives a query
being reordered or extended; the positional form silently shifts every value when someone inserts a
clause.

"It came from an enum" is not an argument. Enums get widened, values get read from config, and the
call site three refactors from now is not the one you are looking at. The rule holds with no
carve-out precisely so nobody has to evaluate the carve-out under time pressure.

### The one narrow exception: composing identifiers

Sharing a SQL fragment across several queries sometimes means interpolating a **column or table
name** — an identifier, not a value:

```python
def spent_from_ledger(invoice_ref: str, period_ref: str) -> str:
    """Build the shared spend expression. Both arguments are SQL identifiers.

    Callers pass either the literal text of a bind parameter (":invoice_id") or a
    correlated column from the enclosing statement ("i.id") — never a request value.
    """
    if not invoice_ref or not period_ref:
        raise ValueError("both references are required")
    return f"""
        SELECT COALESCE(SUM(li.amount), 0)
        FROM line_items li
        WHERE li.invoice_id = {invoice_ref} AND li.period = {period_ref}
    """
```

**The test is: are you interpolating an identifier you wrote, or a value someone sent you?** If
there is any path from an HTTP request to that string, it is a value and it binds. The values being
compared still travel as parameters even here — only the identifier is composed.

Guard the contract in the function, as above. An empty string interpolated into SQL produces a
syntax error at runtime rather than at the call site, and the traceback points at the wrong place.

### Sharing a fragment has a cost — name it before you pay it

The reason to share is staleness: three hand-copied SQL blocks that *happen* to agree today will
not agree after the fourth edit, and nothing fails when they diverge. The cost is that a bug in a
shared expression makes the writer and the checker agree and both be wrong.

**If you share the expression, keep one hand-written second opinion** — typically a test that
recomputes the same value independently rather than importing the shared fragment. That duplication
is deliberate. Do not "simplify" it away; it is the only thing standing between a wrong expression
and a green suite.

---

## Money

**Every monetary column is `NUMERIC(10, 2)`** — `Numeric(10, 2)` on the model, `Decimal` in Python.
Never `Float`, never `REAL`, never `DOUBLE PRECISION`.

```python
# Good — the exact decimal literal reaches Postgres
await session.execute(
    text("INSERT INTO line_items (invoice_id, amount) VALUES (:invoice_id, :amount)"),
    {"invoice_id": invoice_id, "amount": str(amount)},
)

# Bad — hands Postgres whatever the nearest binary double is
    {"invoice_id": invoice_id, "amount": float(amount)},
```

**Bind a `Decimal` as `str(...)`, not as a float.** `str(Decimal("12.34"))` gives Postgres the exact
literal `12.34`. `float(Decimal("12.34"))` gives it `12.339999999999999857891452847979962825775146484375`,
which rounds back to `12.34` often enough that the bug survives review and shows up as a one-cent
discrepancy in a total six months later.

The ORM path handles this for you when the column is `Numeric` and the attribute is a `Decimal` —
the trap is specific to hand-written `text()` calls, which is where money most often gets bound
because aggregate queries are where the ORM stops being the readable option.

### Scale is not the same as value

`COALESCE(SUM(amount), 0)` over an empty set returns an *unscaled* integer zero, while the stored
column is `NUMERIC(10, 2)`. Postgres compares those numerically equal. So do two `Decimal`s
differing only in scale:

```python
Decimal("0") == Decimal("0.00")     # True  — numeric comparison
str(Decimal("0")) == str(Decimal("0.00"))   # False — string comparison
```

Compare amounts numerically, never by their string form, and be explicit in an assertion about
which you mean. This is the failure that turns "the test is flaky" into a week of confusion.

---

## Transactions and the Session Lifecycle

**Decide who owns the commit, and write it down.** The two workable arrangements:

| Arrangement | Commit lives in | Suits |
|---|---|---|
| **Session-scoped** (default) | The dependency that yields the session, on clean exit | Web handlers where one request is one transaction |
| **Caller-owned** | Each write path, explicitly | Workers, batch jobs, anything doing several independent units of work per session |

Whichever you pick, the dangerous arrangement is the third one nobody chose: a session dependency
that closes without committing, and write paths that assume something else committed for them.

> **A write with no commit is a no-op that returns 200.** It is the most expensive mistake available
> in this layer, because nothing errors, no test that mocks the session catches it, and the endpoint
> reports success.

If the session dependency does not commit, say so in its docstring. That one sentence is what stops
the next writer from guessing.

### Roll back before reusing a session that hit an error

```python
try:
    await session.execute(stmt)
    await session.commit()
except IntegrityError:
    await session.rollback()   # required before any further statement
    raise InvoiceAlreadyExists(invoice_number) from None
```

A session that has hit a database error is unusable until it is rolled back. Statements issued
after the error fail with a message about the *previous* failure — which sends the reader to the
wrong query entirely.

---

## Upserts — `DO UPDATE` and `DO NOTHING` Carry Meaning

`ON CONFLICT` against the natural unique key. The two branches are not interchangeable, and the
difference is product behaviour, not style:

```sql
-- Setting a value: last write wins
INSERT INTO invoice_totals (invoice_id, period, amount)
VALUES (:invoice_id, :period, :amount)
ON CONFLICT (invoice_id, period)
DO UPDATE SET amount = EXCLUDED.amount;
```

```sql
-- Seeding at creation: never clobber a value a human already set
INSERT INTO invoice_totals (invoice_id, period, amount)
VALUES (:invoice_id, :period, 0)
ON CONFLICT (invoice_id, period) DO NOTHING;
```

**State which one you mean, in a comment, whenever the endpoint name does not make it obvious.**
That comment is the only thing separating "idempotent seeding" from "silently discards the user's
edit every time the job re-runs" — and the two are indistinguishable in a passing test suite.

Through the ORM, the same choice is
`insert(...).on_conflict_do_update(...)` versus `.on_conflict_do_nothing(...)` from
`sqlalchemy.dialects.postgresql`.

---

## Invariants Belong in the Database

An invariant enforced in Python holds for traffic that came through your code. The same invariant
as a constraint holds for every writer, forever. Prefer the second, and reach for these in order:

| Mechanism | Use for |
|---|---|
| `CHECK` constraint | A rule about one row, expressible as an expression |
| `UNIQUE` / composite `UNIQUE` | A natural key — also what `ON CONFLICT` targets |
| `FOREIGN KEY` with an explicit `ON DELETE` | A relationship, plus what happens when the parent goes |
| **Generated column** (`GENERATED ALWAYS AS ... STORED`) | A value derived from other columns in the same row |
| Trigger | A rule spanning rows or tables that no constraint can express |

**Never write a generated column.** It has no assignable value; an `UPDATE` naming it is an error,
not a slow path. Write the inputs and let the derived value follow.

**Reach for a trigger last.** It is the only mechanism here that runs code you cannot see from the
query, which makes it the hardest to debug — but it is the right answer when a rule spans rows and
the alternative is trusting every future writer to remember it.

### Mirror a constraint in the API for the error message, not for the enforcement

```python
def assert_invoice_not_already_paid(invoice: Invoice) -> None:
    """Raise 409 if the invoice is already paid.

    The database refuses this too, via ck_invoices_single_payment, which is what makes
    the rule hold for a psql session and every future writer. This guard exists so the
    API answers with a readable 409 instead of surfacing an IntegrityError as a 500.
    """
    if invoice.paid_at is not None:
        raise InvoiceAlreadyPaid(invoice.id)
```

That docstring states the division of labour exactly. **The constraint is the enforcement; the
guard is the user experience.** Writing the guard and skipping the constraint gets you a rule that
holds only for traffic you anticipated.

---

## Schema Changes

**If the project keeps a baseline schema file alongside its migrations, both change together, every
time.** A numbered migration for the delta, and the baseline that a fresh database is built from.
When those drift, continuous integration validates a database nobody runs — and it stays green
while doing it.

Projects using Alembic autogeneration have the same obligation in a different shape: read the
generated migration before applying it. See
[04-data-access.md](04-data-access.md#migrations-with-alembic) for what `--autogenerate` reliably
gets wrong.

**Migrations reach an environment by deploying to it, never by hand.** A runner that applies each
file exactly once and records which ones ran is the minimum; applying one manually to fix an
environment puts that environment in a state no other environment will ever reach.

Two details worth deciding once and documenting:

- **Where the tracking table is defined.** One owner for its shape and its checksum algorithm, or
  the definition and the runner drift apart — which is the exact failure the runner exists to
  prevent.
- **What the runner is written in.** A shell script wrapping `psql` requires a Postgres client in
  whatever image runs the migration step. Application images frequently ship without one.

---

## Connection Pooling

```python
engine = create_async_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=2,
    pool_timeout=30,
    pool_recycle=1800,
)
```

- **Size the pool against the database's limit, not against hoped-for throughput.** Workers ×
  pool size × instances is the number that has to stay under `max_connections`. Without a pooler
  (PgBouncer or equivalent) in front, that ceiling arrives quickly.
- **Do not raise these numbers to fix a slowness you have not measured.** Connection exhaustion and
  slow queries present identically from the application side, and only one of them is fixed by a
  bigger pool.
- **`pool_recycle` matters behind a proxy or load balancer**, which will drop idle connections
  without telling the client. Recycling below that idle timeout turns a confusing intermittent
  error into nothing at all.

**For bulk inserts, pass a list of parameter dicts to a single `execute` rather than looping.**
One round trip instead of one per row. The difference is invisible against a local socket and
dominates everything else across a network — an import that takes a second locally can take two
minutes against a remote database, entirely in round-trip latency.

---

## Testing Against PostgreSQL

**Run the suite against a real PostgreSQL, not SQLite and not a mock.** Generated columns, triggers,
`ON CONFLICT`, `NUMERIC` scale behaviour, and array and JSONB operators are exactly what a
substitute database gets wrong, and if you have followed this guide they are exactly what your
correctness now rests on.

```bash
docker compose up -d
pytest
```

Create a template database once, clone it per test process, and drop the clone afterwards — that is
what lets two runs overlap without one seeing the other's rows.

**A test that proves a database rule must exercise the database rule.** Asserting that your Python
guard raises 409 does not prove the constraint exists; it proves the guard exists. Write the
statement the constraint should reject and assert that the database rejects it.

> **Make the suite refuse to run against a remote host.** A test run pointed at a shared database
> can delete rows and fail nothing — deleted rows raise no assertion. Check the host in a
> session-scoped fixture and abort unless it is local, with an override that has to be set
> deliberately.

---

## What Not To Do

| Do not | Because |
|---|---|
| Build SQL by string-formatting a request value | SQL injection. The rule has no exception — see the identifier case above for the one thing that is not a value |
| Bind a monetary amount as a `float` | Binary floating point cannot represent most two-decimal amounts, and the error is small enough to survive review |
| Compare amounts by their string form | `Decimal("0")` and `Decimal("0.00")` are equal numerically and different as strings |
| Write to a generated column | It has no assignable value; the statement is an error |
| Assume something else committed | A write with no commit returns success and does nothing |
| Reuse a session after an `IntegrityError` without rolling back | Every later statement fails with a message about the earlier one |
| Raise the pool size to fix slowness | Measure first. Exhaustion and slow queries look identical from the application |
| Enforce an invariant only in application code | It then holds for your endpoint and nothing else |
| Repair a detected data inconsistency in place | A sweep that reports drift and never repairs it keeps the evidence long enough to explain the cause. Repairing clears it before anyone asks why |

---

## Related

- [04-data-access.md](04-data-access.md) — choosing the access layer; SQLAlchemy ORM, Alembic, N+1
- [08-testing.md](08-testing.md) — pytest fixtures, and the unit/integration split this guide's
  database tests fall on the far side of
- [01-style.md](01-style.md) — guard clauses, named constants, exception discipline
- [12-tooling.md](12-tooling.md) — ruff and pyright configuration
