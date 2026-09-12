# Guide 02: SOLID Principles in Python

## Scope

How each SOLID principle translates into Python's actual mechanics. Three of them (SRP, OCP, DIP)
are daily practice. LSP is an awareness principle you honor by keeping inheritance shallow. ISP in
Python reduces to one idea: small `Protocol` classes and structural subtyping.

---

## 1. Single Responsibility Principle (SRP)

> "A class should have only one reason to change."

If two different concerns could independently require a change to the same class, split it.

```python
# Bad — validation, persistence, and notification in one method
class UserService:
    async def register(self, email: str, password: str) -> User:
        if not email.endswith("@company.com"):
            raise ValueError("only company emails")
        user = User(email=email, password_hash=hash_password(password))
        self._db.add(user)
        await self._db.commit()
        await send_welcome_email(email)
        return user

# Good — each concern in its own class, injected
class UserRegistrationService:
    def __init__(
        self,
        validator: UserDomainValidator,
        repository: UserRepository,
        notifier: UserNotifier,
    ) -> None:
        self._validator = validator
        self._repository = repository
        self._notifier = notifier

    async def register(self, email: str, password: str) -> User:
        self._validator.validate_email(email)
        user = User(email=email, password_hash=hash_password(password))
        await self._repository.add(user)
        await self._notifier.send_welcome(user)
        return user
```

**The Python-specific caveat:** SRP applies to modules as readily as to classes. A module of related
functions with one clear job satisfies SRP without a class in sight. Don't create a class purely to
have somewhere to put a responsibility — `app/users/validation.py` with three functions is a
perfectly good unit of responsibility.

---

## 2. Open/Closed Principle (OCP)

> "Open for extension, closed for modification."

Add new behavior by adding new code, not by modifying working code.

```python
# Bad — every new export format requires modifying this function
def export_report(data: list[dict], format: str) -> bytes:
    if format == "csv":
        return _to_csv(data)
    elif format == "json":
        return _to_json(data)

# Good — new formats are new classes
from abc import ABC, abstractmethod

class ReportExporter(ABC):
    @abstractmethod
    def export(self, data: list[dict]) -> bytes: ...

class CsvExporter(ReportExporter):
    def export(self, data: list[dict]) -> bytes:
        return _to_csv(data)

class JsonExporter(ReportExporter):
    def export(self, data: list[dict]) -> bytes:
        return _to_json(data)
```

**The lighter Python form:** when each variant is a single function with no state, a dict of
callables gets you the same open/closed property with far less code. Adding a format means adding a
function and one registry entry — no existing code changes.

```python
Exporter = Callable[[list[dict]], bytes]

EXPORTERS: dict[str, Exporter] = {
    "csv": _to_csv,
    "json": _to_json,
}

def export_report(data: list[dict], format: str) -> bytes:
    exporter = EXPORTERS.get(format)
    if exporter is None:
        raise ValueError(f"unsupported format: {format}")
    return exporter(data)
```

Use the ABC form when variants carry state or need more than one method. Use the dict form when they
don't.

---

## 3. Liskov Substitution Principle (LSP)

> "Subtypes must be substitutable for their base types."

**Awareness principle.** You honor it naturally by keeping inheritance shallow (1–2 levels) and
never overriding a method in a way that changes its contract — its return type, the exceptions it
raises, or its side effects. The classic violation is `Square` inheriting from `Rectangle` and
coupling width to height.

Python will not stop you from violating LSP; there is no compile step to catch it. A type checker
catches the signature-level violations (narrowing a parameter type, widening a return type), but not
the behavioral ones. That makes the discipline yours to keep.

Two concrete rules:

- **Do not raise a new exception type** in an override that the base contract doesn't mention.
  Callers wrote their `except` clauses against the base.
- **Do not tighten preconditions.** If the base accepts any `str`, the override cannot start
  rejecting empty strings.

In practice: prefer sibling classes under a shared ABC over parent-child inheritance that changes
behavior.

---

## 4. Interface Segregation Principle (ISP)

> "Don't force classes to depend on methods they don't use."

**Python's version:** small, focused `Protocol` classes. A class satisfies a Protocol by having the
right methods — no inheritance, no registration. This is *structural* subtyping, and it means you
can define an interface **after the fact**, around code you don't own.

```python
from typing import Protocol

class Readable(Protocol):
    async def read(self, key: str) -> bytes | None: ...

class Writable(Protocol):
    async def write(self, key: str, data: bytes) -> None: ...

# A read-only consumer depends only on what it needs
class CacheLoader:
    def __init__(self, storage: Readable) -> None:
        self._storage = storage

# A class with both methods satisfies both Protocols automatically —
# it does not inherit from either
class RedisStorage:
    async def read(self, key: str) -> bytes | None: ...
    async def write(self, key: str, data: bytes) -> None: ...
```

The payoff: `CacheLoader` can be handed *any* object with a `read` method — a real Redis client, a
dict-backed fake, a file reader — and none of them had to know `Readable` exists.

Define small, single-purpose Protocols. Don't bundle unrelated operations into one contract.

### `runtime_checkable`

By default a `Protocol` is a static-checking construct only; `isinstance(x, Readable)` raises. Add
`@runtime_checkable` if you need the check at runtime — but note it verifies only that the method
*names* exist, not their signatures.

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Readable(Protocol):
    async def read(self, key: str) -> bytes | None: ...
```

---

## 5. Dependency Inversion Principle (DIP)

> "Depend on abstractions, not concretions."

The most impactful SOLID principle for testability. Receive dependencies through `__init__`. Never
instantiate concrete dependencies inside a class.

```python
# Bad — hardcoded, untestable
class InvoiceService:
    def __init__(self) -> None:
        self._db = PostgresSession()        # can't swap in tests
        self._api = ExternalTrackerClient() # calls the real service in tests

# Good — injected, swappable
class InvoiceService:
    def __init__(
        self,
        session: AsyncSession,
        tracker_client: TrackerClient,
    ) -> None:
        self._session = session
        self._tracker_client = tracker_client
```

The tell for a DIP violation is a test you cannot write without a network connection or a database.

See [05-di-ioc.md](05-di-ioc.md) for wiring the object graph.

---

## ABC vs. Protocol

Both express an interface. They differ in *who declares the relationship* and *whether shared code
comes along*.

| | `Protocol` | `ABC` |
|---|---|---|
| **Relationship** | Structural — implementer needs no import | Nominal — implementer must subclass |
| **Shared implementation** | None (bodies are `...`) | Yes — concrete methods alongside `@abstractmethod` |
| **Enforced when** | Type check time (static) | Import/instantiation time (runtime `TypeError`) |
| **Works on third-party classes** | Yes | No — you can't make their class subclass yours |
| **Best for** | A dependency you inject and fake in tests | A family of classes sharing a real algorithm |

**Default to `Protocol`** for injected dependencies. It keeps the consumer free of any import from
the provider, and test fakes need no base class.

**Reach for `ABC`** when the base class carries real code the subclasses reuse — that's the Template
Method shape (see [03-patterns.md](03-patterns.md)). The runtime enforcement is a genuine benefit
here: forgetting to implement an abstract method fails loudly at instantiation instead of silently
at the call site.

```python
# Protocol — for something you inject
class Notifier(Protocol):
    async def send(self, message: str) -> None: ...

# ABC — for a family sharing an algorithm skeleton
class Serializer(ABC):
    def serialize(self, item: object) -> bytes:   # shared concrete logic
        return self._encode(item)

    @abstractmethod
    def _encode(self, item: object) -> bytes: ...
```
