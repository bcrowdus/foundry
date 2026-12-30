# Quick Reference

The whole standard, condensed. Read it start to finish in one sitting; come back to it with Ctrl-F.

**This file states the rules. The guides explain why.** When you want the reasoning, the trade-offs,
or the threshold for doing something differently, follow the link at the end of each section — the
guide is always the authority.

Each section ends with **Traps**: things that are silently wrong. No error, no warning, correct-looking
code that does the wrong thing. These are where the time goes.

---

## 1. Style

- Type hints on **every** signature — parameters and return, including `-> None`.
- `snake_case` for functions and variables, `PascalCase` for classes, `UPPER_SNAKE` for constants.
- **No `I` prefix on interfaces.** The abstraction gets the plain name: `UserRepository` (Protocol),
  `PostgresUserRepository` (implementation).
- **No `_async` suffix.** `async def` is already the marker.
- Guard clauses at the top; never nest the happy path.
- Accept the widest type, return the narrowest: take `Iterable[User]`, return `list[User]`.
- Aim for ≤2 positional parameters. More than that, bundle into a dataclass or Pydantic model.
- Any literal carrying meaning becomes a named constant or an `Enum`.
- Group modules **by domain** (`users/`, `orders/`), never by type (`models/`, `services/`).
- Absolute imports only. Never `from x import *`.

```python
# Bad
def calc(x, y):
    if x is not None:
        if y > 50:
            return process(x, y)
    return None

# Good
MAX_THRESHOLD: Final[int] = 50

def calculate_discount(base_price: Decimal, quantity: int) -> Decimal | None:
    if base_price is None:
        raise ValueError("base_price is required")
    if quantity <= MAX_THRESHOLD:
        return None
    return process(base_price, quantity)
```

### Traps

**Mutable default arguments.** The default is created **once**, at definition time, and shared by
every call. This is the single most common latent bug in Python.

```python
def add(item: str, items: list[str] = []) -> list[str]:   # BUG — shared across calls
def add(item: str, items: list[str] | None = None) -> list[str]:   # correct
```

**The same trap in dataclasses.** `id: UUID = uuid4()` gives every instance the *same* UUID. Use
`field(default_factory=uuid4)`.

**`except:` catches `KeyboardInterrupt` and `SystemExit`** — your process becomes unkillable. Always
name the exception type. A broad `except Exception` is fine at a process boundary (request handler,
worker loop), a defect mid-logic.

**`raise NewError(...)` without `from exc`** discards the original cause into a footnote.

→ [01-style.md](01-style.md)

---

## 2. SOLID

- **SRP** — if describing it needs an "and", split it. Applies to modules, not just classes.
- **OCP** — add behavior by adding code. A `dict[str, Callable]` registry is often the whole pattern.
- **LSP** — keep inheritance 1–2 levels. Never raise a new exception type in an override.
- **ISP** — small `Protocol` classes. A class satisfies one by *having the methods*, no inheritance.
- **DIP** — receive dependencies through `__init__`; never construct them inside.

**Protocol vs. ABC:**

| | `Protocol` | `ABC` |
|---|---|---|
| Implementer must import it | No | Yes (must subclass) |
| Carries shared code | No | Yes |
| Checked at | Type-check time | Instantiation (runtime `TypeError`) |
| Use for | An injected dependency you fake in tests | A family sharing a real algorithm |

**Default to `Protocol`.** Reach for `ABC` when the base class has real code the subclasses reuse.

```python
class Notifier(Protocol):                      # the contract
    async def send(self, message: str) -> None: ...

class OrderService:                            # depends on the contract
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

class FakeNotifier:                            # satisfies it — inherits nothing
    async def send(self, message: str) -> None: ...
```

### Traps

**`isinstance(x, SomeProtocol)` raises** unless the Protocol is decorated `@runtime_checkable` — and
even then it only checks method *names*, not signatures.

**The tell for a DIP violation** is a test you can't write without a network connection.

→ [02-solid.md](02-solid.md)

---

## 3. Patterns

**Python already solves several of these.** Using the class-heavy form is a step backwards:

| Classic pattern | Python's answer |
|---|---|
| Singleton | A module-level object — modules execute once |
| Iterator | A generator (`yield`) |
| Strategy (single method) | A function passed as an argument |
| Command (simple dispatch) | `dict[str, Callable]` |
| Builder | Keyword arguments with defaults |
| Prototype | `copy.deepcopy` |

**Worth using:** Null Object (kills `if logger is not None` everywhere), Template Method (the main
reason to pick `ABC`), Query Object (when an entity has 3+ read queries), structural Decorator (for
caching or retry around an injected dependency).

**Ask "what problem does this solve *here*?" before applying any pattern.** If SOLID already solves
it, use SOLID.

```python
# Singleton — just use a module
# config.py
settings = Settings()        # instantiated exactly once, process-wide

# Strategy — just use a function
PricingStrategy = Callable[[Decimal, int], Decimal]

class OrderCalculator:
    def __init__(self, pricing: PricingStrategy) -> None:
        self._pricing = pricing
```

### Traps

**Over-application signals:** a `@classmethod create()` that only calls `__init__`; a Facade wrapping
exactly one class; an event bus with one publisher and one subscriber; an Adapter where a Protocol
already fits.

→ [03-patterns.md](03-patterns.md)

---

## 4. Data Access

- SQLAlchemy async ORM, PostgreSQL, Alembic for migrations.
- **Default shape:** service functions taking an `AsyncSession` as the first parameter. No repository
  layer until you need an in-memory fake or a second data store.
- The session **is** your unit of work.
- Service functions `flush()`, never `commit()` — the caller owns the transaction.
- Mutating a loaded object is enough; there is no `save()` step.
- `Numeric` for money, never `Float`.
- `DateTime(timezone=True)` on every timestamp column.

```python
async def create_invoice(session: AsyncSession, vendor: str, amount: Decimal) -> Invoice:
    if not vendor:
        raise ValueError("vendor is required")
    invoice = Invoice(vendor=vendor, amount=amount)
    session.add(invoice)
    await session.flush()        # assigns id; does NOT commit
    return invoice
```

### Traps

**`== False` in a filter is wrong, and `not Invoice.is_paid` is worse.** Use `.is_(False)` —
`not` evaluates the column object's truthiness in Python instead of generating SQL.

**Lazy loading raises in async.** Accessing `invoice.line_items` on an unloaded relationship fails at
runtime. Eager-load with `.options(selectinload(Invoice.line_items))`.

**`expire_on_commit=False` is required.** Otherwise every object is expired after commit and the next
attribute access triggers a lazy load — which raises, per above.

**A sync driver silently destroys concurrency.** It must be `postgresql+asyncpg://`.

**Always read a generated Alembic migration before applying it.** `--autogenerate` does not detect
column renames — it emits a drop plus an add, and the data is gone.

→ [04-data-access.md](04-data-access.md)

---

## 5. Dependency Injection

- Constructor injection. Never construct a concrete dependency inside the class using it.
- Parameter types are `Protocol`s, not concrete classes.
- **Web:** FastAPI `Depends()`. **Workers/CLI:** one composition root at the entry point.
- Only the composition root imports concrete implementations.
- A container (`dependency-injector`) is for when the composition root outgrows one screen.

**Lifetimes:**

| Lifetime | Mechanism | For |
|---|---|---|
| Per-process | Module-level object, or `@lru_cache` on a factory | Settings, engine, HTTP client |
| Per-request | `Depends()` with a generator | Database session |
| Per-use | Plain construction in a factory | Stateless services |

```python
@lru_cache                                   # per-process
def get_settings() -> Settings:
    return Settings()

async def get_session() -> AsyncGenerator[AsyncSession, None]:   # per-request
    async with async_session_factory() as session:
        async with session.begin():
            yield session
```

### Traps

**Getting the lifetime wrong is the main failure mode.** A per-process database session accumulates
state and eventually breaks; a per-request HTTP client throws away connection pooling.

**`logger: Logger = None` is a type error.** Write `logger: Logger | None = None`, then
`self._logger = logger or NullLogger()`.

**Dependencies are cached per request.** Three things declaring `Depends(get_session)` all get the
*same* session — that's what makes a request atomic.

→ [05-di-ioc.md](05-di-ioc.md)

---

## 6. Commands

- An operation = a Pydantic model named as an imperative verb phrase + one async service function.
- `MatchReceiptToInvoiceCommand`, not `ReceiptMatcher` or `MatchData`.
- Shape validation goes in the model (`Field(gt=0)`); data validation goes in the service.
- **Raise** for what the caller can't anticipate. **Return a `Result`** for expected business outcomes
  (already paid, outside the window).
- A CommandBus is an escalation, not a starting point — only for multi-handler fan-out, queuing, or
  undo.

```python
class MarkInvoicePaidCommand(BaseModel):
    invoice_id: UUID
    amount: Decimal = Field(gt=0)          # shape validation lives here

async def mark_invoice_paid(command: MarkInvoicePaidCommand, session: AsyncSession) -> Result:
    invoice = await session.get(Invoice, command.invoice_id)
    if invoice is None:
        return Result.fail("not found")
    if invoice.is_paid:
        return Result.fail("already paid")
    invoice.is_paid = True
    return Result.ok()
```

### Traps

**Don't re-check a Pydantic constraint in the function body.** The two copies will drift.

**Don't bind a command straight to the HTTP body when it contains server-controlled fields** — a
tenant ID or a timestamp the caller must not set. Use a separate request schema.

**The bus costs you static traceability.** "Find all references" stops answering "what runs when this
is submitted." Only pay that when fan-out is a real requirement.

→ [06-command-pattern.md](06-command-pattern.md)

---

## 7. Async

**The core idea:** async is concurrency on *one thread*, not parallelism. One event loop runs one
piece of Python at a time and switches only at an `await`. A blocking call holds the loop and stalls
every other request in the process.

- `async def` for all I/O: database, HTTP, queue, file.
- `asyncio.gather(...)` or `asyncio.TaskGroup` (3.11+) for concurrent work.
- Every outbound network call gets a timeout.
- `asyncio.Semaphore` to cap concurrency over a large list.
- `asyncio.to_thread(...)` for a blocking library; a process pool for CPU-bound work.

```python
# Sequential — sum of all three
user = await get_user(uid); orders = await get_orders(uid)

# Concurrent — slowest of the three
user, orders = await asyncio.gather(get_user(uid), get_orders(uid))
```

### Traps

**Calling an async function without `await` does nothing.** It builds a coroutine object and
discards it. The only signal is a `RuntimeWarning`.

**Bare `asyncio.create_task(...)` has two bugs:** the exception is never observed, and nothing holds
a reference so the task can be garbage-collected mid-flight. Keep a reference *and* add a done
callback.

**`time.sleep()`, `requests.get()`, and sync DB drivers freeze the entire application.**

**An `AsyncSession` is not safe to share across concurrent tasks.** One session per task.

**Never swallow `CancelledError`** — your tasks become unshutdownable. Re-raise it.

**A `Depends()` session is closed by the time a background task runs.** Pass IDs, open a fresh
session inside.

→ [07-async.md](07-async.md)

---

## 8. Testing

- pytest. Functions named `test_*`, plain `assert`, fixtures requested by parameter name.
- `AsyncMock(spec=Thing)` for async collaborators, `MagicMock(spec=Thing)` for sync.
- **Always pass `spec=`.**
- Test expected inputs and outputs first. Test an edge case only if it is likely or harmful enough
  to matter — see [08-testing.md](08-testing.md#what-to-test).
- One behavior per test. Arrange / Act / Assert, separated by blank lines.
- Mark integration tests and keep them out of the fast loop: `pytest -m "not integration"`.
- Isolate database tests with a rollback, not a delete.

```python
@pytest.fixture
def mock_repository() -> AsyncMock:
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = None
    return repository

async def test_create_user_fails_when_email_exists(service, mock_repository) -> None:
    mock_repository.get_by_email.return_value = User(email="d@e.com")

    result = await service.create(command)

    assert result.success is False
```

### Traps

**Without `spec=`, a typo passes silently.** `repository.get_by_idd.return_value = x` creates a new
attribute and your assertion passes against nothing.

**`assert_called_once` on an `AsyncMock` passes when nothing awaited the coroutine** — precisely the
bug you wanted to catch. Use `assert_awaited_once`.

**Patch where the name is *used*, not where it's defined.** If `app.users.service` does `from
app.email import send`, the target is `"app.users.service.send"`.

**`date.today()` in a test** eventually fails on a boundary you didn't consider. Use a fixed date.

**Coverage measures which lines ran, not whether anything verified them.**

→ [08-testing.md](08-testing.md)

---

## 9. FastAPI

**The core idea:** the type annotation *is* the specification. One annotated signature declares where
a value comes from, how it's validated, and what OpenAPI says.

- `APIRouter` per domain, with `prefix` and `tags`.
- Separate request and response schemas. **Never return the ORM entity.**
- Routers stay thin: parse, delegate, translate. Logic lives in the service.
- Services raise domain errors; registered exception handlers pick the status code.
- Bound `page_size` with `le=MAX_PAGE_SIZE`.
- `Settings(BaseSettings)` with no defaults on required fields — fail at startup, not at 3am.

```python
@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await service.get(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse.from_entity(user)
```

### Traps

**Route order matters.** `/users/me` must be declared *above* `/users/{user_id}`, or `me` gets parsed
as a UUID and 422s.

**`class Config: orm_mode = True` is Pydantic v1** and does nothing in v2. It's
`model_config = {"from_attributes": True}`.

**Returning the ORM entity leaks every new column into your API automatically** — including password
hashes.

**An unbounded `page_size` is a denial-of-service vector.**

**Clear `app.dependency_overrides` in fixture teardown.** `app` is module-level; an uncleared
override contaminates every later test.

→ [09-api-fastapi.md](09-api-fastapi.md)

---

## 10. Background Work

**The escalation ladder** — each rung buys durability at the cost of complexity. Start at the top.

| Rung | Mechanism | Survives restart? | Retries? |
|---|---|---|---|
| 1 | `BackgroundTasks` | No | No |
| 2 | `asyncio` task / polling loop | No | Only what you write |
| 3 | External orchestrator calling your API | Yes | Yes |
| 4 | Message broker | Yes | Yes, with backoff + dead-letter |

- Return **202**, not 200, when the response means "accepted, still working".
- Endpoints an orchestrator calls **must be idempotent** — retry is its job, so you *will* be called
  twice.
- Status codes carry meaning: 4xx = never retry, 5xx = retry.
- Webhooks: verify with `hmac.compare_digest`, acknowledge fast, process after.

### Traps

**A polling loop in-process breaks at two replicas** — both poll, everything processes twice.

**`except Exception` in a worker loop is correct** (one bad cycle mustn't kill the poller), but
`CancelledError` must be re-raised or shutdown hangs.

**`cancel()` only *requests* cancellation.** Await the task afterwards or shutdown is abrupt.

**`==` on a webhook secret is timing-attackable.** `hmac.compare_digest`.

**At-least-once delivery means handlers must be idempotent** — a message you already processed will
arrive again.

→ [10-messaging.md](10-messaging.md)

---

## 11. Code Review

**Suggest, never mandate.** Every item explains why and says explicitly when the code is fine as it
stands.

Order: **correctness → design → style → optional.** Never bury a bug under style feedback.

**Never raise what a tool should catch.** Formatting, import order, naming conventions — `ruff` owns
those.

**Top correctness checks:** swallowed exceptions, missing `await`, blocking call in async, SQL built
with f-strings, naive datetimes, N+1 queries, mutable defaults, unhandled `None`, `==` on a secret,
`float` for money.

**Design smells to name** (Fowler's *Refactoring*), each with a "leave it" case: Feature Envy, Data
Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Message Chains,
Temporary Field, widely shared mutable data, Refused Bequest, Duplicated Code. Suggest a refactoring
as its own commit, never mixed with a behaviour change.

**Construction checks** (McConnell's *Code Complete*): nesting past three levels, conditions that need
naming, variables declared far from their use, `if/elif` chains that should be a dict, `assert` on
outside data.

**Don't flag these — they're correct Python:**

| Looks wrong | Why it's fine |
|---|---|
| `items = []` in a function body | Only a bug as a *default parameter* |
| `for i, x in enumerate(...)` | Short loop names are idiomatic |
| No explicit `return None` | Implicit in Python |
| Module-level `settings`, `engine` | Modules are singletons — this is the Python way |
| `@dataclass` with no `__init__` | The decorator generates it |
| A module of functions with no class | A module is a fine unit of responsibility |
| A test double inheriting nothing | Structural typing — Protocols need no base class |
| A leading underscore instead of enforced privacy | The convention *is* the mechanism |

Always include a **Looks Good** section, and be specific in it.

→ [11-code-review.md](11-code-review.md)

---

## 12. Tooling

- `ruff format` + `ruff check` + `pyright`. Config in
  [templates/pyproject-tooling.toml](../templates/pyproject-tooling.toml).
- **pyright over mypy** because Pylance already runs pyright in VS Code — CI and editor agree.
- **ruff over pylint** — it ported the rules that matter, runs 10–100× faster, and formats too.
- Start pyright at `basic`; graduate to `strict` one rule at a time.
- Keep pyright *out* of pre-commit — it needs the full dependency set to be accurate.

**Two rules no tool can check: constructor injection and interface-first design.** That's where
review attention belongs.

### Traps

**Every test file lights up red** if you're missing the `S101` per-file ignore — `assert` is flagged
as a security issue by default.

**`= Depends(...)` trips `B008`** (function call in a default argument). Correct everywhere except
FastAPI. Ignore the rule, or use `Annotated[Service, Depends(get_service)]`.

**Unpinned tool versions turn CI red on a commit that changed nothing.**

→ [12-tooling.md](12-tooling.md)

---

## 13. HTTP Clients

**The rule that shapes everything: the caller must not know it's HTTP.** A service catching
`httpx.HTTPStatusError` has let the transport leak and can no longer be tested without one.

- `httpx` — sync and async, same API. `AsyncClient` in async code, `Client` in sync frameworks.
- **Protocol first**, then the HTTP implementation. Only that one module imports `httpx`.
- **One client per process** — it owns a connection pool. Create in `lifespan`, `aclose()` on shutdown.
- Set `base_url`, `timeout`, and auth headers **at construction**, never per call.
- Translate transport errors into domain exceptions at the boundary.
- Bound concurrency with a semaphore, at or below `max_keepalive_connections`.
- A write must invalidate the cached reads that depend on it — in the same function.
- Test the domain with a **fake implementing the Protocol**; test the client with
  `httpx.MockTransport`.

```python
class TrackerClient(Protocol):                       # the domain's vocabulary
    async def create_item(self, board_id: str, name: str) -> str: ...

class HttpTrackerClient:                             # the only module importing httpx
    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client
```

### Traps

**httpx does not raise on 4xx/5xx.** You must call `raise_for_status()`, or you'll parse an error
body as success data.

**A new client per request** discards connection reuse and pays a fresh TLS handshake every call.

**Retrying a POST without an idempotency key creates duplicates.** A *read timeout* on a POST is the
dangerous case — you don't know whether the server processed it.

**Never retry a 4xx** (except 429) — it will fail identically every time.

**`httpx.HTTPTransport(retries=3)` only retries connection failures.** It will not retry a 503 and it
does not back off. It's a floor, not a retry policy.

**Don't wrap an async client in `asyncio.run()`** to use it from sync code. It builds and destroys an
event loop per call, and the client is bound to a loop that's now closed. Use `httpx.Client`.

→ [13-http-clients.md](13-http-clients.md)

---

## 15. Command-Line Tools

- Typer by default; `argparse` only where the tool must be standard library only.
- Declare options as `Annotated[int, typer.Option(...)] = 25`, not `int = typer.Option(25)` — the
  default stays a real Python default, so the function can be called directly in a test.
- A command parses options, calls a service, renders the result. No business logic in it.
- **stdout carries the result and nothing else.** Errors, warnings, progress, and logs go to stderr.
- Every command that returns data takes `--json`: one JSON document on stdout, built from a Pydantic
  model. Its field names are a public interface.
- Named exit codes in one `IntEnum`, mapped from domain exceptions in one place.
- No prompt without an option that answers it. Destructive commands take `--yes`; changing commands
  take `--dry-run`.
- One composition root in the root callback; a synchronous `httpx.Client` closed by
  `ctx.call_on_close`.
- Secrets come from the environment or a stored credential — never a command-line option.

### Traps

**Choosing the output format by checking for a terminal.** The same command then behaves differently
in a terminal and in CI. Make `--json` explicit.

**Catching every exception to print a tidy message.** It hides bugs. Catch the named ones; let the
rest crash with a traceback.

**`chmod` after writing a token file.** The file is readable by anyone until the `chmod` runs. Create
it with `tempfile.mkstemp`, which makes it owner-only under a name no other save is using, then
rename it into place.

→ [15-cli.md](15-cli.md)

---

## The Twelve Non-Negotiables

Everything above, compressed to what must always be true:

1. Type hints on every signature.
2. Constructor injection — never construct dependencies inside the class.
3. Define the `Protocol` / `ABC` before the concrete class.
4. No magic numbers — named constants or `Enum`.
5. Guard clauses at entry.
6. Single responsibility — if it needs an "and", split it.
7. Meaningful names.
8. Small functions — past ~20 lines, question it.
9. No bare `except:`.
10. `async def` for all I/O.
11. Never a mutable default argument.
12. Timezone-aware datetimes always.
