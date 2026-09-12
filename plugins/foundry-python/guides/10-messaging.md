# Guide 10: Background Processing & Messaging

## Scope

Getting work off the request path: in-process background tasks, polling loops, integration with an
external workflow orchestrator, webhook receivers, and the threshold at which you need a real
message queue.

**The escalation ladder.** Each rung buys durability at the cost of operational complexity. Start at
the top and move down only when a signal forces you to.

| Rung | Mechanism | Survives a restart? | Retries? |
|---|---|---|---|
| 1 | `BackgroundTasks` (after the response) | No | No |
| 2 | An `asyncio` task or polling loop in-process | No | Only what you write |
| 3 | An external orchestrator calling your API | Yes — the orchestrator owns state | Yes |
| 4 | A message broker with durable queues | Yes | Yes, with backoff and dead-lettering |

The mistake in both directions is common: reaching for a broker before there is a durability
requirement, or leaving a 20-minute job on rung 1 where a deploy silently kills it.

---

## Rung 1: FastAPI `BackgroundTasks`

Use it when a request triggers work that need not complete before the response — sending a
notification, writing an audit entry, pushing a record to a downstream system.

```python
# app/invoices/router.py
from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.database import get_session
from app.invoices.commands import MatchReceiptToInvoiceCommand
from app.invoices import service

router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.post("/match-receipt", status_code=202)
async def match_receipt(
    command: MatchReceiptToInvoiceCommand,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
) -> MatchReceiptResponse:
    document = await service.match_receipt_to_invoice(command, session)

    # Runs after the response is sent — pass the ID, not the ORM object
    background_tasks.add_task(service.push_document_to_tracker, document_id=document.id)

    return MatchReceiptResponse(document_id=document.id, status="processing")
```

**Use it when:** the work must happen but does not affect the response, it finishes in seconds, and
losing it occasionally is acceptable.

**Two traps.** The request's session is already closed by the time the task runs, so pass IDs and
open a fresh session inside the task. And the task runs in the same process — a deploy, a crash, or
a scale-down loses it with no record.

**Return 202, not 200,** when the response means "accepted, still working". The status code is the
contract.

---

## Rung 2: In-Process Tasks and Polling Loops

### Safe Fire-and-Forget

```python
import asyncio
import logging

logger = logging.getLogger(__name__)

_background_tasks: set[asyncio.Task] = set()


def _log_task_exception(task: asyncio.Task) -> None:
    if not task.cancelled() and task.exception() is not None:
        logger.error("Background task failed: %s", task.exception(), exc_info=task.exception())


def spawn(coro) -> asyncio.Task:
    """Schedule a coroutine, hold a reference, and log any failure."""
    task = asyncio.create_task(coro)
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    task.add_done_callback(_log_task_exception)
    return task
```

Both callbacks are load-bearing. Without the strong reference the task can be garbage-collected
mid-flight; without the exception callback its failure is never reported. See
[07-async.md](07-async.md).

### Polling Loop

For periodic work — checking an upstream system every few minutes — a plain async loop beats a
scheduler dependency.

```python
# app/workers/receipt_poller.py
import asyncio
import logging
from app.integrations.payments import PaymentsClient
from app.invoices import service

POLL_INTERVAL_SECONDS = 300
logger = logging.getLogger(__name__)


async def poll_receipts(client: PaymentsClient) -> None:
    """Poll the payments provider for new receipts and process them."""
    logger.info("Receipt poller starting")
    while True:
        try:
            receipts = await client.get_unprocessed_receipts()
            for receipt in receipts:
                await service.process_receipt(receipt)
        except asyncio.CancelledError:
            logger.info("Receipt poller shutting down")
            raise
        except Exception:
            logger.exception("Receipt polling cycle failed")
        await asyncio.sleep(POLL_INTERVAL_SECONDS)
```

Three deliberate choices:

**`except Exception` around the body is correct here** — this is a top-level loop, and one bad cycle
must not kill the poller. It is only a defect when it hides a failure a caller needed to see.

**`CancelledError` is re-raised, not swallowed.** Catching it would make the loop refuse to shut
down and hang the process on exit.

**`sleep` sits outside the `try`,** so a failed cycle still waits the full interval rather than
spinning against a broken upstream.

**The catch this design cannot fix:** run two instances of the app and both poll, processing every
record twice. A polling loop in-process is safe only at one replica, or with a lock that makes it
so.

### Wiring It to the Application Lifecycle

```python
# app/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    poller = spawn(poll_receipts(payments_client))
    yield
    poller.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await poller          # let the cancellation actually land before exiting
```

`cancel()` only *requests* cancellation. Awaiting the task afterwards is what makes shutdown
orderly instead of abrupt.

---

## Rung 3: External Workflow Orchestrator

An external orchestrator (n8n, Airflow, Temporal, Step Functions, or plain cron calling `curl`)
owns scheduling, retry, and workflow state. Your API owns one step of work and stays stateless.

The pattern is always the same: **the orchestrator calls an endpoint with a payload; the endpoint
does one unit of work and returns a result.**

```python
@router.post("/process-receipt")
async def process_receipt(
    payload: ReceiptPayload,
    session: AsyncSession = Depends(get_session),
) -> ProcessReceiptResponse:
    """Called by the orchestrator when a new receipt is detected.

    Matches the receipt to an invoice and creates the reimbursement document.
    A non-2xx response signals the orchestrator to retry.
    """
    result = await service.match_and_create_document(payload, session)
    return ProcessReceiptResponse(
        document_id=result.id,
        matched_invoice_id=result.invoice_id,
        status="matched",
    )
```

**Design principles for this rung:**

**Make endpoints idempotent.** Retry is the orchestrator's job, which means your endpoint *will* be
called twice with the same payload. Calling it twice must produce the same result, not duplicate
data. Enforce this with a unique constraint on a natural key, or an upsert
(`on_conflict_do_update`) — not with a "check then insert", which races.

**Let status codes carry meaning.** 2xx means done, 4xx means "this payload will never succeed —
don't retry", 5xx means "try again". An orchestrator retrying a 400 forever is a self-inflicted
outage.

**Keep the work under the HTTP timeout.** If a step takes minutes, either split it into several
orchestrator steps or move to rung 4.

When *your* service is the caller in this arrangement, see [13-http-clients.md](13-http-clients.md)
— the retry and idempotency rules are the same in both directions.

---

## Webhook Receiver

Inbound calls from a third party or an orchestrator. Every webhook endpoint is a public,
unauthenticated URL until you make it otherwise.

```python
# app/webhooks/router.py
import hmac
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.shared.database import get_session
from app.shared.settings import get_settings

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


@router.post("/payment-confirmed")
async def payment_confirmed(
    payload: PaymentPayload,
    x_webhook_secret: str = Header(...),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
) -> WebhookAck:
    if not hmac.compare_digest(x_webhook_secret, settings.webhook_secret):
        raise HTTPException(status_code=401, detail="invalid webhook secret")

    await service.handle_payment_confirmation(payload, session)
    return WebhookAck(status="received")
```

**Use `hmac.compare_digest`, not `==`.** A plain string comparison exits early on the first
mismatched byte, and the timing difference is enough to recover a secret.

Where the sender supports it, prefer a signature over a shared secret — an HMAC over the raw request
body proves both the sender's identity and that the payload was not modified. That requires the raw
bytes, before parsing.

**Acknowledge fast, process after.** Most webhook senders retry on timeout. If the work takes more
than a second or two, persist the payload, return 200, and process it on another rung.

---

## Rung 4: When to Add a Message Broker

Move to a broker (RabbitMQ, SQS, Redis Streams) when any of these hold:

| Signal | What the broker gives you |
|---|---|
| A job takes longer than the HTTP timeout | Decoupling from the request lifecycle |
| Multiple workers must share a work queue | Horizontal scaling with no duplicate processing |
| Jobs must survive a restart or deploy | Durable, persisted queues |
| Failures need retry with backoff | Redelivery and dead-letter queues |
| Bursts far exceed steady-state capacity | A buffer, plus prefetch-based backpressure |
| One event must fan out to several consumers | Topic/fanout exchanges instead of in-process dispatch |

None of these? Stay on rung 3. A broker adds a service to run, monitor, and secure; a dead-letter
queue to watch; and a whole class of failure that only shows up in production.

When you do move, the consumer is a Template Method (see [03-patterns.md](03-patterns.md)): the base
class owns connect, receive, dispatch, acknowledge, and error handling; subclasses implement only
`handle`. `aio-pika` is the async AMQP client.

```python
from abc import ABC, abstractmethod

class QueueConsumer(ABC):
    """Owns the receive/dispatch/ack loop. Subclasses implement handle() only."""

    def __init__(self, queue_name: str, connection_url: str) -> None:
        self._queue_name = queue_name
        self._connection_url = connection_url

    async def run(self) -> None:
        connection = await aio_pika.connect_robust(self._connection_url)
        async with connection:
            channel = await connection.channel()
            await channel.set_qos(prefetch_count=PREFETCH_COUNT)
            queue = await channel.declare_queue(self._queue_name, durable=True)
            async with queue.iterator() as messages:
                async for message in messages:
                    async with message.process():   # ack on success, requeue on exception
                        await self.handle(message.body)

    @abstractmethod
    async def handle(self, body: bytes) -> None: ...
```

Two settings decide whether this behaves under load. `prefetch_count` bounds how many unacked
messages one worker holds — without it a single consumer grabs the whole queue and the others idle.
And `message.process()` acknowledges only after `handle` returns, so a crash mid-work redelivers
rather than loses. That redelivery is exactly why **handlers must be idempotent** — at-least-once
delivery means a message you already processed can arrive again.
