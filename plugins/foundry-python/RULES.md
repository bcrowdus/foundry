# RULES.md — python-pattern-practices

The ruleset for any project using this framework. A consuming project's own `CLAUDE.md` may add
rules on top of these and may override any of them — it never needs to repeat what is here, and a
stale copy is worse than no copy.

Paths below are relative to this file. In a skill, reach them through `${CLAUDE_PLUGIN_ROOT}`.

---

## Precedence

**These rules take precedence over general Python guidance in a personal or global `CLAUDE.md`.**
Where the two disagree about Python, this file and its guides win.

**The consuming project's `CLAUDE.md` takes precedence over this file.** A project that needs to
deviate says so explicitly and gives the reason.

Weakest to strongest: **global → this framework → the project.** Non-Python guidance in a global
`CLAUDE.md` — how to answer, when to ask, review etiquette — is untouched by this file and still
applies.

---

## Two modes of review

The framework reviews code two different ways, and conflating them produces feedback that mandates
what it should suggest and shrugs at what it should block.

| | Advisory review | Rubric audit |
|---|---|---|
| **Skill** | [`review-python`](skills/review-python/SKILL.md) | [`rubric-audit`](skills/rubric-audit/SKILL.md) |
| **Asks** | "Should this change be improved?" | "Does this violate a rule already agreed to?" |
| **Governed by** | [guides/11-code-review.md](guides/11-code-review.md) | [rubrics/](rubrics/) |
| **Voice** | Suggest, never mandate. Always a "Looks Good" section | Pass/Fail per item. No diplomacy, no style feedback |
| **Output** | Suggestions in sentences, grouped correctness → design → style → optional | A compliance table, plus adversarial critique |
| **May say "leave this as-is"** | Yes — often | Never |

They do not conflict, because they grade different things. Advisory review weighs a tradeoff the
reviewer does not own, so mandating there is overreach. A rubric audit tests a tradeoff that was
already decided when the item was written, so mandating there is the entire point.

**The membership test decides which list a rule goes on:** if you would ever accept "leave this
as-is," it is a guide rule, not a rubric item.

---

## Non-Negotiable Rules

Apply these without being asked, at generation time. The right-hand column says how each is
enforced afterward.

**A rule is what you do; the rubric item is what blocks a merge. They are allowed to differ, and
where they do the difference is stated in the right-hand column.** Rule 1 says "always" and means
it — annotate every signature you write, including in tests. Its enforcement is narrower because the
shipped gate config deliberately exempts test return annotations and generated Alembic migrations.
Reading the narrower enforcement as permission to skip the rule inverts the relationship: the gate
is a floor, never a specification.

| # | Rule | Enforced as |
|---|---|---|
| 1 | **Type hints on every function signature** — every parameter and the return type, always | L1-20 (gate, over the paths the gate lints) |
| 2 | **Constructor injection** — never construct a concrete dependency inside the class that uses it | L1-21 (review) |
| 3 | **Define the interface first** — a `Protocol` or `ABC` before the concrete class, when the dependency will be injected or faked | L1-22 (review) |
| 4 | **No magic numbers or strings** — any literal carrying meaning becomes a named constant or an `Enum` | L1-23 (review) |
| 5 | **Guard clauses at function entry** — validate at the top, return or raise early; never nest the happy path | Advisory only |
| 6 | **Single responsibility** — if describing it needs an "and", split it | Advisory only |
| 7 | **Meaningful names** — no abbreviations outside domain-standard ones; no single letters outside loops and math | Advisory only |
| 8 | **Small functions** — past roughly 20 lines, question whether it has one job | Advisory only |
| 9 | **No bare `except:`** — catch the specific exception type. A broad `except Exception` is legitimate only at a process boundary | L1-08 (review) |
| 10 | **`async def` for I/O** — database, HTTP, queue, and file operations are always async | L1-25 (review) |
| 11 | **Never a mutable default argument** — `def f(items: list[str] \| None = None)`, then default inside | L1-24 (gate) |
| 12 | **Timezone-aware datetimes** — `datetime.now(timezone.utc)` and `DateTime(timezone=True)`; never `datetime.utcnow()` | L1-12 (review) |

**Rules 5–8 are "advisory only" by design, not by omission.** They are binding when you write code
and they are raised in advisory review, but they are not Pass/Fail decidable, so putting them in the
rubric with an invented threshold would make the rubric less trustworthy. See
[rubrics/L1-python-fastapi.md](rubrics/L1-python-fastapi.md#non-negotiables-that-are-deliberately-not-rubric-items).

---

## Guide Index

Read the relevant guide before writing code in that area.

| Guide | Read it when |
|---|---|
| [guides/00-quick-reference.md](guides/00-quick-reference.md) | You need the rules across several areas at once, or a fast orientation |
| [guides/01-style.md](guides/01-style.md) | Naming, type hints, function and class shape, exceptions, module layout |
| [guides/02-solid.md](guides/02-solid.md) | Applying SOLID; choosing between `Protocol` and `ABC` |
| [guides/03-patterns.md](guides/03-patterns.md) | Deciding whether a design pattern is warranted |
| [guides/04-data-access.md](guides/04-data-access.md) | SQLAlchemy, PostgreSQL, Alembic migrations |
| [guides/05-di-ioc.md](guides/05-di-ioc.md) | Wiring dependencies; `Depends()`, composition roots, lifetimes |
| [guides/06-command-pattern.md](guides/06-command-pattern.md) | Modeling an operation as a named command; result types |
| [guides/07-async.md](guides/07-async.md) | `asyncio`, concurrency, timeouts, background tasks |
| [guides/08-testing.md](guides/08-testing.md) | pytest, fixtures, test doubles, unit vs. integration |
| [guides/09-api-fastapi.md](guides/09-api-fastapi.md) | FastAPI routers, Pydantic schemas, settings, error handling |
| [guides/10-messaging.md](guides/10-messaging.md) | Background work, polling, webhooks, message brokers |
| [guides/11-code-review.md](guides/11-code-review.md) | Reviewing Python against these standards |
| [guides/12-tooling.md](guides/12-tooling.md) | Configuring ruff and pyright to enforce these rules |
| [guides/13-http-clients.md](guides/13-http-clients.md) | Calling another service over HTTP — client structure, timeouts, retries |
| [guides/14-sql-postgresql.md](guides/14-sql-postgresql.md) | Writing SQL against PostgreSQL — bind parameters, money, commits, upserts |
| [guides/15-cli.md](guides/15-cli.md) | Building a command-line tool for people and agents — output, exit codes, credentials |

---

## Defaults

Where a guide offers a choice, these are the starting points. Each has a documented escalation
threshold — move off the default when a signal in the relevant guide says to, not by preference.

| Concern | Default | Escalate to |
|---|---|---|
| Data access | Service functions taking an `AsyncSession` | A Repository layer — [guides/04-data-access.md](guides/04-data-access.md) |
| Operations | A Pydantic command model + a service function | A CommandBus — [guides/06-command-pattern.md](guides/06-command-pattern.md) |
| Dependency wiring | `Depends()` (web) or a composition root (worker) | `dependency-injector` — [guides/05-di-ioc.md](guides/05-di-ioc.md) |
| Background work | `BackgroundTasks` or an `asyncio` task | An orchestrator, then a broker — [guides/10-messaging.md](guides/10-messaging.md) |
| Interfaces | `Protocol` | `ABC`, when the base carries shared code — [guides/02-solid.md](guides/02-solid.md) |
| Data containers | `@dataclass` internally, Pydantic at boundaries | — |
| Command-line tools | Typer | `argparse`, only where the tool must be standard library only — [guides/15-cli.md](guides/15-cli.md) |

**Simpler is the default for a reason.** Do not introduce a repository, a bus, a container, or a
broker without naming the specific signal that justifies it.

---

## When Generating Code

1. Read the relevant guide before writing.
2. Apply type hints, guard clauses, and constructor injection without being asked.
3. Show the `Protocol` or `ABC` alongside the concrete class — not just the concrete — when the
   dependency is injected.
4. **Group modules by domain, not by type.** `users/` and `orders/`, each containing its own model,
   service, and router — not flat `models/`, `services/`, `repositories/` directories.
5. Include a matching test file when generating a new service or handler.
6. Prefer composition over deep inheritance.
7. Use `@dataclass` for internal data containers; Pydantic `BaseModel` at trust boundaries (HTTP
   bodies, config, external payloads) where validation is needed.
8. Default to `async def` for anything touching I/O.
9. **State the trade-off** when choosing a pattern over the simpler default, or the simpler default
   over a pattern. Name what was rejected and why.

## When Reviewing Code

Pick the mode first — see **Two modes of review** above — then follow that mode's rules.

For **advisory** review, load [guides/11-code-review.md](guides/11-code-review.md). In short:

1. **Suggest, never mandate** — frame feedback as "consider X, because Y."
2. Say so explicitly when correct code merely differs in style or structure from these guides.
3. Give before/after code for every suggestion, not just a description.
4. Group feedback: **correctness → design → style → optional**. Lead with correctness.
5. Say **"leave this as-is"** when a pattern would add complexity without a clear payoff.
6. Never raise what a formatter or linter should catch — `ruff` and `pyright` own formatting, import
   order, naming conventions, unused names, and type correctness.
7. Always include a "Looks Good" section, and be specific in it.

**Rules 2 and 3 above have no tool.** Constructor injection and interface-first design are the
structural judgments no linter can make — spend review attention there.
