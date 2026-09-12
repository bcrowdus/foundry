# Guide 01: Style & Clean Code

## Scope

Naming, formatting, type hints, function and class shape, comments, and module layout. PEP 8 is the
floor; Clean Code is the ceiling. When the two disagree, PEP 8 wins on mechanics (spacing, line
length) and Clean Code wins on intent (naming, function size, responsibility).

---

## Naming Conventions

| What | Convention | Example |
|---|---|---|
| Modules, packages | `snake_case`, short | `invoices`, `data_access` |
| Variables, parameters | `snake_case` | `invoice_date`, `retry_count` |
| Functions, methods | `snake_case`, verb-first | `calculate_total()`, `get_user()` |
| Classes | `PascalCase`, noun | `InvoiceService`, `PaymentGateway` |
| Constants | `UPPER_SNAKE_CASE` at module level | `MAX_RETRY_COUNT` |
| Non-public attributes | single leading underscore | `_session`, `_cache` |
| Name-mangled attributes | double leading underscore (rare) | `__internal_state` |
| Protocols / ABCs | no `I` prefix — suffix instead | `UserRepository` (ABC), `Serializer` (Protocol) |
| Type variables | `T`, or `T` + concept | `T`, `TEntity`, `TResult` |
| Async functions | same as sync — no `_async` suffix | `get_user()`, not `get_user_async()` |

Two conventions catch people out:

**No `I` prefix on interfaces.** Python's convention is that the abstraction owns the plain name and
the implementation is qualified: `UserRepository` (the ABC) and `PostgresUserRepository` (the
concrete). The `IUserRepository` / `UserRepository` split reads as foreign in Python code.

**No `_async` suffix.** `async def` is already the marker, and there is rarely a sync twin to
disambiguate from.

### Rules

**Use intention-revealing names.** The name must answer: what is this, what does it do, why does it
exist.

```python
# Bad
d = 86400
ymd = datetime.date.today().strftime("%y-%m-%d")
def calc(x, y): ...

# Good
SECONDS_IN_A_DAY = 86_400
current_date: str = datetime.date.today().strftime("%y-%m-%d")
def calculate_discount_amount(base_price: Decimal, discount_rate: float) -> Decimal: ...
```

**Use consistent vocabulary** across the codebase. Pick one word per concept and use it everywhere.

```python
# Bad — three names for the same concept
get_user_info()
fetch_client_data()
retrieve_customer_record()

# Good
get_user()
get_user_data()
get_user_record()
```

**No abbreviations** unless the abbreviation is the industry-standard term.

```python
# Bad
usr_mgr = UserManager()
cfg = Config()
proc_msg(msg)

# Good
user_manager = UserManager()
config = Config()
process_message(message)

# Acceptable abbreviations (domain-standard)
url, id, db, api, http, uuid, dto
```

**Remove redundant context.** Don't repeat the class name in attribute names.

```python
# Bad
class Patient:
    patient_id: int
    patient_name: str
    patient_dob: date

# Good
class Patient:
    id: int
    name: str
    date_of_birth: date
```

---

## Type Hints

Type hints are **mandatory on every function signature** — every parameter and the return type. They
are not decoration: they are the contract, and they are what makes a type checker (mypy, pyright)
able to catch mistakes before runtime.

```python
# Bad — no type information
def find_user(user_id):
    ...

def get_active_users():
    ...

# Good
from uuid import UUID
from collections.abc import Sequence

def find_user(user_id: UUID) -> User | None:
    ...

def get_active_users() -> Sequence[User]:
    ...
```

### Type Hint Vocabulary

| Need | Annotation | Import from |
|---|---|---|
| A sequence you only read | `Sequence[User]` | `collections.abc` |
| Anything iterable, incl. generators | `Iterable[User]` | `collections.abc` |
| A concrete list you will mutate | `list[User]` | built-in |
| A callable / function parameter | `Callable[[int], bool]` | `collections.abc` |
| A value that may be absent | `User \| None` | built-in (3.10+) |
| A constant that must not be rebound | `Final[int]` | `typing` |
| A structural interface (duck-typed) | `class Serializer(Protocol)` | `typing` |
| A generic constrained to a base class | `TypeVar("T", bound=Entity)` | `typing` |
| An async function's result | just write `async def f() -> User` | — |
| An async generator | `AsyncGenerator[list[User], None]` | `collections.abc` |

```python
from typing import Final, Protocol, TypeVar
from collections.abc import Callable, Iterable, Sequence

MAX_RETRY_COUNT: Final[int] = 3

T = TypeVar("T", bound="Entity")

def process_users(users: Iterable[User]) -> None: ...
def filter_entities(predicate: Callable[[T], bool]) -> list[T]: ...
def find_by_email(email: str) -> User | None: ...
async def get_user(user_id: UUID) -> User: ...
```

### Parameter vs. Return Type Rules

- **Accept the widest type you can, return the narrowest type you can.** Take `Iterable[User]` as a
  parameter; return `list[User]`. This is the single most useful annotation habit in Python.
- Always annotate the return type, including `-> None`.
- Use `X | None` (3.10+), not `Optional[X]`.
- Use built-in generics `list[X]`, `dict[K, V]` (3.9+), not `List[X]`, `Dict[K, V]`.
- Quote a forward reference (`-> "QueryBuilder"`) or add `from __future__ import annotations` at the
  top of the module to make all annotations lazy.

---

## Functions

### Single Responsibility

A function does one thing. If you need "and" to describe it, split it.

```python
# Bad — two responsibilities: filter AND send
def email_active_clients(clients: list[Client]) -> None:
    active = [c for c in clients if c.is_active]
    for client in active:
        send_email(client.email)

# Good — each function has one job
def get_active_clients(clients: list[Client]) -> list[Client]:
    return [c for c in clients if c.is_active]

def email_clients(clients: list[Client]) -> None:
    for client in clients:
        send_email(client.email)
```

### Guard Clauses (Early Returns)

Validate at the top and return/raise early. Never nest the happy path inside conditions.

```python
# Bad — happy path buried
def process_order(order: Order | None) -> OrderResult:
    if order is not None:
        if order.is_valid():
            if order.items:
                return execute(order)
    return OrderResult(success=False)

# Good — guard clauses at the top
def process_order(order: Order | None) -> OrderResult:
    if order is None:
        raise ValueError("order is required")
    if not order.is_valid():
        return OrderResult(success=False, reason="invalid order")
    if not order.items:
        return OrderResult(success=False, reason="order has no items")
    return execute(order)
```

### Parameter Count

Aim for ≤ 2 positional parameters. When a function needs more, bundle them into a dataclass or
Pydantic model.

```python
# Bad
def create_user(first_name: str, last_name: str, email: str, role: str, is_active: bool) -> User:
    ...

# Good — bundle into a request model
@dataclass
class CreateUserRequest:
    first_name: str
    last_name: str
    email: str
    role: str
    is_active: bool = True

def create_user(request: CreateUserRequest) -> User:
    ...
```

**Force keyword arguments** for anything ambiguous at the call site. A bare `*` in the signature
makes every parameter after it keyword-only, so `create_user(name, True, False)` becomes impossible
to write.

```python
def create_user(name: str, *, is_active: bool = True, send_welcome: bool = True) -> User:
    ...

create_user("Dana", is_active=False, send_welcome=False)   # readable at the call site
```

### No Flag Parameters

If a boolean parameter controls fundamentally different behavior, use two functions.

```python
# Bad
def save_file(name: str, temporary: bool) -> None:
    if temporary:
        path = TEMP_DIR / name
    else:
        path = DATA_DIR / name
    ...

# Good
def save_file(name: str) -> None:
    path = DATA_DIR / name
    ...

def save_temp_file(name: str) -> None:
    path = TEMP_DIR / name
    ...
```

### Never Use a Mutable Default Argument

The default is evaluated **once**, at function definition time, and then shared by every call. This
is the most common latent bug in Python code.

```python
# Bug — the same list is reused across every call
def add_item(item: str, items: list[str] = []) -> list[str]:
    items.append(item)
    return items

# Fix — None sentinel
def add_item(item: str, items: list[str] | None = None) -> list[str]:
    if items is None:
        items = []
    items.append(item)
    return items
```

### No Hidden Side Effects

Functions should not mutate state outside their scope unless the name says so.

```python
# Bad — name says "get" but mutates global state
user_name = ""

def get_full_name(first: str, last: str) -> str:
    global user_name
    user_name = f"{first} {last}"  # side effect
    return user_name

# Good — return new values, no mutation
def get_full_name(first: str, last: str) -> str:
    return f"{first} {last}"
```

---

## Classes

### Small and Focused

A class body over 150–200 lines is a warning sign. A class that handles both business logic and
persistence is almost certainly doing two jobs.

### Not Every Grouping Needs a Class

A class with one method and no state is a function. A class whose `__init__` only stores arguments
that are never used together is two things. Reach for a module of functions first; introduce a class
when there is genuine state or genuine polymorphism.

```python
# Overbuilt
class EmailValidator:
    def validate(self, email: str) -> bool:
        return "@" in email

# Right-sized
def is_valid_email(email: str) -> bool:
    return "@" in email
```

### `dataclass` for Data Containers

Use `@dataclass` for internal data holders and Pydantic `BaseModel` for anything crossing a trust
boundary (HTTP request bodies, config, external API payloads) where you need validation and
coercion.

```python
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

@dataclass
class Entity:
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

@dataclass
class User(Entity):
    first_name: str = ""
    last_name: str = ""
    email: str = ""
```

Note `field(default_factory=...)` — a plain `= uuid4()` default would evaluate once at class
definition time and hand every instance the same UUID. Same trap as the mutable default argument.

Use `@dataclass(frozen=True)` for values that should never change after construction. It gives you
immutability and a usable `__hash__`.

### Properties

Use `@property` for computed attributes. Keep setters rare — prefer immutable data where possible.

```python
@dataclass
class User:
    first_name: str
    last_name: str

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
```

Reach for `@property` only when the computation is cheap and side-effect-free. If it hits I/O or
takes real time, make it a method — callers assume attribute access is free.

---

## Comments

### Write Comments for WHY, Not WHAT

Code describes what. Comments explain why — constraints, workarounds, non-obvious invariants.

```python
# Bad — the code already says this
# Loop through users
for user in users:
    ...

# Bad — describes the what, not the why
# Check if user is active
if user.is_active:
    ...

# Good — explains a non-obvious constraint
# PostgreSQL advisory locks require the same session that acquired the lock to release it.
# Do not use a new session here even though it looks tempting.
async with session.begin():
    await session.execute(select_with_advisory_lock(resource_id))
```

### Docstrings

Public functions, classes, and modules get a docstring when the name alone is not sufficient. State
what the caller needs to know that the signature does not convey: raised exceptions, units,
ownership of returned objects, side effects.

```python
async def mark_paid(session: AsyncSession, invoice_id: UUID) -> Invoice | None:
    """Mark an invoice paid. Returns None if no invoice matches.

    Does not commit — the caller's transaction owns the commit.
    """
```

### No Commented-Out Code

Remove it. Version control preserves history.

---

## Magic Numbers and Strings

Every literal that carries domain meaning must be a named constant.

```python
# Bad
time.sleep(86400)
if status == 3:
    ...
if len(name) > 50:
    ...

# Good
SECONDS_IN_A_DAY: Final[int] = 86_400
ACTIVE_STATUS_CODE: Final[int] = 3
MAX_NAME_LENGTH: Final[int] = 50

time.sleep(SECONDS_IN_A_DAY)
if status == ACTIVE_STATUS_CODE:
    ...
if len(name) > MAX_NAME_LENGTH:
    ...
```

For a closed set of related values, use an `Enum` rather than loose constants — it gives you a type
the checker can verify.

```python
from enum import Enum

class InvoiceStatus(Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PAID = "paid"

def can_edit(status: InvoiceStatus) -> bool:
    return status is InvoiceStatus.DRAFT
```

---

## Exception Handling

### Catch the Specific Exception

```python
# Bad — bare except also catches KeyboardInterrupt and SystemExit
try:
    result = process()
except:
    pass

# Bad — swallowing unknown exceptions
try:
    result = process()
except Exception:
    result = None

# Good — catch specific, log, re-raise or handle
try:
    response = await client.get(url)
    response.raise_for_status()
except httpx.HTTPStatusError as exc:
    logger.error("Service returned %s", exc.response.status_code)
    return ProcessResult(success=False, error=str(exc))
except httpx.TimeoutException as exc:
    logger.error("Request to %s timed out", url)
    raise ServiceUnavailableError(url) from exc
```

Catching sibling exception types separately is the point — a 422 and a timeout call for different
handling, and `except Exception` would erase the difference. See
[13-http-clients.md](13-http-clients.md).

A broad `except Exception` at the outermost boundary of a process — a request handler, a worker loop
— is legitimate, because something has to stop the process from dying. It is only a defect when it
appears mid-logic and hides a failure the caller needed to see.

### Keep the `try` Block Narrow

Wrap only the line that can raise. A wide `try` block catches exceptions from code you never
intended to guard.

```python
# Bad — the exception could come from any of three calls
try:
    user = await repository.get(user_id)
    profile = build_profile(user)
    await cache.set(key, profile)
except KeyError:
    ...

# Good — the guard sits on the one call that raises KeyError
user = await repository.get(user_id)
try:
    profile = build_profile(user)
except KeyError as exc:
    raise ProfileIncompleteError(user_id) from exc
await cache.set(key, profile)
```

### Chain Exceptions with `raise ... from`

`raise NewError(...) from exc` preserves the original traceback in the chain. Without `from`, the
root cause is reported as an incidental "during handling of the above exception" and is easy to
miss.

### Custom Exception Classes

Define a domain base class and derive from it. Callers can then catch the whole family or one
specific failure.

```python
class DomainError(Exception):
    """Base class for domain-specific errors."""

class UserNotFoundError(DomainError):
    def __init__(self, user_id: UUID) -> None:
        super().__init__(f"User {user_id} not found")
        self.user_id = user_id

class CommandHandlerNotFoundError(DomainError):
    def __init__(self, command_type: type) -> None:
        super().__init__(f"No handler registered for {command_type.__name__}")
        self.command_type = command_type
```

Attach the relevant identifiers as attributes (`self.user_id`), not just to the message string — a
handler upstream may need the value, and parsing it back out of the message is fragile.

---

## Module / File Organization

### Domain-First, Not Type-First

Do not create flat `models/`, `services/`, `repositories/` directories. Group by domain concern, so
that everything that changes together lives together.

```
# Bad (type-first) — one feature change touches three directories
app/
  models/
    user.py
    order.py
  services/
    user_service.py
    order_service.py
  repositories/
    user_repository.py
    order_repository.py

# Good (domain-first) — one feature change touches one directory
app/
  users/
    model.py          # User entity, UserStatus enum
    service.py        # Business logic
    repository.py     # Data access (if a repository layer is warranted)
    commands.py       # Command models
    queries.py        # Query objects
    router.py         # FastAPI router (if applicable)
  orders/
    model.py
    service.py
    ...
  shared/
    entity.py         # Base Entity class
    exceptions.py     # DomainError base and shared exceptions
```

### Avoid Circular Imports

Domain-first layout makes cycles easy to create: `users` imports `orders`, `orders` imports `users`.
Two fixes, in order of preference:

1. **Move the shared thing down** into `shared/` so both depend on it and neither depends on the
   other.
2. **Import inside the function** as a last resort, when the dependency is genuinely one-directional
   at runtime but circular at import time.

`from __future__ import annotations` removes cycles caused only by type annotations, since
annotations are then never evaluated at runtime.

---

## Import Order (PEP 8)

```python
# 1. Standard library
import asyncio
from datetime import datetime
from uuid import UUID

# 2. Third-party packages
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession

# 3. Local application imports
from app.shared.entity import Entity
from app.users.model import User
```

Use absolute imports (`from app.users.model import User`), not relative (`from ..users.model import
User`). Absolute imports survive a file being moved and read unambiguously in isolation.

Never use `from module import *`. It hides the origin of every name and defeats both the reader and
the type checker.

---

## Tooling

Let tools enforce the mechanical rules so review time goes to design.

| Tool | Job |
|---|---|
| `ruff format` | Formatting — non-negotiable, no debate about style |
| `ruff check` | Linting — unused imports, shadowed names, common bugs |
| `mypy` or `pyright` | Type checking — the annotations above only pay off if something checks them |

Run all three in CI. A style rule a tool can enforce should never appear in a code review comment.
