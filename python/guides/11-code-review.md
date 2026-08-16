# Guide 11: Code Review

## Scope

How to review Python against these standards — what to look for, in what order, and how to phrase it.

**The governing rule: suggest, never mandate.** Every item explains *why*, and the review says
explicitly when the code is fine as it stands. A working, readable implementation that skips a
pattern is not wrong — it is a judgment call, and the review should say so rather than treat every
deviation as a defect.

---

## Two Modes of Review

**This guide governs one of two modes.** Picking the wrong one produces review that mandates what it
should suggest, or shrugs at what it should block.

| | Advisory review | Rubric audit |
|---|---|---|
| **This guide** | ✅ governs it | — |
| **Governed by** | the guides | [../rubrics/](../rubrics/) |
| **Skill** | `review-python` | `rubric-audit` |
| **Asks** | "Should this change be improved?" | "Does this violate a rule already agreed to?" |
| **Voice** | Suggest, never mandate. Always a "Looks Good" | Pass/Fail per item. No diplomacy, no style feedback |
| **Output** | Prose, correctness → design → style → optional | A compliance table, plus adversarial critique |
| **"Leave this as-is"** | Yes — often, and it is a required output | Never |
| **Blocks a merge** | No | Yes |

The two do not contradict each other, because they grade different things. **Advisory review weighs
a trade-off the reviewer does not own**, so mandating there is overreach. **A rubric audit tests a
trade-off that was already decided when the item was written**, so mandating there is the entire
point.

**The membership test decides which list a rule belongs on:** if you would ever accept *"leave this
as-is,"* it is a guide rule. If you would block a merge on it, it is a rubric item.

That test is why four of the twelve non-negotiable rules in [../RULES.md](../RULES.md) — guard
clauses, single responsibility, meaningful names, small functions — are deliberately *not* rubric
items. They bind when you write code and they are raised here, but they are not Pass/Fail decidable,
and inventing a threshold for them would make the rubric less trustworthy rather than more.

Everything below this section is advisory mode.

---

## Review Philosophy

Before raising anything, ask in order:

1. Is the code **correct**? Does it do what it is supposed to, including on the error paths?
2. Is it **readable**? Would someone else understand it without a walkthrough?
3. Does this feedback provide **measurable benefit** — testability, safety, clarity?
4. Would applying it add complexity without a clear payoff?

If 1 and 2 are satisfied and 3 is unclear, **leave it alone and say so.**

Two more rules worth stating outright:

**Never raise anything a tool should catch.** Formatting, import order, unused variables, line
length — `ruff` and a formatter own those. A human raising them wastes the one thing review is
uniquely good at.

**Review the diff against its own intent.** A change that does what it set out to do is not
improved by a request to fix something it merely touched.

---

## Severity Tiers

| Tier | Covers |
|---|---|
| **Correctness** | Bug, data loss, security issue, unhandled failure path |
| **Design** | SOLID violation, tight coupling, untestable structure |
| **Style** | Naming, type hints, magic numbers, comment quality |
| **Optional** | A pattern opportunity — state the benefit, leave the call to the author |

Always lead with correctness. Never bury a bug under style feedback.

---

## Correctness Checklist

- [ ] **Bare `except:` or a swallowed `except Exception`** — silent failures hide bugs. Log and
      re-raise, or return a meaningful error. (Legitimate at a process boundary — a request handler
      or worker loop. A defect mid-logic.)
- [ ] **Missing `await`** — a coroutine that is never awaited does nothing, and the only signal is a
      `RuntimeWarning`.
- [ ] **Blocking call in async code** — `time.sleep`, `requests`, a sync DB driver. Stalls the whole
      event loop.
- [ ] **SQL built with f-strings** — injection. Bind parameters, in raw `text()` too.
- [ ] **Naive datetimes** — `DateTime(timezone=True)` on the column, `datetime.now(timezone.utc)` in
      code.
- [ ] **N+1 query in a loop** — should be one JOIN, a batch, or `selectinload`.
- [ ] **Mutable default argument** — the default is created once and shared across every call.
- [ ] **Missing `None` check** — a function returns `X | None` and the caller doesn't handle `None`.
- [ ] **Webhook or callback with no signature check** — any caller can trigger it.
- [ ] **Secret comparison with `==`** — timing-attackable; use `hmac.compare_digest`.
- [ ] **Unbounded page size or `gather`** — a denial-of-service vector, or exhausted connections.
- [ ] **`float` for money** — `Decimal` / `Numeric`; binary floats cannot represent `0.10`.
- [ ] **Transaction not covering a multi-step write** — a partial write survives the failure.

```python
# Bug — the same list is shared by every call
def add_item(item: str, items: list[str] = []) -> list[str]:
    items.append(item)
    return items

# Fix
def add_item(item: str, items: list[str] | None = None) -> list[str]:
    if items is None:
        items = []
    items.append(item)
    return items
```

---

## Design Checklist

**Single responsibility — one unit doing several jobs.** Look for functions that validate, persist,
and notify in one block.

```
Suggestion: process_receipt() handles validation, the database write, and the downstream
push in sequence. If those start changing independently, extracting the push into its own
function or background task would let each change on its own. Leave it as-is if this flow
is stable.
```

**Tight coupling — a concrete dependency constructed inside a class.** The tell is a test you cannot
write without a network connection.

```python
# Flag
class InvoiceService:
    def __init__(self) -> None:
        self._tracker = ExternalTrackerClient()   # hardcoded, untestable

# Suggest
class InvoiceService:
    def __init__(self, tracker_client: TrackerClient) -> None:
        self._tracker = tracker_client
```

**Missing type hints on a public signature.**

```python
# Flag
def process(items, config):

# Suggest
def process(items: list[Invoice], config: ProcessConfig) -> ProcessResult:
```

**Over-wide parameter types on return, over-narrow on input.** Accept `Iterable[User]`, return
`list[User]`.

**`print()` instead of structured logging.**

```python
# Flag
print(f"Processing invoice {invoice_id}")

# Suggest
logger.info("Processing invoice %s", invoice_id)
```

Note the `%s` placeholder rather than an f-string: the formatting is deferred until the record is
actually emitted, and log aggregators can group by the message template.

**Abstraction with a single implementation and no test double.** A Protocol wrapping one concrete
class that nothing ever swaps is indirection without a payoff. Say so.

---

## Style Checklist

Raise these selectively, and never at the expense of the tiers above.

**Magic numbers:**
```python
# Flag
await asyncio.sleep(300)
if retry_count > 5:

# Suggest
POLL_INTERVAL_SECONDS: Final[int] = 300
MAX_RETRY_COUNT: Final[int] = 5
```

**Non-PEP-8 naming:**
```python
# Flag
def getUserById(userId):

# Suggest
def get_user_by_id(user_id: UUID) -> User | None:
```

**`I`-prefixed interfaces** — Python's convention gives the plain name to the abstraction:
`UserRepository` (Protocol) and `PostgresUserRepository` (implementation), not `IUserRepository`.

**Outdated idioms:**

| Flag | Suggest | Why |
|---|---|---|
| `Optional[X]`, `List[X]`, `Dict[K, V]` | `X \| None`, `list[X]`, `dict[K, V]` | Built-in generics, 3.9/3.10+ |
| `class Config: orm_mode = True` | `model_config = {"from_attributes": True}` | Pydantic v1 spelling; silently inert in v2 |
| `datetime.utcnow()` | `datetime.now(timezone.utc)` | `utcnow()` returns a *naive* datetime — deprecated |
| `== None`, `== True` | `is None`, `is True` | Except in SQLAlchemy filters, where `.is_()` is required |
| `%` or `.format()` in log calls | `logger.info("msg %s", value)` | Deferred formatting |

---

## Optional Tier

Raise these only with a concrete benefit for *this* codebase, and say the decision is the author's.

- **Command model** — when a service function takes five-plus plain parameters, a Pydantic model
  bundles them and moves validation to the boundary.
- **Result model** — when a function raises for outcomes the caller always catches (already paid,
  not found), a `Result` makes the expected path explicit.
- **Protocol** — only when the dependency will genuinely be swapped or faked.
- **Repository layer** — only with multiple data stores, or a team needing explicit contracts.

---

## Patterns to Watch For

| What you'll see | Issue | Suggestion |
|---|---|---|
| `except Exception as e: print(e)` | Swallows to stdout | `logger.exception(...)`, then re-raise or return an error |
| `session = SessionLocal()` inside a function | New session per call, no cleanup | `Depends(get_session)` or `async with` |
| Flat `models/`, `services/`, `repos/` | Type-first layout | Group by domain: `invoices/`, `users/` |
| `return None` with no `\| None` in the return type | Caller cannot know | Annotate `-> Invoice \| None` |
| A route returning a SQLAlchemy model | Leaks internal fields; bypasses the response schema | Return a Pydantic response model |
| `asyncio.create_task` with no reference or callback | Failures vanish; task may be GC'd | Hold a reference, add a done callback |
| A `Depends()` session used in a background task | Already closed by then | Pass IDs; open a session in the task |
| `Base.metadata.create_all` at startup | Diverges from migration history | Alembic owns the schema |
| A class with one method and no state | A function with extra steps | Make it a function |
| A `@classmethod create()` that just calls `__init__` | Factory with nothing to decide | Delete it |
| Duplicated validation in both model and service | The two will drift | Keep it in one place |

---

## What NOT to Flag

These are correct Python and get flagged wrongly, most often by reviewers carrying habits from
statically-typed or more ceremonious languages.

| Might look wrong | Why it is fine |
|---|---|
| `items = []` in a function body | Only a bug as a *default parameter* |
| `for i, item in enumerate(...)` | Short loop names are idiomatic |
| No explicit `return None` | Python returns `None` implicitly |
| List and dict comprehensions | Idiomatic — do not expand into explicit loops |
| Module-level `settings`, `engine` | Modules are singletons; this is the Python way |
| No Protocol for a simple dependency | Duck typing is valid; add one when swappability matters |
| `@dataclass` with no hand-written `__init__` | The decorator generates it |
| A module of functions with no class | A module is a perfectly good unit of responsibility |
| A test double that inherits nothing | Structural typing — a Protocol needs no base class |
| `*args` / `**kwargs` on a genuine pass-through | Correct when forwarding to a wrapped callable |
| A leading underscore instead of enforced privacy | The convention *is* the mechanism |
| `if not items:` instead of `len(items) == 0` | Idiomatic truthiness on a collection |

---

## Output Format

```
## Code Review: [file or component]

### Correctness
- [issue] — [why it matters] — [fix]

### Design
- [suggestion] — [benefit] — [note if the current code is acceptable as-is]

### Style
- [suggestion] — [before / after]

### Looks Good
- [what the code does well]
```

Always include **Looks Good**, and be specific in it — "clean guard clauses at the top of
`create_invoice`" teaches more than "nice work". Naming what is right reinforces the pattern as
effectively as naming what is wrong.
