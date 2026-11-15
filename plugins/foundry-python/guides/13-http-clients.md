# Guide 13: HTTP Clients — Calling Other Services

## Scope

Being the *caller*: talking to another service over HTTP. Client structure, lifetime, timeouts, error
translation, retries, and testing without a network.

**`httpx` is the default**, sync and async from one library with the same API. Use `httpx.AsyncClient`
in async code and `httpx.Client` where the surrounding framework is synchronous.

**The rule that shapes everything below: the caller must not know it is HTTP.** A service that
catches `httpx.HTTPStatusError` has let the transport leak through the abstraction, and it can no
longer be tested without one. The client's job is to translate a wire protocol into domain terms at
the boundary — see [02-solid.md](02-solid.md).

---

## The Shape

Protocol first, then the implementation — the same structure as any injected dependency.

```python
# app/integrations/tracker.py
from typing import Protocol
from decimal import Decimal
from uuid import UUID


class TrackerClient(Protocol):
    """What the domain needs from the tracker. Says nothing about HTTP."""

    async def create_item(self, board_id: str, name: str, amount: Decimal) -> str: ...
    async def get_item(self, item_id: str) -> TrackerItem | None: ...
```

```python
# app/integrations/tracker_http.py
import httpx
from app.integrations.exceptions import TrackerUnavailableError, TrackerRejectedError


class HttpTrackerClient:
    """Satisfies TrackerClient over HTTP. The only module that imports httpx."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client          # injected, not constructed here

    async def create_item(self, board_id: str, name: str, amount: Decimal) -> str:
        payload = {"board_id": board_id, "name": name, "amount": str(amount)}
        response = await self._request("POST", "/items", json=payload)
        return response.json()["id"]

    async def get_item(self, item_id: str) -> TrackerItem | None:
        try:
            response = await self._request("GET", f"/items/{item_id}")
        except TrackerRejectedError as exc:
            if exc.status_code == httpx.codes.NOT_FOUND:
                return None            # absence is a normal outcome, not an error
            raise
        return TrackerItem.model_validate(response.json())
```

Note the client takes an `httpx.AsyncClient` rather than building one. That keeps the connection pool
a per-process concern owned by the composition root, and it makes the client trivially testable with
a mock transport.

---

## One Client Per Process

An `httpx.AsyncClient` owns a connection pool. Constructing one per request throws away connection
reuse and pays a fresh TCP handshake — plus a TLS handshake on HTTPS — every single call. Under load
this is the difference between tens of milliseconds and hundreds.

Create it once at startup and close it at shutdown:

```python
# app/main.py
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
import httpx
from fastapi import FastAPI

CONNECT_TIMEOUT_SECONDS = 5.0
READ_TIMEOUT_SECONDS = 15.0
MAX_CONNECTIONS = 100
MAX_KEEPALIVE_CONNECTIONS = 20


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    app.state.tracker_http = httpx.AsyncClient(
        base_url=settings.tracker_base_url,
        timeout=httpx.Timeout(
            connect=CONNECT_TIMEOUT_SECONDS,
            read=READ_TIMEOUT_SECONDS,
            write=READ_TIMEOUT_SECONDS,
            pool=CONNECT_TIMEOUT_SECONDS,
        ),
        limits=httpx.Limits(
            max_connections=MAX_CONNECTIONS,
            max_keepalive_connections=MAX_KEEPALIVE_CONNECTIONS,
        ),
        headers={"Authorization": f"Bearer {settings.tracker_token}"},
    )
    yield
    await app.state.tracker_http.aclose()
```

```python
# app/integrations/dependencies.py
def get_tracker_client(request: Request) -> TrackerClient:
    return HttpTrackerClient(request.app.state.tracker_http)
```

Set `base_url`, `timeout`, and auth headers **at construction**. Repeating them at each call site is
where drift starts — one forgotten timeout is all it takes.

This is the per-process lifetime from [05-di-ioc.md](05-di-ioc.md). Note that the *client wrapper*
(`HttpTrackerClient`) is per-use and cheap; only the underlying `AsyncClient` is per-process.

---

## Timeouts

**A client with no timeout will eventually hang forever.** httpx defaults to five seconds for
everything, which is wrong in both directions for most services — too short for a slow report, far
too long to discover a host is unreachable.

Set the four independently:

| Timeout | Meaning | Typical |
|---|---|---|
| `connect` | Establishing the TCP/TLS connection | 2–5s — either it's reachable or it isn't |
| `read` | Waiting for the next chunk of response | Match the slowest legitimate response |
| `write` | Sending the request body | Same as read; raise it for large uploads |
| `pool` | Waiting for a free connection from the pool | Short — a long wait here means the pool is undersized |

`httpx.Timeout` requires either a single default or all four explicitly. Passing all four is the
clearer option — it forces the decision rather than inheriting one.

---

## Errors: Catch Narrow, Translate at the Boundary

**httpx does not raise on 4xx or 5xx.** A failed request returns a `Response` object like any other;
you must call `raise_for_status()`. Code that reads `response.json()` without it will happily parse
an error body and carry on.

The exception hierarchy:

| Exception | Cause |
|---|---|
| `httpx.ConnectError` | DNS failure, connection refused, host unreachable |
| `httpx.ConnectTimeout` | Connection not established in time |
| `httpx.ReadTimeout` | Connected, but the response didn't arrive in time |
| `httpx.TimeoutException` | Parent of all four timeout types |
| `httpx.RequestError` | Parent of all transport-level failures |
| `httpx.HTTPStatusError` | Raised by `raise_for_status()` on a 4xx/5xx |

Translate all of them into domain exceptions in one place, so nothing downstream imports httpx:

```python
# app/integrations/exceptions.py
from app.shared.exceptions import DomainError


class IntegrationError(DomainError):
    """Base for any failure talking to an external service."""


class TrackerUnavailableError(IntegrationError):
    """The service could not be reached, or did not answer in time. Retryable."""


class TrackerRejectedError(IntegrationError):
    """The service answered with an error status."""

    def __init__(self, status_code: int, body: str) -> None:
        super().__init__(f"Tracker returned {status_code}")
        self.status_code = status_code
        self.body = body
```

```python
    async def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        try:
            response = await self._client.request(method, url, **kwargs)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise TrackerRejectedError(
                exc.response.status_code, exc.response.text
            ) from exc
        except httpx.TimeoutException as exc:
            raise TrackerUnavailableError(f"{method} {url} timed out") from exc
        except httpx.RequestError as exc:
            raise TrackerUnavailableError(f"{method} {url} failed: {exc}") from exc
        return response
```

Three things this buys you:

- The service layer catches `TrackerUnavailableError`, a name from its own vocabulary.
- Swapping httpx for anything else touches one file.
- A test fake raises the same domain exceptions without simulating HTTP at all.

Order matters: `HTTPStatusError` is caught before `RequestError` because they are siblings, and
`TimeoutException` before `RequestError` because it is a subclass.

Keep the status code on the exception. A caller distinguishing 404 from 500 should not be parsing a
message string — see [01-style.md](01-style.md).

---

## Retries and Idempotency

**Retrying is only safe when repeating the call is safe.** A retried POST that creates a record
creates two.

| Retry | Don't retry |
|---|---|
| Connect errors and timeouts *before* the request was sent | Any non-idempotent POST without an idempotency key |
| GET, PUT, DELETE (idempotent by definition) | 4xx other than 429 — it will fail identically forever |
| 429 and 5xx, with backoff | A read timeout on a POST — the write may have succeeded |

That last one is the subtle case. A read timeout means you *don't know* whether the server processed
the request. Retrying is a coin flip on duplication. The fix is an idempotency key the server
deduplicates on, which turns an unsafe retry into a safe one.

```python
import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

MAX_ATTEMPTS = 3

@retry(
    retry=retry_if_exception_type(TrackerUnavailableError),
    stop=stop_after_attempt(MAX_ATTEMPTS),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    reraise=True,
)
async def get_item_with_retry(client: TrackerClient, item_id: str) -> TrackerItem | None:
    return await client.get_item(item_id)
```

Note this retries only `TrackerUnavailableError` — never `TrackerRejectedError`, because a 422 will
be a 422 on every attempt.

**`httpx.HTTPTransport(retries=3)` is not what you want on its own.** It retries *connection*
failures only — it will not retry a 503, and it does not back off. It is a useful floor, not a retry
policy.

Always cap attempts and use exponential backoff. Immediate retries against a struggling service are
how a slowdown becomes an outage.

---

## Concurrency

Concurrent calls share the pool, so bound them. An unbounded `gather` over a thousand items will
saturate `max_connections` and start timing out on `pool`:

```python
import asyncio

MAX_CONCURRENT_CALLS = 10

async def fetch_all(client: TrackerClient, item_ids: list[str]) -> list[TrackerItem | None]:
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_CALLS)

    async def fetch_one(item_id: str) -> TrackerItem | None:
        async with semaphore:
            return await client.get_item(item_id)

    return await asyncio.gather(*[fetch_one(i) for i in item_ids])
```

Keep `MAX_CONCURRENT_CALLS` at or below `max_keepalive_connections`, or you spend the excess opening
fresh connections. See [07-async.md](07-async.md).

---

## Invalidating Reads After a Write

Any cached read is stale the moment a write changes what it read. The write must invalidate it —
this is not optional, and it is the most common source of "the UI shows the old value."

```python
async def categorize_transaction(self, tx_id: UUID, envelope_id: UUID) -> None:
    await self._request("PUT", f"/transactions/{tx_id}", json={"envelope_id": str(envelope_id)})
    await self._cache.delete(f"transactions:pending")
    await self._cache.delete(f"balances:{envelope_id}")
```

If invalidation is spread across call sites it will be forgotten at one of them. Keep the write and
its invalidations in the same function.

In a sync UI framework the same principle applies with that framework's cache primitives — clear the
cached readers immediately after the mutating call returns.

---

## Testing

**Prefer a fake over mocking HTTP.** The Protocol exists precisely so the domain can be tested with
no transport at all:

```python
class FakeTrackerClient:
    """Satisfies TrackerClient structurally — inherits nothing."""

    def __init__(self) -> None:
        self.created: list[dict] = []
        self.fail_with: Exception | None = None

    async def create_item(self, board_id: str, name: str, amount: Decimal) -> str:
        if self.fail_with is not None:
            raise self.fail_with
        self.created.append({"board_id": board_id, "name": name, "amount": amount})
        return f"item-{len(self.created)}"

    async def get_item(self, item_id: str) -> TrackerItem | None:
        return None


async def test_push_marks_invoice_when_tracker_accepts(session) -> None:
    tracker = FakeTrackerClient()

    await service.push_invoice_to_tracker(command, session, tracker)

    assert len(tracker.created) == 1


async def test_push_surfaces_outage(session) -> None:
    tracker = FakeTrackerClient()
    tracker.fail_with = TrackerUnavailableError("down")

    with pytest.raises(TrackerUnavailableError):
        await service.push_invoice_to_tracker(command, session, tracker)
```

**Test the HTTP client itself separately**, with a mock transport — this is where you verify the
translation logic, and it needs no network:

```python
import httpx
import pytest

async def test_client_translates_500_to_rejected() -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(500, text="boom")
    )
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http:
        client = HttpTrackerClient(http)

        with pytest.raises(TrackerRejectedError) as exc_info:
            await client.create_item("b1", "Vendor", Decimal("10.00"))

    assert exc_info.value.status_code == 500


async def test_client_translates_timeout_to_unavailable() -> None:
    def raise_timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("too slow", request=request)

    transport = httpx.MockTransport(raise_timeout)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http:
        with pytest.raises(TrackerUnavailableError):
            await HttpTrackerClient(http).get_item("x")
```

`respx` gives a more expressive API for the same job if you need route-level matching. Neither
touches the network. See [08-testing.md](08-testing.md).

---

## GraphQL Services

Some services expose one GraphQL endpoint instead of a set of REST URLs. Everything above still
applies — Protocol first, one client per process, translate errors at the boundary — with four
differences.

**A GraphQL error usually arrives with status 200.** The server answered, so `raise_for_status()`
passes, and the failure is in an `errors` array in the body. Check it after every call:

```python
# app/integrations/tracker_graphql.py
from typing import Any

import httpx

from app.integrations.exceptions import TrackerRejectedError, TrackerUnavailableError

RATE_LIMIT_CODES = frozenset({"RATE_LIMITED", "COMPLEXITY_BUDGET_EXHAUSTED"})


class GraphqlTrackerClient:
    """Satisfies TrackerClient over GraphQL. The only module that builds a query."""

    def __init__(self, client: httpx.Client, url: str) -> None:
        self._client = client
        self._url = url

    def _execute(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self._client.post(self._url, json={"query": query, "variables": variables})
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise TrackerRejectedError(exc.response.status_code, exc.response.text) from exc
        except httpx.RequestError as exc:
            raise TrackerUnavailableError(f"GraphQL call failed: {exc}") from exc

        body = response.json()
        errors = body.get("errors") or []
        if any(_error_code(error) in RATE_LIMIT_CODES for error in errors):
            raise TrackerUnavailableError("rate limited")      # retryable, like a 429
        if errors:
            raise TrackerRejectedError(response.status_code, str(errors))
        return body["data"]


def _error_code(error: dict[str, Any]) -> str | None:
    return (error.get("extensions") or {}).get("code")
```

The error codes in `RATE_LIMIT_CODES` are examples. Each service names its own — read its
documentation and put the real ones there.

**Values go in `variables`, never into the query text.** Building a query with an f-string is the
GraphQL form of SQL injection, for the same reason — see
[14-sql-postgresql.md](14-sql-postgresql.md). The query is a constant; only `variables` changes:

```python
CREATE_ITEM = """
mutation ($board: ID!, $name: String!) {
  create_item(board_id: $board, item_name: $name) { id }
}
"""

def create_item(self, board_id: str, name: str) -> str:
    data = self._execute(CREATE_ITEM, {"board": board_id, "name": name})
    return data["create_item"]["id"]
```

**Every call is a POST, so the HTTP method says nothing about retry safety.** Decide by what the
operation does: a `query` only reads and is safe to retry; a `mutation` follows the POST rules in
[Retries and Idempotency](#retries-and-idempotency) above.

**Rate limits are often counted by query cost, not by request count.** A query asking for a thousand
items with all their fields can use up the budget that a hundred small queries would. Ask only for
the fields the caller needs, and page through large lists rather than asking for all of them at
once.

---

## Sync Contexts

Where the surrounding framework is synchronous — a UI framework, a CLI, a script — use
`httpx.Client`. The API is identical; only `await` disappears.

The lifetime rule is unchanged: **one client per process, not one per call.** Whatever the framework
offers for process-lifetime singletons is what should hold it, and per-call construction is just as
wasteful as it is in async code.

Do not reach for `asyncio.run()` around an async client to bridge the gap. It creates and tears down
an event loop per call, and any client bound to a closed loop is unusable afterwards. Use the sync
client.

A command-line tool built on this is covered in full in [15-cli.md](15-cli.md).

---

## Pitfalls

| Pitfall | Consequence |
|---|---|
| No `raise_for_status()` | Error bodies parsed as success data |
| A new client per request | No connection reuse; a TLS handshake every call |
| Client constructed inside the service class | Untestable; violates constructor injection |
| Letting `httpx` exceptions escape the client | Transport leaks into domain code |
| No timeout, or one bare `timeout=` for all four | Hangs, or a connect timeout tuned for slow reads |
| Retrying a POST without an idempotency key | Duplicate records |
| Retrying 4xx | Guaranteed to fail identically, N times |
| Retry with no backoff | Turns a slow dependency into an outage |
| Unbounded `gather` over the client | Pool exhaustion, `pool` timeouts |
| Forgetting `await client.aclose()` | Leaked connections; warnings at shutdown |
| Secrets in the URL rather than a header | Logged by every proxy in the path |
| Not invalidating cached reads after a write | Stale data the user reports as a bug |
| Trusting a 200 from a GraphQL endpoint | An `errors` array read as success |
| Interpolating values into GraphQL query text | Injection, exactly as with SQL |
