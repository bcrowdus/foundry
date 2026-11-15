# Layer 1 — Python / FastAPI Stack Rubric

| Field | Value |
|---|---|
| Layer | 1 |
| Version | 2.4.0 |
| Applies to | Python 3.12+, FastAPI backends |
| Owned by | The framework — a consuming project never edits this file |

A future Next.js or C# adoption gets its own Layer 1 file; this one never mixes stacks. A second
*kind of Python* in the same repository — a Streamlit or other synchronous UI — is not a second
stack: it is this rubric applied to a narrower set of paths. See
[README.md](README.md#how-scope-is-decided).

**Deliberately language-specific** — enforceability requires concreteness. Prefer `verify: gate`
wherever a linter, type checker, or test runner can decide the item mechanically; the audit skill
reads gate output for those rather than eyeballing the code.

Every item is Pass/Fail decidable. The four non-negotiable rules that are *not* decidable — guard
clauses, single responsibility, meaningful names, small functions — stay in
[../RULES.md](../RULES.md) and are raised in advisory review. See [README.md](README.md).

---

## Items

| ID | Title | Severity | Verify | Source |
|---|---|---|---|---|
| L1-01 | Ruff clean | blocker | gate | v1.0.0, split 2026-08-23 |
| L1-02 | Strict typing (pyright) | blocker | gate | v1.0.0, retargeted 2026-08-16 |
| L1-03 | Pydantic at the API boundary | blocker | review | v1.0.0 |
| L1-04 | Inbound models forbid extras | major | review | v1.0.0 |
| L1-05 | No blocking IO in async paths | blocker | review | v1.0.0 |
| L1-06 | Shared async HTTP client | major | review | v1.0.0 |
| L1-07 | Explicit httpx timeouts | blocker | review | v1.0.0 |
| L1-08 | Typed exceptions, mapped responses | blocker | review | v1.0.0 |
| L1-09 | Dependency injection over module state | major | review | v1.0.0 |
| L1-10 | No long work in request handlers | major | review | v1.0.0 |
| L1-11 | Settings via pydantic-settings | major | review | v1.0.0 |
| L1-12 | Timezone-aware datetimes only | major | review | v1.0.0 |
| L1-13 | Rubric-named test cases exist | blocker | test | v1.0.0, split 2026-08-23 |
| L1-14 | Coverage floor | major | gate | v1.0.0 |
| L1-15 | pathlib for paths | minor | review | v1.0.0 |
| L1-16 | No `print()` outside entry points | minor | gate | v1.0.0, split 2026-08-23 |
| L1-17 | Parameterized queries | blocker | review | v1.0.0 |
| L1-18 | Safe subprocess and automation input | blocker | review | v1.0.0 |
| L1-19 | Declared lockfile tracked | major | gate | v1.0.0, split twice 2026-08-23 |
| L1-20 | Type hints on every signature the gate lints | blocker | gate | non-negotiable 1, scoped 2026-08-23 |
| L1-21 | Constructor injection | blocker | review | non-negotiable 2 |
| L1-22 | Interface declared for injected dependencies | major | review | non-negotiable 3 |
| L1-23 | Named constants for meaningful literals | major | review | non-negotiable 4 |
| L1-24 | No mutable default arguments | blocker | gate | non-negotiable 11 |
| L1-25 | `async def` for I/O | blocker | review | non-negotiable 10 |
| L1-26 | Justified `Any` | major | review | split from L1-02, 2026-08-23 |
| L1-27 | Mocked boundaries, no live network in unit tests | blocker | review | split from L1-13, 2026-08-23 |
| L1-28 | Module loggers with deferred formatting | minor | review | split from L1-16, 2026-08-23 |
| L1-29 | Python version pinned | major | review | split from L1-19, 2026-08-23 |
| L1-30 | Justified `noqa` | minor | review | split from L1-01, 2026-08-23 |
| L1-31 | Dependencies managed by a lockfile tool | major | review | split from L1-19, 2026-08-23 |

**IDs L1-01 through L1-19 are stable across the v1.0.0 → v2.0.0 conversion.** Only L1-02's target
changed. Existing Layer 2 and Layer 3 rubrics that reference them stay valid.

---

## Requirements

**L1-01 — Ruff clean.** `ruff check` passes with the repository's committed configuration and zero
warnings. Decided from ruff's exit status. The selected `RUF` rules include `RUF100`, so an unused
`noqa` fails here; whether a *used* one carries a justification is **L1-30**, which no linter can
decide.
→ [../guides/12-tooling.md](../guides/12-tooling.md)

**L1-02 — Strict typing (pyright).** `pyright` passes with `typeCheckingMode` set explicitly to
`strict` in the committed configuration. No untyped function definitions. Decided from pyright's
output plus the committed configuration; the `Any` justification is **L1-26**.
→ [../guides/12-tooling.md](../guides/12-tooling.md)

> **Corrected 2026-08-16.** v1.0.0 of this item read *"mypy passes in strict mode."* That
> contradicted [../guides/12-tooling.md](../guides/12-tooling.md), which argues pyright over mypy
> and lists "CI is running mypy" as a symptom of misconfiguration. The rubric was wrong, not the
> guide.

**L1-03 — Pydantic at the API boundary.** All request and response bodies are declared Pydantic
models. Raw dicts never cross the API boundary in either direction.
→ [../guides/09-api-fastapi.md](../guides/09-api-fastapi.md)

**L1-04 — Inbound models forbid extras.** Pydantic models for inbound payloads set
`model_config = ConfigDict(extra="forbid")` so unexpected fields fail loudly instead of passing
silently.
→ [../guides/09-api-fastapi.md](../guides/09-api-fastapi.md)

**L1-05 — No blocking IO in async paths.** No synchronous blocking calls (`requests`, `time.sleep`,
synchronous file IO, blocking DB drivers) inside async route handlers or async tasks. Blocking work
runs via a threadpool/executor or an async-native library.
→ [../guides/07-async.md](../guides/07-async.md)

**L1-06 — Shared async HTTP client.** `httpx.AsyncClient` instances are created once via app
lifespan or dependency injection and reused. Clients are never constructed per-request.
→ [../guides/13-http-clients.md](../guides/13-http-clients.md)

**L1-07 — Explicit httpx timeouts.** Every httpx call carries an explicit timeout configuration;
`timeout=None` is prohibited. Concretely satisfies L0-04.
→ [../guides/13-http-clients.md](../guides/13-http-clients.md)

**L1-08 — Typed exceptions, mapped responses.** Domain errors are raised as typed exception classes
and translated to structured HTTP error responses via registered exception handlers. Bare `except:`
is prohibited; `except Exception` requires re-raise or defined failure handling per L0-03, and is
legitimate only at a process boundary.
→ [../guides/09-api-fastapi.md](../guides/09-api-fastapi.md), [../guides/01-style.md](../guides/01-style.md)

**L1-09 — Dependency injection over module state.** Shared resources (clients, settings, sessions)
are provided through FastAPI `Depends` or lifespan state. No mutable module-level singletons outside
declared app state.
→ [../guides/05-di-ioc.md](../guides/05-di-ioc.md)

**L1-10 — No long work in request handlers.** Work expected to exceed a few seconds (document
parsing, browser automation) is not executed inside a request handler. It is queued (task queue, or
`BackgroundTasks` with defined limits) and the endpoint returns a trackable job reference.
→ [../guides/10-messaging.md](../guides/10-messaging.md)

**L1-11 — Settings via pydantic-settings.** All configuration is declared in a `pydantic-settings`
`BaseSettings` class sourced from environment variables. Concretely satisfies L0-10.
→ [../guides/09-api-fastapi.md](../guides/09-api-fastapi.md)

**L1-12 — Timezone-aware datetimes only.** All datetime objects are timezone-aware
(`datetime.now(timezone.utc)`, not `datetime.utcnow()`), and SQLAlchemy columns use
`DateTime(timezone=True)`. Naive datetimes are prohibited. Concretely satisfies L0-12.
→ [../guides/04-data-access.md](../guides/04-data-access.md)

**L1-13 — Rubric-named test cases exist.** Every test case enumerated in the feature's Layer 3
rubric exists in pytest with the specified name and asserts what the rubric says it asserts. Decided
by inspecting the tests, not by the runner's exit status — a green suite says nothing about tests
that were never written. Mocked boundaries are **L1-27**.
→ [../guides/08-testing.md](../guides/08-testing.md)

**L1-14 — Coverage floor.** Project-wide line coverage is at least the floor declared in the
consuming project's `CLAUDE.md`, defaulting to 80%, enforced in the mechanical gate
(`--cov-fail-under`). Decided from gate output alone.
→ [../guides/08-testing.md](../guides/08-testing.md)

> **Corrected 2026-08-16.** v2.0.0 of this item required coverage *"of new or changed code."* The
> gate command is `--cov-fail-under`, which measures the whole project — so the item promised
> something its own `verify: gate` mode could not decide, and the audit is forbidden from judging a
> gate item by eye. The wording now matches what is actually enforced. *Rejected alternative:*
> adding `diff-cover` to the gate to make the original wording true — more tooling than the
> guarantee is worth at this scale. It stays available if per-change coverage later earns its keep.

**L1-15 — pathlib for paths.** Filesystem paths use `pathlib.Path`. String concatenation or
`os.path` joining for new code is prohibited.

**L1-16 — No `print()`.** Decided from ruff's output — the `T20` rules are selected in the gate
config, with no exemption. An executable script entry point that legitimately prints declares a
`per-file-ignores` entry for `T20` naming that file, which makes the exemption reviewable in the
committed config rather than stated in words only. The logger and formatting obligations are **L1-28**.

> **Corrected 2026-08-23.** This item read *"prohibited outside executable script entry points"*
> while the shipped ruff config selects `T20` everywhere. The mismatch ran the safe direction — the
> gate was stricter than the rule — but it still put the audit in an impossible position: a `print`
> in a CLI entry point fails the gate, and `rubric-audit` is forbidden from re-judging a gate item
> by eye *in either direction*. The exemption now lives where the gate can see it.
→ [../guides/01-style.md](../guides/01-style.md)

**L1-17 — Parameterized queries.** Where a database is used, all queries are parameterized —
including raw `text()`. F-string or concatenation interpolation of values into query text is
prohibited.
→ [../guides/14-sql-postgresql.md](../guides/14-sql-postgresql.md)

**L1-18 — Safe subprocess and automation input.** `subprocess` calls never use `shell=True` with
interpolated input. Browser automation never injects unsanitized external strings into
`page.evaluate` or selectors.

**L1-19 — Declared lockfile tracked.** The lockfile the project declares is committed and tracked.
Concretely satisfies L0-11, and is decided the same way — from the **Lockfile** gate command. That
command proves one thing: a named file is tracked. It says nothing about which tool produced it
(**L1-31**) or which interpreter will run (**L1-29**).
→ [../guides/12-tooling.md](../guides/12-tooling.md)

**L1-20 — Type hints on every signature the gate lints.** Every function parameter and return type
is annotated, including `-> None`, across every path the gate's linter covers. Enforced by ruff's
`ANN` rules plus pyright.

> **Scoped 2026-08-23.** The item read "every signature" while the shipped gate config exempts two
> paths — `ANN201` under `tests/`, so a test function needs no return annotation, and `ALL` under
> `alembic/versions/`, which is generated code. Both exemptions are deliberate and stated in
> [../templates/pyproject-tooling.toml](../templates/pyproject-tooling.toml); the item's text now
> matches them instead of claiming a reach the gate does not have. A project that narrows its own
> exemptions widens this item with them, automatically.
→ [../guides/01-style.md](../guides/01-style.md)

**L1-21 — Constructor injection.** No class constructs a concrete dependency inside itself. Every
dependency arrives through `__init__` or as a function parameter. The tell of a failure is a test
that cannot run without a network connection.
→ [../guides/05-di-ioc.md](../guides/05-di-ioc.md)

**L1-22 — Interface declared for injected dependencies.** Where a dependency is injected *and* faked
in a test, a `Protocol` (or `ABC` where the base carries shared code) declares its contract, and the
consumer's annotation names that abstraction rather than the concrete class. A dependency with one
implementation and no test double does not need one — see [../guides/02-solid.md](../guides/02-solid.md).
→ [../guides/02-solid.md](../guides/02-solid.md)

**L1-23 — Named constants for meaningful literals.** Any literal carrying domain meaning — a
timeout, a retry ceiling, a page size, a status string — is a module-level `Final` constant or an
`Enum` member. Literals with no meaning beyond themselves (`0`, `1`, `""` as an initial value) are
exempt.
→ [../guides/01-style.md](../guides/01-style.md)

**L1-24 — No mutable default arguments.** No parameter defaults to a `list`, `dict`, `set`, or other
mutable. The signature takes `| None` and the default is constructed inside the body. Enforced by
ruff `B006`.
→ [../guides/01-style.md](../guides/01-style.md)

**L1-25 — `async def` for I/O.** Any function performing database, HTTP, queue, or file I/O is
declared `async def` and awaited by its callers. A synchronous I/O function requires a documented
reason — a CLI entry point or a sync-only third-party library with no async equivalent.
→ [../guides/07-async.md](../guides/07-async.md)

**L1-26 — Justified `Any`.** Every use of `typing.Any` carries a justification comment on the same
line. No tool decides this: pyright accepts `Any` by construction, and the gate config ignores ruff's
`ANN401` precisely so that a deliberate `Any` is possible. An unjustified `Any` is a Fail.
→ [../guides/01-style.md](../guides/01-style.md)

**L1-27 — Mocked boundaries, no live network in unit tests.** External services are mocked at the
client boundary (`respx`, `monkeypatch`); unit tests make no live network calls. A test that reaches
the network is a Fail even when it passes — it passes for reasons the suite does not control.
→ [../guides/08-testing.md](../guides/08-testing.md)

**L1-28 — Module loggers with deferred formatting.** All logging goes through a module-level logger
(`logging` or `structlog`) with deferred `%s` formatting, never an f-string or `%` applied before the
call. Decided by reading the code; ruff's `G` rules catch some of this and are not relied on for the
verdict.
→ [../guides/01-style.md](../guides/01-style.md)

**L1-29 — Python version pinned.** The interpreter version is pinned somewhere the project declares
— a `.python-version` file, a `requires-python` bound narrow enough to be a pin rather than a floor,
or a container base image. Decided by reading the declaration: no linter, type checker, or
repository-state command observes which interpreter a contributor will actually run.
→ [../guides/12-tooling.md](../guides/12-tooling.md)

**L1-30 — Justified `noqa`.** Every inline `noqa` carries a justification comment saying why the
rule is being suppressed here. Ruff decides whether a suppression is *used* (`RUF100`); no tool can
decide whether it is *explained*, which is the part that matters when someone reads it a year later.

**L1-31 — Dependencies managed by a lockfile tool.** Dependencies are resolved and pinned by a
lockfile tool — `uv` or `poetry` — rather than by a hand-maintained list. Decided by reading the
project's dependency configuration: a tracked file proves a file exists, never how it was produced
or whether it is complete.
→ [../guides/12-tooling.md](../guides/12-tooling.md)

---

## Non-negotiables that are deliberately not rubric items

These four remain binding at generation time and are raised in **advisory** review. They are
excluded here because they are not Pass/Fail decidable, and forcing an arbitrary threshold on them
would make the rubric less trustworthy, not more.

| Rule | Why it is advisory |
|---|---|
| Guard clauses at function entry | "Never nest the happy path" is a shape judgment; a two-branch function that reads well is not a defect |
| Single responsibility | The "needs an *and* to describe it" test depends on how you describe it |
| Meaningful names | Partly covered by ruff `N` rules; the rest is taste with no decidable boundary |
| Small functions | "Roughly 20 lines" is a prompt to re-read, not a limit. A hard line count invites gaming |

---

## Change log

| Date | Change |
|---|---|
| 2026-08-23 | v2.4.0. L1-16 corrected: it exempted entry points in prose while the gate config selects `T20` with no exemption, so a legitimate `print` in a CLI failed a gate the item said it passed. The exemption is now a declared `per-file-ignores` entry — the one place the audit is allowed to read. This is the inverse of the other gate mismatches: the item claimed *less* than the command enforced, which fails closed and is why it survived four rounds. |
| 2026-08-23 | v2.3.0. Two more items claimed more than their command decides — found by review, not by `check_gate_coverage`, which verifies that a gate item *names* a command and cannot judge whether its prose has outgrown one. L1-01 asserted a justification comment on every `noqa`, which ruff cannot read; that half is **L1-30** (`review`), and L1-01 is exactly "ruff exits clean". L1-19 asserted `uv` or `poetry` specifically, which "a named file is tracked" cannot establish — and the consuming template contradicted it by offering `requirements.lock`; the tool obligation is **L1-31** (`review`), L1-19 is exactly "the declared lockfile is tracked", and the template no longer suggests a lockfile the rubric would fail. |
| 2026-08-23 | v2.2.0. Two items still claimed more than their gate could decide, missed by the v2.1.0 pass. L1-19 asserted a pinned Python version, which the Lockfile command cannot observe — that half is now **L1-29** at `verify: review`, and L1-19 is exactly "the lockfile is tracked". L1-20 said "every signature" while the shipped ruff config exempts test return annotations and generated Alembic migrations; its text is now scoped to what the gate lints, with the exemptions named. No ID reused, no obligation dropped. |
| 2026-08-23 | v2.1.0. Three `verify: gate` items carried obligations no gate command could decide, so each was split rather than reclassified — the mechanical half keeps its ID and its gate verdict, the judged half becomes a new item. L1-02 → **L1-26** (justified `Any`, review). L1-13 → **L1-27** (mocked boundaries, review); L1-13 itself moves from `gate` to `test`, which is what it always was. L1-16 → **L1-28** (module loggers and deferred formatting, review); L1-16 keeps the `print()` half, which ruff's `T20` does decide. L1-19 unchanged in substance; it now names the **Lockfile** gate command. No ID reused, no obligation dropped, no severity lowered. |
| 2026-08-16 | v2.0.1. L1-14 reworded from coverage "of new or changed code" to a project-wide floor, matching the `--cov-fail-under` gate it is verified by. No item added, removed, or renumbered. |
| 2026-08-16 | v2.0.0. Converted from `L1-python-fastapi.json` v1.0.0. L1-01..L1-19 keep their IDs and requirement text. L1-02 retargeted from mypy to pyright (see the correction note on that item). L1-20..L1-25 added, absorbing the six Pass/Fail-decidable non-negotiable rules from `CLAUDE.md`. Guide cross-links added to every item. |
