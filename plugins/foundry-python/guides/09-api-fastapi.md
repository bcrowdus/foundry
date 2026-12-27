# Guide 09: FastAPI Patterns

## Scope

Structuring a FastAPI application: routers, Pydantic request/response schemas, dependency wiring,
settings, error handling, pagination, and route testing.

FastAPI's central idea is that **the type annotation is the specification**. One annotated signature
declares where a value comes from, how it is validated, what the response looks like, and what the
OpenAPI document says — with no separate attribute or configuration to keep in sync.

---

## Request Handling Reference

| Need | Mechanism |
|---|---|
| Group related routes | `APIRouter(prefix="/users", tags=["Users"])` |
| Route + method | `@router.get("/{user_id}")`, `@router.post("/")` |
| Path parameter | Name it in the path and annotate it: `user_id: UUID` |
| Query parameter | An annotated parameter *not* in the path: `page: int = 1` |
| Request body | A Pydantic `BaseModel` parameter |
| Header | `x_request_id: str = Header(...)` |
| Injected dependency | `service: UserService = Depends(get_user_service)` |
| Response shape | Return type annotation, plus `response_model=` |
| Status code | `status_code=status.HTTP_201_CREATED` on the decorator |
| Error response | `raise HTTPException(status_code=404, detail="...")` |
| Validation | Automatic — Pydantic returns 422 before your function runs |
| Configuration | `Settings(BaseSettings)` injected via `Depends(get_settings)` |
| Cross-cutting behavior | `app.add_middleware(...)` |
| Startup / shutdown | `lifespan` async context manager |

FastAPI decides where a parameter comes from by matching its name against the path first, then
falling back: a Pydantic model becomes the body, a scalar becomes a query parameter. This is
inference, not configuration — which is why parameter names matter.

---

## Project Structure

Group by domain, so one feature change touches one directory.

```
app/
  main.py                  # App creation, router mounting, lifespan
  users/
    router.py              # APIRouter for /users
    schemas.py             # Pydantic request/response models
    service.py             # Business logic
    model.py               # SQLAlchemy entity
    commands.py            # Command models
    queries.py             # Query objects
    dependencies.py        # Depends() factory functions
  shared/
    database.py            # Engine, session factory, get_session()
    settings.py            # Settings (Pydantic BaseSettings)
    exceptions.py          # DomainError and friends
    middleware.py          # Exception handlers, custom middleware
    pagination.py
```

---

## Application Entry Point

```python
# app/main.py
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from fastapi import FastAPI
from app.users.router import router as users_router
from app.shared.database import engine
from app.shared.middleware import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup
    yield
    # Shutdown
    await engine.dispose()


app = FastAPI(
    title="My Application",
    version="1.0.0",
    lifespan=lifespan,
)

register_exception_handlers(app)
app.include_router(users_router)
```

**Do not create the schema at startup.** `Base.metadata.create_all` in `lifespan` will silently
diverge from your migration history and does nothing for an existing database. Alembic owns the
schema; see [04-data-access.md](04-data-access.md).

---

## Pydantic Schemas

Separate request schemas from response schemas, and never return the ORM entity directly. The
entity carries fields the caller must not see (password hashes, internal flags), and every new
column would otherwise leak into the API automatically.

```python
# app/users/schemas.py
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field
from app.users.model import User


class CreateUserRequest(BaseModel):
    first_name: str = Field(min_length=1, max_length=MAX_NAME_LENGTH)
    last_name: str = Field(min_length=1, max_length=MAX_NAME_LENGTH)
    email: EmailStr


class UpdateUserRequest(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=MAX_NAME_LENGTH)
    last_name: str | None = Field(default=None, min_length=1, max_length=MAX_NAME_LENGTH)


class UserResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}   # allows construction from an ORM object

    @classmethod
    def from_entity(cls, user: User) -> "UserResponse":
        return cls.model_validate(user)
```

Three notes:

**`model_config = {"from_attributes": True}`** is Pydantic v2. The v1 spelling was `class Config:
orm_mode = True`; if you see that in a v2 project it is silently doing nothing.

**Reject unknown fields on requests** with `model_config = {"extra": "forbid"}` when a typo'd field
name should be an error rather than silently ignored.

**A `date` field also accepts numbers and date-times.** By default Pydantic reads `1812672000`,
`"1812672000"` and `"2027-06-12T00:00:00"` as dates. Where only `YYYY-MM-DD` should pass, check the
value before Pydantic converts it:

```python
import re
from datetime import date
from typing import Annotated

from pydantic import BeforeValidator

ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}", re.ASCII)


def _require_iso_date(value: object) -> object:
    if type(value) is date or (isinstance(value, str) and ISO_DATE.fullmatch(value)):
        return value
    raise ValueError("must be a date written as YYYY-MM-DD")


IsoDate = Annotated[date, BeforeValidator(_require_iso_date)]
```

`Field(strict=True)` is not the fix for a request body: FastAPI then refuses the `YYYY-MM-DD` text
too.

**`from_attributes` reads attributes**, which means it can trigger a lazy load on an unloaded
relationship. Eager-load what the response needs, or the serialization step raises in async code.

---

## Router

Keep routers thin: parse, delegate, translate the result. Business logic belongs in the service.

```python
# app/users/router.py
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from app.users.schemas import CreateUserRequest, UpdateUserRequest, UserResponse
from app.users.service import UserService
from app.users.dependencies import get_user_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: CreateUserRequest,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await service.create(request)
    return UserResponse.from_entity(user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await service.get(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )
    return UserResponse.from_entity(user)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    request: UpdateUserRequest,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await service.update(user_id, request)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserResponse.from_entity(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UUID,
    service: UserService = Depends(get_user_service),
) -> None:
    deleted = await service.delete(user_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
```

**Route ordering matters.** FastAPI matches in declaration order, so a literal path must be declared
before a parameterized one that would also match it — `/users/me` above `/users/{user_id}`, or `me`
gets parsed as a UUID and 422s.

**Never put a database call in a sync `def` route.** FastAPI runs sync route functions in a
threadpool, which is safe but silently different; an async driver called from there will not work.
Make I/O routes `async def`.

---

## Dependencies File

All `Depends()` factories live in one module per domain, which keeps routers readable and gives
tests a single override target.

```python
# app/users/dependencies.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.database import get_session
from app.shared.cache import get_cache, Cache
from app.users.repository import PostgresUserRepository, UserRepository
from app.users.service import UserService


def get_user_repository(
    session: AsyncSession = Depends(get_session),
) -> UserRepository:
    return PostgresUserRepository(session)


def get_user_service(
    repository: UserRepository = Depends(get_user_repository),
    cache: Cache = Depends(get_cache),
) -> UserService:
    return UserService(repository=repository, cache=cache)
```

See [05-di-ioc.md](05-di-ioc.md) for lifetimes and caching behavior.

---

## Settings

```python
# app/shared/settings.py
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    redis_url: str = "redis://localhost:6379"
    debug: bool = False
    environment: str = "development"
    secret_key: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

Fields with no default are **required** — the app fails at startup with a clear message rather than
at 3am with a `KeyError`. That is the main reason to use `BaseSettings` over reading `os.environ`
directly.

`@lru_cache` makes this a per-process singleton, and `Depends(get_settings)` makes it overridable in
tests. Prefer injecting it over importing a module-level `settings` object where you need that.

---

## Exception Handling

Register handlers that translate domain exceptions into HTTP responses. This keeps
`HTTPException` out of the service layer — services raise domain errors, the web layer decides the
status code.

```python
# app/shared/middleware.py
import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.shared.exceptions import DomainError, EntityNotFoundError

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(EntityNotFoundError)
    async def entity_not_found_handler(
        request: Request, exc: EntityNotFoundError
    ) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(DomainError)
    async def domain_error_handler(request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})
```

Handlers are matched most-specific-first, so order of registration does not matter but class
hierarchy does — `EntityNotFoundError` must subclass `DomainError` for the fallback to be meaningful.

**The catch-all must log before it responds.** Returning a generic 500 without `logger.exception`
destroys the only record of what happened.

---

## Pagination

```python
# app/shared/pagination.py
from typing import Generic, TypeVar
from pydantic import BaseModel

T = TypeVar("T")

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int

    @property
    def total_pages(self) -> int:
        return (self.total + self.page_size - 1) // self.page_size
```

```python
from fastapi import Query

@router.get("/", response_model=PaginatedResponse[UserResponse])
async def list_users(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    service: UserService = Depends(get_user_service),
) -> PaginatedResponse[UserResponse]:
    users, total = await service.list(page=page, page_size=page_size)
    return PaginatedResponse(
        items=[UserResponse.from_entity(user) for user in users],
        total=total,
        page=page,
        page_size=page_size,
    )
```

**Bound `page_size` with `le=MAX_PAGE_SIZE`.** An unbounded page size is a denial-of-service vector
— one request for `page_size=10000000` loads the table into memory.

---

## API Versioning

```python
# app/main.py
app.include_router(users_v1_router, prefix="/api/v1")
app.include_router(users_v2_router, prefix="/api/v2")
```

---

## Testing Routes

Use `httpx.AsyncClient` with `ASGITransport` — it exercises the real app, including validation,
dependency resolution, and exception handlers, without binding a port.

```python
# tests/users/test_router.py
import pytest
from unittest.mock import AsyncMock
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.users.dependencies import get_user_service
from app.users.model import User
from app.users.service import UserService


@pytest.fixture
def mock_user_service() -> AsyncMock:
    service = AsyncMock(spec=UserService)
    service.get.return_value = User(
        first_name="Dana", last_name="Reed", email="dana@example.com"
    )
    return service


@pytest.fixture
async def client(mock_user_service: AsyncMock):
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()          # must run, or it leaks into later tests


async def test_get_user_returns_200(client, some_uuid) -> None:
    response = await client.get(f"/users/{some_uuid}")

    assert response.status_code == 200
    assert response.json()["email"] == "dana@example.com"


async def test_get_user_returns_404_when_not_found(client, mock_user_service, some_uuid) -> None:
    mock_user_service.get.return_value = None

    response = await client.get(f"/users/{some_uuid}")

    assert response.status_code == 404
```

`app.dependency_overrides` is a plain dict on the app object — the cleanest seam in FastAPI for
substituting a dependency. Clearing it in fixture teardown is not optional; `app` is module-level
and an un-cleared override silently contaminates every later test.
