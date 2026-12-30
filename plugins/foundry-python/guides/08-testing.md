# Guide 08: Testing — pytest

## Scope

Test structure with pytest, test doubles with `unittest.mock` / `pytest-mock`, fixtures, async tests,
and the line between unit and integration tests.

**The strategy:** inject dependencies through the constructor, substitute test doubles, assert on
behavior and observable state. Because dependencies are injected (see
[05-di-ioc.md](05-di-ioc.md)), a unit test needs no patching and no framework.

---

## pytest Building Blocks

| Need | Mechanism |
|---|---|
| A test | Any function named `test_*` in a file named `test_*.py` — no class, no decorator |
| Shared setup | `@pytest.fixture` — requested by naming it as a parameter |
| Teardown | `yield` inside the fixture; code after the `yield` runs on the way out |
| Setup shared across a module or session | `@pytest.fixture(scope="module" \| "session")` |
| Fixtures shared across files | Put them in `conftest.py` |
| Assert | The plain `assert` statement — pytest rewrites it to show both operands on failure |
| Assert an exception | `with pytest.raises(SomeError):` |
| Data-driven cases | `@pytest.mark.parametrize` |
| A test double | `MagicMock(spec=Thing)` (sync), `AsyncMock(spec=Thing)` (async) |
| Patching a module-level name | The `mocker` fixture from `pytest-mock` |
| Async tests | `pytest-asyncio` with `asyncio_mode = "auto"` |

The two ideas that carry the most weight: **fixtures are requested by parameter name**, which is
dependency injection for tests, and **`assert` is just `assert`** — pytest inspects the expression
and reports the actual values, so there is no assertion API to learn.

---

## Setup

```bash
pip install pytest pytest-asyncio pytest-mock pytest-cov
```

```toml
# pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"        # async tests run without @pytest.mark.asyncio on each one
testpaths = ["tests"]
addopts = "--strict-markers"
```

---

## Basic Test Structure

Arrange / Act / Assert, separated by blank lines. The test name states the expected behavior, so a
failure report reads as a sentence.

```python
# tests/users/test_service.py
import pytest
from unittest.mock import AsyncMock
from app.users.commands import CreateUserCommand
from app.users.service import UserService
from app.users.repository import UserRepository
from app.users.model import User


@pytest.fixture
def mock_repository() -> AsyncMock:
    """A repository with no existing users."""
    repository = AsyncMock(spec=UserRepository)
    repository.get_by_email.return_value = None
    return repository


@pytest.fixture
def service(mock_repository: AsyncMock) -> UserService:
    return UserService(repository=mock_repository)


async def test_create_user_returns_success(service: UserService) -> None:
    command = CreateUserCommand(first_name="Dana", last_name="Reed", email="dana@example.com")

    result = await service.create(command)

    assert result.success is True


async def test_create_user_persists_the_user(
    service: UserService, mock_repository: AsyncMock
) -> None:
    command = CreateUserCommand(first_name="Dana", last_name="Reed", email="dana@example.com")

    await service.create(command)

    mock_repository.add.assert_awaited_once()


async def test_create_user_fails_when_email_already_exists(
    service: UserService, mock_repository: AsyncMock
) -> None:
    mock_repository.get_by_email.return_value = User(email="dana@example.com")
    command = CreateUserCommand(first_name="Dana", last_name="Reed", email="dana@example.com")

    result = await service.create(command)

    assert result.success is False
    assert result.error is not None
```

**One behavior per test.** Two `assert`s about the same outcome is fine; two `assert`s about two
different behaviors means the second one never runs when the first fails, and the test name can only
describe one of them.

---

## Test Doubles

`MagicMock` for synchronous objects, `AsyncMock` for anything with `async def` methods. `AsyncMock`
returns an awaitable, which is what makes `await repository.get_by_id(...)` work.

```python
from unittest.mock import AsyncMock, MagicMock

repository = AsyncMock(spec=UserRepository)

# Configure a return value
repository.get_by_id.return_value = User(email="dana@example.com")

# Configure a raise
repository.get_by_id.side_effect = DatabaseConnectionError("connection refused")

# Configure a sequence of returns across successive calls
repository.get_by_id.side_effect = [user_one, user_two, None]

# Assertions — note the "awaited" family for AsyncMock
repository.get_by_id.assert_awaited_once_with(expected_uuid)
repository.add.assert_awaited_once()
repository.delete.assert_not_awaited()

# Synchronous collaborator
logger = MagicMock(spec=Logger)
logger.log.assert_called_once_with("INFO", "User created")
```

Use the `assert_awaited_*` family on `AsyncMock`, not `assert_called_*`. `assert_called_once` passes
as soon as the coroutine was *created*, even if nothing ever awaited it — which is precisely the bug
you want the test to catch.

### Always Pass `spec=`

Without `spec`, any attribute access on a mock returns a new mock, so a typo passes silently and the
test proves nothing.

```python
# Without spec — the typo creates a new attribute and the assertion passes vacuously
repository = AsyncMock()
repository.get_by_idd.return_value = user       # no error
repository.non_existent_method()                # no error

# With spec — both raise AttributeError
repository = AsyncMock(spec=UserRepository)
repository.non_existent_method()                # AttributeError
```

`spec=` also keeps the double honest when the real interface changes: rename a method on the
Protocol and every test still calling the old name fails immediately.

### Prefer a Fake over a Mock for Stateful Dependencies

A mock asserts *calls*; a fake actually *behaves*. For a repository used across many tests, a small
in-memory implementation produces tests that read like the real thing and do not break when you
reorder calls.

```python
class InMemoryUserRepository:
    """Satisfies the UserRepository protocol structurally — no base class needed."""

    def __init__(self) -> None:
        self._users: dict[UUID, User] = {}

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._users.get(user_id)

    async def add(self, user: User) -> None:
        self._users[user.id] = user
```

Reach for a mock when you need to assert an interaction happened (a notification was sent). Reach
for a fake when you need state to behave correctly across several calls.

---

## Fixtures

```python
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# Session-scoped — created once for the whole test run
@pytest.fixture(scope="session")
async def engine():
    engine = create_async_engine(settings.test_database_url)
    yield engine
    await engine.dispose()          # teardown runs after the last test

# Function-scoped (the default) — a fresh session per test
@pytest.fixture
async def session(engine):
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    async with async_session() as session:
        async with session.begin():
            yield session
            await session.rollback()   # every test leaves the database untouched
```

| Scope | Created once per | Use for |
|---|---|---|
| `function` (default) | Each test | Anything mutable |
| `class` | Test class | Rarely needed |
| `module` | Test file | Expensive read-only setup |
| `session` | Whole run | Database engine, container startup |

**A wider scope means shared state.** If a test mutates a module-scoped fixture, later tests inherit
the change and start depending on execution order. Default to `function` and widen only for things
that are genuinely expensive and genuinely read-only.

Fixtures compose: a fixture can request other fixtures as parameters, and pytest resolves the graph.

---

## Parametrize: Data-Driven Tests

```python
import pytest

@pytest.mark.parametrize(
    ("email", "expected_error"),
    [
        ("", "email is required"),
        ("not-an-email", "invalid email format"),
        ("user@wrong-domain.com", "only company emails allowed"),
    ],
)
async def test_create_user_rejects_invalid_email(
    service: UserService, email: str, expected_error: str
) -> None:
    command = CreateUserCommand(first_name="Dana", last_name="Reed", email=email)

    result = await service.create(command)

    assert result.success is False
    assert expected_error in result.error
```

Each row is a separate test with its own pass/fail — a failure names the exact case. Use `ids=` when
the parameters do not read well in the generated test name.

---

## Prove a Test Can Fail

A passing test shows the code did not trip it, not that it would catch a mistake. For a behaviour
that matters, break the code in a copy, run the test, and see it fail.

- **Lists:** where behaviour depends on a list, such as refused characters or allowed types, remove
  one entry at a time. A test that samples two of ten leaves eight free to disappear.
- **Ranges:** move each end by one. Test the last value inside and the first value outside.
- **Setup:** check that the step the test relies on worked. A test that saves a name, then expects
  a second save to be refused or allowed, should first assert that the first save succeeded.

---

## Exception Testing

```python
import pytest
from app.shared.exceptions import CommandHandlerNotFoundError

async def test_command_bus_raises_when_no_handler_registered() -> None:
    bus = CommandBus()

    with pytest.raises(CommandHandlerNotFoundError) as exc_info:
        await bus.submit(CreateUserCommand(first_name="D", last_name="R", email="d@e.com"))

    assert "CreateUserCommand" in str(exc_info.value)
```

Assert on the exception's content, not just its type. A bare `pytest.raises(ValueError)` passes for
*any* `ValueError`, including one raised by a typo three lines earlier. Use `match=` for a quick
regex check, or `exc_info` when you need the attributes.

---

## Integration Tests

Integration tests hit real infrastructure. Keep them separate from unit tests, mark them, and make
each one clean up after itself.

```python
# tests/conftest.py
import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.shared.entity import Base
from app.shared.settings import get_settings

settings = get_settings()


@pytest.fixture(scope="session")
async def engine():
    engine = create_async_engine(settings.test_database_url)   # a separate database
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
async def db_session(engine) -> AsyncSession:
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    async with async_session() as session:
        async with session.begin():
            yield session
            await session.rollback()
```

**Isolate with a rollback, not a delete.** Wrapping each test in a transaction that never commits is
faster than truncating tables and cannot leave debris behind when a test fails partway.

Mark them so the fast suite stays fast:

```python
@pytest.mark.integration
async def test_repository_persists_invoice(db_session): ...
```

```bash
pytest -m "not integration"     # fast feedback loop
pytest                          # everything, in CI
```

Testing schema creation with `Base.metadata.create_all` does not verify your migrations. If Alembic
owns the schema in production, run the migrations in at least one test — otherwise a broken
migration ships green.

---

## `pytest-mock`: the `mocker` Fixture

For patching module-level names, `mocker` handles the undo automatically — no decorator stack, no
`with` nesting.

```python
async def test_send_email_called_on_registration(mocker, service: UserService) -> None:
    send_mock = mocker.patch("app.notifications.email.send_email")

    await service.register("Dana", "Reed", "dana@example.com")

    send_mock.assert_called_once_with("dana@example.com", subject=mocker.ANY)
```

**Patch where the name is used, not where it is defined.** If `app.users.service` does `from
app.notifications.email import send_email`, the target is
`"app.users.service.send_email"` — the service module holds its own reference to the function.

Patching is a last resort. If you find yourself patching a lot, the code under test is constructing
its own dependencies rather than receiving them — the fix is injection, not more patching.

---

## Test File Organization

Mirror the source layout so a test's location is predictable.

```
tests/
  conftest.py                  # Shared fixtures (engine, session, null objects)
  users/
    test_service.py            # Unit tests — mocked dependencies
    test_commands.py           # Command model validation
    test_queries.py            # Query objects
    test_repository.py         # Integration tests — real database
  invoices/
    test_service.py
    ...
  shared/
    test_result.py
```

---

## What to Test

State what goes in and what should come out, and test that first. Fix what fails. Anything else is an
edge case: test and fix it only if it is likely or harmful enough to matter, otherwise note it and
move on.

- **Input** is anything the code reads and does not itself make: what a person types, files and
  folders, settings, and what another program returns.
- **Expected input** is an input that the request or a spec says what to do with, or that the
  project's documents allow. Every other input is an edge case.
- **Serious harm** is lost data, a live system changed without saying, a wrong result that looks
  right, or a security hole. An edge case that could do it goes to the person, with how likely it is
  and a recommendation. The first fix to offer is to refuse the input or warn.

A test that a rubric item requires is still required. The table says what is worth a test among the
expected inputs and the edge cases that matter.

| Test it | Don't test it |
|---|---|
| Business rules and branching logic | Framework behavior (FastAPI routes its own requests) |
| Boundary conditions, empty inputs, `None` | Getters and setters with no logic |
| Error paths — the ones nobody exercises by hand | Third-party library internals |
| Validation constraints you declared | Private helpers, except through their public caller |
| Serialization at trust boundaries | Exact log message wording |

Coverage percentage measures which lines ran, not whether they were verified. A suite at 95% with no
error-path assertions is weaker than one at 70% that covers every failure branch that matters.

---

## Anti-Patterns

| Anti-pattern | Why it's wrong |
|---|---|
| Asserting on private attributes or call order | Tests the implementation; refactoring breaks green tests |
| Real network or database in a unit test | Slow, flaky, fails in CI without infrastructure |
| `assert True`, or a test with no assertion | Never fails; provides false confidence |
| One test covering several behaviors | The first failure hides the rest |
| `time.sleep()` to wait for async work | Slow and still flaky; await the task or mock the clock |
| Tests depending on execution order | Passes locally, fails under `-p xdist` or a reordering |
| `datetime.now()` in assertions | Fails at midnight, at month end, or in another timezone |
| Leaving database state behind | The next test's failure gets blamed on the wrong code |
| Logic inside the test (loops, conditionals) | Now the test needs a test |
