# Guide 05: Dependency Injection

## Scope

How to wire an object graph in Python: constructor injection as the base rule, FastAPI's `Depends()`
for web applications, a composition root for everything else, and the threshold for reaching for a
container library.

**The rule that does not change:** depend on abstractions, receive dependencies through the
constructor, never construct them inside the class that uses them. Everything below is just
plumbing for that rule.

Python needs far less DI machinery than statically-typed languages, for two reasons. Structural
typing (`Protocol`) means a test double satisfies an interface without inheriting anything. And
functions are first-class, so a "dependency" is often just a callable passed in as an argument.

---

## Core Rule: Constructor Injection

```python
# Bad — tight coupling, untestable
class OrderService:
    def __init__(self) -> None:
        self._repository = PostgresOrderRepository()   # hardcoded dependency
        self._logger = logging.getLogger(__name__)

# Good — injected, testable, swappable
class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        notifier: OrderNotifier,
        logger: Logger,
    ) -> None:
        self._repository = repository
        self._notifier = notifier
        self._logger = logger
```

The parameter types should be `Protocol`s or ABCs, not concrete classes. That is what makes the
substitution possible — and with `Protocol`, the test double needs no import from the production
code at all.

### Function Injection

Not every dependency needs a class. A service function can take its dependencies as parameters, and
FastAPI will supply them:

```python
async def push_invoice(
    invoice_id: UUID,
    session: AsyncSession,
    tracker_client: TrackerClient,
) -> str:
    ...
```

This is the same principle. Prefer it when the unit of work is one function — a class whose only job
is to hold three dependencies and expose one method is a function with extra steps.

---

## Dependency Lifetimes

Every DI system distinguishes how long an instance lives. In Python those lifetimes map to plain
language features:

| Lifetime | Mechanism | Use for |
|---|---|---|
| **Per-process (singleton)** | Module-level object, or `@lru_cache` on a factory | Settings, engine, `httpx.AsyncClient` ([13](13-http-clients.md)), connection pool |
| **Per-request (scoped)** | FastAPI `Depends()` with a generator | Database session, unit of work, request context |
| **Per-use (transient)** | Plain construction in a factory function | Stateless services, command handlers |

```python
from functools import lru_cache

# Per-process — created once, shared by every request
@lru_cache
def get_settings() -> Settings:
    return Settings()

# Per-request — a fresh session each time, cleaned up on the way out
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        async with session.begin():
            yield session

# Per-use — a new instance per call
def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
) -> UserService:
    return UserService(repository)
```

**Getting the lifetime wrong is the main failure mode here.** A database session held per-process
will accumulate state and eventually break; an HTTP client rebuilt per-request throws away
connection pooling and TLS session reuse.

---

## FastAPI `Depends()` — The Primary Mechanism

`Depends()` is FastAPI's DI system. It resolves the dependency graph per request, caches each
dependency for the duration of that request, and runs generator cleanup after the response.

```python
# app/users/dependencies.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.database import get_session
from app.users.repository import PostgresUserRepository, UserRepository
from app.users.service import UserService


def get_user_repository(
    session: AsyncSession = Depends(get_session),
) -> UserRepository:
    return PostgresUserRepository(session)


def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
) -> UserService:
    return UserService(repository)
```

```python
# app/users/router.py
@router.post("/", response_model=UserResponse)
async def create_user(
    request: CreateUserRequest,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await service.create(request)
    return UserResponse.from_entity(user)
```

Two properties worth knowing:

**Dependencies are cached per request by default.** If three different dependencies each declare
`Depends(get_session)`, all three receive the *same* session — which is what makes a request
atomic. Pass `Depends(get_session, use_cache=False)` on the rare occasion you want a distinct
instance.

**Generator dependencies get teardown.** Code after the `yield` runs once the response is sent, even
if the handler raised. That is where connections get returned and files get closed.

### Keep Dependency Factories in Their Own Module

Put `Depends()` factories in `dependencies.py` alongside the domain they serve. It keeps routers
readable and gives tests a single import target to override.

---

## Composition Root (Non-Web Code)

For workers, CLI tools, and scheduled jobs there is no framework to resolve the graph. Assemble it
by hand in **one place** — the composition root — at the process entry point.

```python
# app/workers/composition_root.py
import asyncio
from app.shared.settings import get_settings
from app.shared.database import async_session_factory
from app.shared.cache import RedisCache
from app.users.repository import PostgresUserRepository
from app.users.handlers import UserRegisteredHandler
from app.messaging.consumer import QueueWorker


async def build_worker() -> QueueWorker:
    """Assemble the full object graph. The only place that names concrete classes."""
    settings = get_settings()
    session = async_session_factory()
    cache = RedisCache(url=settings.redis_url)
    repository = PostgresUserRepository(session)
    handler = UserRegisteredHandler(repository=repository, cache=cache)
    return QueueWorker(
        queue_name="user.registered",
        handler=handler,
        connection_url=settings.broker_url,
    )


async def main() -> None:
    worker = await build_worker()
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
```

The point of a composition root is that **exactly one module imports concrete implementations**.
Every other module imports only the abstractions. If you find a second place constructing
`RedisCache`, the pattern has leaked.

---

## `dependency-injector` (When a Container Is Warranted)

For larger applications with deep graphs, the `dependency-injector` library provides declarative
wiring, lifetime management, and override support.

```python
# pip install dependency-injector

from dependency_injector import containers, providers
from app.shared.database import async_session_factory
from app.users.repository import PostgresUserRepository
from app.users.service import UserService


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    session_factory = providers.Singleton(async_session_factory)

    user_repository = providers.Factory(
        PostgresUserRepository,
        session=session_factory,
    )

    user_service = providers.Factory(
        UserService,
        repository=user_repository,
    )


# In tests — override one node of the graph
container = Container()
container.user_repository.override(providers.Factory(InMemoryUserRepository))
```

**Use it when:** the composition root has grown past comfortable reading, many services share
subgraphs, or you need lifetime scoping outside a web request.

**Stay with `Depends()` when:** you are building a web API. It is idiomatic, it is what FastAPI's
own documentation assumes, and it needs no extra dependency.

**Stay with a hand-written composition root when:** the graph fits on one screen. It has zero
dependencies, zero magic, and steps cleanly in a debugger.

---

## Dynamic Resolution (Service Locator)

Sometimes you must resolve implementations by type at runtime — dispatching a command to whichever
handlers are registered for it, for example. Three options, cheapest first:

### Option 1: Registry Dictionary

```python
# app/command/registry.py
from app.shared.exceptions import CommandHandlerNotFoundError

_handler_registry: dict[type, list[object]] = {}


def register(command_type: type, handler: object) -> None:
    _handler_registry.setdefault(command_type, []).append(handler)


def resolve(command_type: type) -> list[object]:
    handlers = _handler_registry.get(command_type, [])
    if not handlers:
        raise CommandHandlerNotFoundError(command_type)
    return handlers
```

### Option 2: FastAPI Overrides (Tests)

```python
app.dependency_overrides[get_user_repository] = lambda: InMemoryUserRepository()
# ... run tests ...
app.dependency_overrides.clear()
```

### Option 3: A Container

`dependency-injector` handles multi-handler resolution if you already have a container for other
reasons.

**A caution:** a service locator is the inverse of dependency injection — the class reaches out for
what it needs instead of being handed it, which hides the dependency from both the reader and the
type checker. Confine it to genuine dynamic dispatch (a command bus, a plugin registry). Never use
it as a general substitute for constructor injection. See
[06-command-pattern.md](06-command-pattern.md).

---

## Null Object as Default Dependency

Provide Null Object defaults for genuinely optional dependencies. It removes `if logger is not
None:` from every call site.

```python
# app/shared/logging.py
from typing import Protocol

class Logger(Protocol):
    def log(self, level: str, message: str, exc: Exception | None = None) -> None: ...

class NullLogger:
    def log(self, level: str, message: str, exc: Exception | None = None) -> None:
        pass


class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        logger: Logger | None = None,
    ) -> None:
        self._repository = repository
        self._logger = logger or NullLogger()
```

Note the annotation is `Logger | None`, not `Logger = None`. A default of `None` on a parameter
typed `Logger` is a type error that checkers will flag — and it misdescribes the contract.

---

## Testing with DI

Because every class receives its dependencies, testing is just substitution — no patching, no
monkeypatching of module globals.

```python
# tests/users/test_service.py
import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4
from app.users.service import UserService
from app.users.repository import UserRepository
from app.users.model import User


@pytest.fixture
def mock_repository() -> AsyncMock:
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_id.return_value = User(
        first_name="Dana", last_name="Reed", email="dana@example.com"
    )
    return repository


@pytest.fixture
def user_service(mock_repository: AsyncMock) -> UserService:
    return UserService(
        repository=mock_repository,
        notifier=MagicMock(),
        logger=NullLogger(),
    )


async def test_get_user_returns_user(user_service: UserService, mock_repository: AsyncMock) -> None:
    user_id = uuid4()

    user = await user_service.get(user_id)

    assert user.email == "dana@example.com"
    mock_repository.get_by_id.assert_awaited_once_with(user_id)
```

`spec=UserRepository` is what makes the mock honest — a typo like
`repository.get_by_idd.return_value = ...` raises instead of silently creating a new attribute that
your assertion then passes against. See [08-testing.md](08-testing.md).
