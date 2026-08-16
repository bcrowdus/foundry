# Guide 03: Design Patterns — When to Use vs. When SOLID Is Enough

## Scope

Which of the classic design patterns earn their keep in Python, which are already solved by a
language feature, and what the threshold is for reaching for each one.

**The governing rule: SOLID is a daily practice; patterns are tools for specific problems.** A
pattern that adds indirection without solving a real problem is over-engineering. Ask "what problem
does this pattern solve *here*?" before applying it. If SOLID already solves it, use SOLID.

Python collapses several of the Gang of Four patterns into language features. Functions are
first-class objects, modules are singletons, generators are iterators, and decorators are built into
the syntax. Applying the class-heavy form of those patterns in Python is a step backwards.

---

## Pattern Priority Framework

```
Tier 1 — Use by Default          (low overhead, high daily value)
Tier 2 — Use When the Problem Arises  (clear trigger, clear payoff)
Tier 3 — Use Sparingly           (adds complexity, justified in specific contexts)
Tier 4 — Python Has a Better Way (the classic OOP form is unnecessary here)
```

---

## Tier 1: Use by Default

### Repository Pattern

**What it solves:** Decouples business logic from data access, so business logic can be tested
without a database.

**Threshold:** Not automatic. See [04-data-access.md](04-data-access.md) — for small-to-medium apps,
service functions taking an `AsyncSession` directly are simpler and just as testable. Add the
repository abstraction when you need an in-memory fake, when explicit contracts between layers
matter, or when the data store might genuinely change.

```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar
from uuid import UUID

T = TypeVar("T", bound="Entity")

class Repository(ABC, Generic[T]):
    @abstractmethod
    async def get_by_id(self, entity_id: UUID) -> T | None: ...

    @abstractmethod
    async def add(self, entity: T) -> None: ...

    @abstractmethod
    async def update(self, entity: T) -> None: ...

    @abstractmethod
    async def delete(self, entity: T) -> None: ...
```

---

### Query Object Pattern

**What it solves:** Encapsulates query logic — parameters, caching metadata, composition — in a
discrete object. Prevents a repository from growing twenty query methods.

**Threshold:** More than two or three distinct read queries for an entity, or queries that need to
be cacheable or composable.

```python
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

TResult = TypeVar("TResult")

class QueryObject(ABC, Generic[TResult]):
    @abstractmethod
    async def execute(self, session: AsyncSession) -> TResult: ...

    @property
    def cache_key(self) -> str | None:
        return None  # Override to enable caching

    @property
    def is_cacheable(self) -> bool:
        return self.cache_key is not None


class GetActiveUsersQuery(QueryObject[list[User]]):
    def __init__(self, limit: int = 100) -> None:
        self._limit = limit

    @property
    def cache_key(self) -> str:
        return f"active_users_limit_{self._limit}"

    async def execute(self, session: AsyncSession) -> list[User]:
        result = await session.execute(
            select(User).where(User.is_active.is_(True)).limit(self._limit)
        )
        return list(result.scalars().all())
```

---

### Null Object Pattern

**What it solves:** Eliminates `if x is not None:` guards scattered through calling code by
supplying a do-nothing implementation of the same interface.

**Threshold:** Any dependency that is genuinely optional — logging, notifications, caching, metrics,
event publishing.

```python
class Logger(Protocol):
    def log(self, level: LogLevel, message: str, exc: Exception | None = None) -> None: ...

class NullLogger:
    """No-op logger for contexts where logging is not wanted (tests, CLI tools)."""
    def log(self, level: LogLevel, message: str, exc: Exception | None = None) -> None:
        pass

class NullNotifier:
    """No-op notifier — for tests, or when notifications are disabled by config."""
    async def notify_success(self, payment: Payment) -> None:
        pass

    async def notify_failure(self, payment: Payment, reason: str) -> None:
        pass
```

The standard library ships this pattern for logging specifically:
`logging.getLogger(__name__).addHandler(logging.NullHandler())` gives a logger that discards output
without the caller knowing.

---

### Template Method Pattern

**What it solves:** Defines an algorithm skeleton in a base class, letting subclasses fill in
specific steps without changing the algorithm's structure.

**Threshold:** Multiple implementations share the same process flow but differ in one or two steps.
This is the main justification for choosing `ABC` over `Protocol`.

```python
from abc import ABC, abstractmethod
import io
import json

class Serializer(ABC):
    def serialize(self, item: object) -> bytes:
        buffer = io.BytesIO()
        self._write(buffer, item)
        return buffer.getvalue()

    def deserialize(self, data: bytes, target_type: type) -> object:
        buffer = io.BytesIO(data)
        return self._read(buffer, target_type)

    @abstractmethod
    def _write(self, stream: io.BytesIO, item: object) -> None: ...

    @abstractmethod
    def _read(self, stream: io.BytesIO, target_type: type) -> object: ...


class JsonSerializer(Serializer):
    def _write(self, stream: io.BytesIO, item: object) -> None:
        stream.write(json.dumps(item).encode())

    def _read(self, stream: io.BytesIO, target_type: type) -> object:
        return json.loads(stream.read())
```

**The lighter alternative:** if the varying step is a single function, pass it in instead of
subclassing. `Serializer(write=json_writer, read=json_reader)` needs no class hierarchy. Use the ABC
when there are several varying steps that must stay consistent with each other.

---

## Tier 2: Use When the Problem Arises

### Strategy Pattern

**What it solves:** Makes an algorithm pluggable — swap the algorithm without changing the code that
uses it.

**Threshold:** Three or more implementations of the same behavior, selectable at runtime or
injection time.

**Python's advantage:** functions are first-class objects, so a strategy is often just a callable.
There is no need for a one-method class.

```python
from collections.abc import Callable
from decimal import Decimal

PricingStrategy = Callable[[Decimal, int], Decimal]

def standard_pricing(base_price: Decimal, quantity: int) -> Decimal:
    return base_price * quantity

def bulk_discount_pricing(base_price: Decimal, quantity: int) -> Decimal:
    discount = Decimal("0.90") if quantity >= BULK_THRESHOLD else Decimal("1.0")
    return base_price * quantity * discount

class OrderCalculator:
    def __init__(self, pricing: PricingStrategy) -> None:
        self._pricing = pricing

    def calculate_total(self, price: Decimal, quantity: int) -> Decimal:
        return self._pricing(price, quantity)

# When strategies need state or more than one method — use a Protocol
class PricingStrategy(Protocol):
    def calculate(self, base_price: Decimal, quantity: int) -> Decimal: ...
    def describe(self) -> str: ...
```

A `Callable` type alias like `PricingStrategy` gives you the same named contract a Protocol would,
with none of the class overhead.

---

### Observer Pattern

**What it solves:** Notifies multiple subscribers when state changes, without coupling publisher to
subscriber.

**Threshold:** Multiple independent components must react to the same event (user registered, order
placed, payment processed).

**Caution:** use this only for **in-process** event dispatch. For events crossing a service
boundary, use a real message transport (see [10-messaging.md](10-messaging.md)) — an in-memory event
bus gives you no durability, no retry, and no delivery guarantee.

```python
from typing import Protocol

class EventHandler(Protocol):
    async def handle(self, event: object) -> None: ...

class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[type, list[EventHandler]] = {}

    def subscribe(self, event_type: type, handler: EventHandler) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    async def publish(self, event: object) -> None:
        for handler in self._handlers.get(type(event), []):
            await handler.handle(event)
```

Note that this implementation runs handlers sequentially and lets one failure abort the rest. Decide
deliberately whether that's what you want — the alternative is `asyncio.gather(...,
return_exceptions=True)` so that one bad subscriber can't block the others.

---

### Builder Pattern

**What it solves:** Constructs complex objects step by step, especially with many optional
parameters.

**Threshold:** Rare in Python. Keyword arguments with defaults already solve the "many optional
parameters" problem that motivates Builder in languages without them.

```python
# Python-idiomatic — a dataclass handles most builder use cases
@dataclass
class ConnectionConfig:
    host: str
    port: int = 5432
    database: str = "postgres"
    pool_size: int = 10
    max_overflow: int = 20
    ssl: bool = False
    connect_timeout: int = 30

config = ConnectionConfig(host="db.internal", ssl=True)   # no builder needed
```

Reach for a builder only when construction has **stages or ordering** — where the object is not
valid until a sequence of calls completes.

```python
class QueryBuilder:
    def __init__(self, table: str) -> None:
        self._table = table
        self._conditions: list[str] = []
        self._columns: list[str] = ["*"]
        self._limit: int | None = None

    def select(self, *columns: str) -> "QueryBuilder":
        self._columns = list(columns)
        return self

    def where(self, condition: str) -> "QueryBuilder":
        self._conditions.append(condition)
        return self

    def limit(self, count: int) -> "QueryBuilder":
        self._limit = count
        return self

    def build(self) -> str:
        query = f"SELECT {', '.join(self._columns)} FROM {self._table}"
        if self._conditions:
            query += f" WHERE {' AND '.join(self._conditions)}"
        if self._limit is not None:
            query += f" LIMIT {self._limit}"
        return query
```

---

### Decorator Pattern (Structural — Not the `@` Syntax)

**What it solves:** Adds behavior to an existing object without changing its class.

**Threshold:** Cross-cutting concerns — caching, retry, logging, metrics — that must wrap an object
implementing an interface.

**Distinguish the two decorators.** Python's `@` syntax wraps a *function*. The structural Decorator
pattern wraps an *object* and re-exposes its whole interface. Use `@` for the function case; use the
class below when the thing being wrapped is a dependency you inject.

```python
class UserRepository(Protocol):
    async def get_by_id(self, user_id: UUID) -> User | None: ...

class CachingUserRepository:
    """Adds caching to any UserRepository implementation."""

    def __init__(self, inner: UserRepository, cache: Cache) -> None:
        self._inner = inner
        self._cache = cache

    async def get_by_id(self, user_id: UUID) -> User | None:
        key = f"user:{user_id}"
        cached = await self._cache.get(key, User)
        if cached is not None:
            return cached
        user = await self._inner.get_by_id(user_id)
        if user is not None:
            await self._cache.set(key, user)
        return user
```

Because Protocols are structural, `CachingUserRepository` satisfies `UserRepository` without
inheriting from it — the consumer cannot tell the difference, which is exactly the point.

---

## Tier 3: Use Sparingly

### Singleton Pattern

**Python has a better way.** A module is executed once per process and cached in `sys.modules`.
Anything defined at module level is therefore already a singleton, with no class machinery.

```python
# config.py
from app.shared.settings import Settings

settings = Settings()   # module-level — instantiated exactly once

# anywhere else
from app.config import settings   # always the same object
```

For a lazily-created singleton, `functools.lru_cache` on a factory function does the job:

```python
from functools import lru_cache

@lru_cache
def get_settings() -> Settings:
    return Settings()
```

**When a Singleton class is genuinely justified:** almost never. Consider it only for connection
pools or registries needing lazy init plus explicit teardown — and even then, prefer passing the
object explicitly so it stays testable.

---

### Abstract Factory Pattern

**What it solves:** Creates families of related objects that must be configured consistently.

**Threshold:** You genuinely need several related objects created as a coherent set — for example, a
test-double factory producing a fake repository *and* a matching fake notifier.

**Python note:** a plain factory function covers nearly all cases without the class overhead.

```python
def create_payment_service(environment: str) -> PaymentService:
    if environment == "test":
        return PaymentService(
            gateway=FakePaymentGateway(),
            repository=InMemoryPaymentRepository(),
            notifier=NullNotifier(),
        )
    return PaymentService(
        gateway=StripeGateway(api_key=settings.stripe_key),
        repository=PostgresPaymentRepository(session_factory),
        notifier=EmailNotifier(smtp_client),
    )
```

---

## Tier 4: Python Has a Better Way

| Classic pattern | Python's answer |
|---|---|
| Iterator | Generators (`yield`), `__iter__` / `__next__` — never write one from scratch |
| Command (simple case) | A callable, or `dict[str, Callable]` for dispatch |
| Strategy (single-method) | A function passed as an argument |
| Adapter (method renaming) | Structural `Protocol` — often no adapter needed at all |
| Prototype | `copy.copy` / `copy.deepcopy` |
| Flyweight | `functools.lru_cache`, or interned immutable objects |
| Singleton | Module-level object |

### Iterator → Generator

```python
async def read_records_in_batches(
    session: AsyncSession,
    batch_size: int = 100,
) -> AsyncGenerator[list[Record], None]:
    offset = 0
    while True:
        result = await session.execute(select(Record).offset(offset).limit(batch_size))
        records = list(result.scalars().all())
        if not records:
            return
        yield records
        offset += batch_size
```

### Command → Callable

For simple dispatch with no result tracking and no history, a `dict[str, Callable]` is enough. Use
the full Command pattern only when you need undo/redo, queuing, or multi-handler dispatch. See
[06-command-pattern.md](06-command-pattern.md).

---

## Over-Application Signals

These are the patterns most often applied without a problem to solve — in generated code and in
hand-written code alike. Flag them in review when there is no clear need.

| Pattern | Over-application signal |
|---|---|
| Factory Method | Every class has a `@classmethod create()` that just calls `__init__` |
| Abstract Factory | A factory class that only ever creates one family |
| Facade | A class that is a pass-through to exactly one other class |
| Adapter | Used where a Protocol already provides structural compatibility |
| Mediator / Event bus | Added where there is one publisher and one subscriber |
| Chain of Responsibility | Where an `if/elif` or a list of strategies would suffice |
| Singleton class | Where a module-level object would do |
| Builder | Where keyword arguments with defaults would do |
