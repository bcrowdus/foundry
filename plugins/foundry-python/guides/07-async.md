# Guide 07: Async Patterns

## Scope

`asyncio` in application code: when to make something async, how to run work concurrently, timeouts,
background tasks, async context managers and generators, and the failure modes specific to the event
loop.

**The default:** `async def` for anything that touches I/O — database, HTTP, message queue, file
system. Sync functions for pure computation.

**The one thing to internalize:** async in Python is *concurrency on a single thread*, not
parallelism. One event loop runs one piece of Python at a time and switches only at an `await`. A
function that never awaits — or that calls a blocking library — holds the loop and stops every other
task in the process. Async does not make code faster; it lets one thread wait on many things at
once.

---

## Async Function Basics

```python
import asyncio
from uuid import UUID

async def get_user(user_id: UUID) -> User | None:
    async with async_session_factory() as session:
        return await session.get(User, user_id)


async def main() -> None:
    user = await get_user(some_uuid)
    print(user)


if __name__ == "__main__":
    asyncio.run(main())
```

`asyncio.run()` creates the event loop, runs the coroutine, and tears the loop down. Call it once,
at the process entry point. Never call it from inside a function that is already running on a loop —
that raises.

**Calling an async function does not run it.** `get_user(user_id)` builds a coroutine object and
does nothing else; only `await` (or scheduling it as a task) executes the body. A missing `await` is
silent apart from a `RuntimeWarning`, and it is the most common async bug there is.

---

## Concurrent Operations

```python
# Sequential — total time is the sum of all three
user = await get_user(user_id)
orders = await get_orders(user_id)
preferences = await get_preferences(user_id)

# Concurrent — total time is the slowest of the three
user, orders, preferences = await asyncio.gather(
    get_user(user_id),
    get_orders(user_id),
    get_preferences(user_id),
)
```

By default `gather` propagates the first exception to the caller immediately — while the *other*
coroutines keep running unsupervised. Pass `return_exceptions=True` when partial success is
acceptable, and then inspect what came back:

```python
results = await asyncio.gather(
    get_user(user_id),
    get_orders(user_id),
    return_exceptions=True,
)
for result in results:
    if isinstance(result, Exception):
        logger.error("Subtask failed: %s", result)
```

### `TaskGroup` (Python 3.11+)

`asyncio.TaskGroup` is the better default for new code. It guarantees that no task outlives the
block: if one fails, the rest are cancelled and awaited before the exception surfaces, and multiple
failures arrive together as an `ExceptionGroup`.

```python
async def load_dashboard(user_id: UUID) -> Dashboard:
    async with asyncio.TaskGroup() as group:
        user_task = group.create_task(get_user(user_id))
        orders_task = group.create_task(get_orders(user_id))
    # On exit, both tasks are complete — or the group has raised.
    return Dashboard(user=user_task.result(), orders=orders_task.result())
```

Use `gather` when you want `return_exceptions=True` semantics; use `TaskGroup` otherwise.

---

## Timeouts

Every outbound network call needs a timeout. Without one, a hung remote server holds your task
forever.

```python
import asyncio

# Python 3.11+
async def fetch_with_timeout(url: str) -> dict:
    async with asyncio.timeout(REQUEST_TIMEOUT_SECONDS):
        return await http_client.get(url)

# Python 3.8+
async def fetch_with_timeout(url: str) -> dict:
    try:
        return await asyncio.wait_for(http_client.get(url), timeout=REQUEST_TIMEOUT_SECONDS)
    except asyncio.TimeoutError as exc:
        raise ServiceUnavailableError(f"Request to {url} timed out") from exc
```

A timeout cancels the inner coroutine by raising `CancelledError` inside it. If you have a
`try/except Exception` in there, be aware that in Python 3.8+ `CancelledError` inherits from
`BaseException`, not `Exception` — so it correctly passes through. Never catch `BaseException` and
swallow it, or you will make your tasks uncancellable.

---

## Background Tasks

```python
# Unsafe fire-and-forget — two separate bugs
asyncio.create_task(send_welcome_email(user.email))
```

That line has two problems. Exceptions inside the task are never observed, so the failure is silent.
And nothing holds a reference to the task, so the garbage collector may collect it mid-flight.

```python
# Safe fire-and-forget
_background_tasks: set[asyncio.Task] = set()

def spawn(coro) -> asyncio.Task:
    """Schedule a coroutine, keep a strong reference, and log any failure."""
    task = asyncio.create_task(coro)
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    task.add_done_callback(_log_task_exception)
    return task


def _log_task_exception(task: asyncio.Task) -> None:
    if not task.cancelled() and task.exception() is not None:
        logger.error("Background task failed: %s", task.exception(), exc_info=task.exception())
```

### FastAPI `BackgroundTasks`

For work triggered by a request that need not finish before the response:

```python
from fastapi import BackgroundTasks

@router.post("/users/")
async def create_user(
    request: CreateUserRequest,
    background_tasks: BackgroundTasks,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = await service.create(request)
    background_tasks.add_task(send_welcome_email, user.email)   # runs after the response
    return UserResponse.from_entity(user)
```

Note that `BackgroundTasks` runs **in the same process, after the response is sent**. It offers no
durability and no retry — a restart loses the work. For anything that must not be lost, see
[10-messaging.md](10-messaging.md).

Also: a `Depends(get_session)` session is closed by the time a background task runs. Pass IDs, not
ORM objects, and open a fresh session inside the task.

---

## Async Context Managers

```python
async with async_session_factory() as session:
    user = await session.get(User, user_id)
```

Defining one:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def managed_transaction(session: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    async with session.begin():
        yield session


async with managed_transaction(session) as transaction:
    transaction.add(user)
```

An `async with` block guarantees cleanup runs even when the body raises — the async equivalent of
`try/finally`. Use it for anything with an acquire/release pair: sessions, connections, locks, file
handles.

---

## Async Generators

```python
from collections.abc import AsyncGenerator

async def read_in_batches(
    session: AsyncSession,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> AsyncGenerator[list[User], None]:
    offset = 0
    while True:
        result = await session.execute(
            select(User).offset(offset).limit(batch_size)
        )
        batch = list(result.scalars().all())
        if not batch:
            return
        yield batch
        offset += batch_size


async for batch in read_in_batches(session):
    await process_batch(batch)
```

This is how you process a table larger than memory: the generator holds one batch at a time and the
consumer drives the pace.

---

## Limiting Concurrency

Unbounded `gather` over a large list will open as many connections as there are items and get you
rate-limited or refused. A semaphore caps in-flight work.

```python
import asyncio

MAX_CONCURRENT_REQUESTS = 10

async def process_all(items: list[str]) -> list[dict]:
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    async def fetch_one(item: str) -> dict:
        async with semaphore:
            return await fetch(item)

    return await asyncio.gather(*[fetch_one(item) for item in items])
```

---

## CPU-Bound Work and Blocking Calls

A blocking call inside a coroutine stops the entire event loop — every other request in the process
waits. There are two escapes:

```python
# Blocking I/O or a sync library you cannot replace → a thread
result = await asyncio.to_thread(legacy_sync_client.fetch, url)

# Genuinely CPU-bound work → a separate process
loop = asyncio.get_running_loop()
with ProcessPoolExecutor() as pool:
    result = await loop.run_in_executor(pool, compute_checksum, large_payload)
```

Threads help with blocking I/O because the GIL is released while waiting. They do **not** help with
CPU-bound work — for that you need a process pool.

The blocking calls that most often slip into async code: `time.sleep()`, `requests.get()`, a sync
database driver, `open()`/`read()` on a large file, and `subprocess.run()`.

---

## Async SQLAlchemy

```python
# app/shared/database.py
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

engine = create_async_engine(
    "postgresql+asyncpg://user:pass@host/dbname",   # async driver is mandatory
    pool_size=10,
    max_overflow=20,
)

async_session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def get_user(user_id: UUID) -> User | None:
    async with async_session_factory() as session:
        return await session.get(User, user_id)


async def transfer_credits(from_id: UUID, to_id: UUID, amount: int) -> None:
    async with async_session_factory() as session:
        async with session.begin():          # commits on success, rolls back on exception
            sender = await session.get(User, from_id)
            receiver = await session.get(User, to_id)
            if sender is None or receiver is None:
                raise UserNotFoundError("one or both users not found")
            sender.credits -= amount
            receiver.credits += amount
```

**An `AsyncSession` is not safe to share across concurrent tasks.** Do not pass one session into
`gather`-ed coroutines that all use it — open a session per task instead. See
[04-data-access.md](04-data-access.md).

---

## Application Lifespan (Startup / Shutdown)

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup — open pools, start background workers
    app.state.http_client = httpx.AsyncClient()
    yield
    # Shutdown — close everything you opened
    await app.state.http_client.aclose()
    await engine.dispose()


app = FastAPI(lifespan=lifespan)
```

This is where per-process resources belong. Anything created at startup must be released after the
`yield`, or a restart leaks connections.

---

## Common Async Pitfalls

| Pitfall | Symptom | Fix |
|---|---|---|
| Calling `async def` without `await` | Nothing happens; `RuntimeWarning: coroutine was never awaited` | `await` it, or schedule it as a task |
| Blocking call in a coroutine | Whole app stalls under load | `asyncio.to_thread(...)`, or an async library |
| Sync DB driver in async code | Same as above, harder to spot | `asyncpg` + async SQLAlchemy |
| `time.sleep()` | Freezes the loop | `await asyncio.sleep()` |
| Bare `create_task` | Failures vanish; task may be GC'd | Keep a reference, add a done callback |
| Sharing an `AsyncSession` across tasks | Corrupt state, `InterfaceError` | One session per task |
| No timeout on network calls | Task hangs indefinitely | `asyncio.timeout(...)` |
| Unbounded `gather` over a big list | Rate limits, exhausted pool | `asyncio.Semaphore` |
| Swallowing `CancelledError` | Tasks refuse to shut down | Re-raise it; never catch `BaseException` |
| `async for` over a sync generator | `TypeError` | `async for` only on async generators |
