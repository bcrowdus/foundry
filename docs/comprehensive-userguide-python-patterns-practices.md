# Comprehensive User Guide: Python Patterns & Practices

This guide explains how to use Foundry's independent Python pillar in a real software project. It
covers every file under `python/`, the six skills, the `python-auditor` agent, the layered rubric
model, the vendored tool configuration, the repository validation that protects the pillar, and the
places where Python composes with Foundry's brain and SDLC pillars without depending on either.

The Python pillar is a standards framework, not an importable Python package. It supplies guidance,
review behavior, project bootstrap behavior, and merge-gating rubrics. A consuming application owns
its source code, domain rules, gate commands, local L2/L3 rubrics, CI, and any project-specific
agents.

> **Current-tree count note.** The authoritative item tables contain **20 L0 items** (`L0-01`
> through `L0-20`) and **31 L1 items** (`L1-01` through `L1-31`). A few orientation sentences in
> `python/README.md` and `python/FRAMEWORK.md` still say 17 and 25. Use the item tables, not those
> stale summary counts, when estimating or performing an audit.

## 1. What the Python pillar is

The pillar has two complementary halves:

| Half | Question | Authority | Effect |
|---|---|---|---|
| Guides | “Should this code be improved?” | `python/guides/` | Advisory; suggestions and trade-offs |
| Rubrics | “Does this violate a rule already agreed to?” | `python/rubrics/` plus declared project rubrics | Pass/Fail; may block a merge |

The distinction is intentional. A guide can say a repository layer would not earn its complexity
yet. A rubric item cannot negotiate: if the observable condition fails, the result is `FAIL`.

The membership test for a new standard is simple:

- If a reviewer could reasonably say “leave this as-is,” it belongs in a guide.
- If the team would block a merge every time the condition fails, express it as a Pass/Fail rubric
  item.

The framework's other organizing rule is:

> **Guidance plugs in. Anything a tool executes gets vendored.**

Guides, shared rubrics, skills, and the default agent remain in the installed Foundry plugin. Ruff,
pyright, pytest, coverage, pre-commit, lockfile checks, and CI need project-local configuration, so
their configuration is copied or merged into the consuming repository.

## 2. Installation and first use

Foundry is installed once; there is no separate Python-pillar installation.

```text
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-sdlc      # role agents and delivery flow
/plugin install foundry-python    # Python standards and rubrics
/plugin install foundry-brain     # knowledge capture
```

In a Python project, invoke the bootstrap skill with a plain free-form argument:

```text
/init-standards initialize this FastAPI service; source is src/invoice_api and tests are tests
```

Skills accept **one free-form argument string**. They do not implement CLI-style `--flags`. A
request such as `scope=src layers=L0,L1` is acceptable prose, but `/rubric-audit --scope src` should
not be documented or relied on as a formal parser contract.

After bootstrap, the normal development loop is:

```text
initialize → architect → implement → run gate → audit → remediate → re-audit
                                               ↘ record uncovered finding
                                                  ↘ promote after second occurrence
```

Advisory review can be run at any point where feedback is useful. It is not a substitute for the
audit.

## 3. Framework contract: what each side owns

### The plugin provides

- The authoritative Python ruleset and 12 generation-time non-negotiables.
- Fifteen guides: quick reference plus guides 01 through 14.
- Shared L0 and L1 rubrics.
- Six skills for bootstrap, architecture, audit, remediation, promotion, and advisory review.
- A generic `python-auditor` agent.
- Templates for ruff, pyright, pytest, pre-commit, project declarations, and L2/L3 rubrics.

### Every consuming project must provide

1. A `## Python Standards` declaration in its `CLAUDE.md`.
2. Project-local gate configuration and executable gate commands.
3. A `rubrics/` directory and a `rubrics/L3/` directory.

The declaration tells skills facts they must not guess:

- Which layers are in force.
- Which paths each layer applies to.
- Which item-level scope exceptions are approved and why.
- Exactly how lint, types, tests, coverage, and lockfile checks run.
- Any project overrides and their reasons.
- Domain facts the source code does not reveal.

### A project may add

- A short `Domain context` section.
- L2 integration/domain rubrics after recurring evidence appears.
- L3 feature rubrics created before implementation.
- Project-specific agents that supply richer domain knowledge.
- A project workflow or slash command that sequences the skills.
- CI that runs the exact gate commands declared in `CLAUDE.md`.

The framework never discovers project rubrics by filename. A rubric is active only when the project
declares it. This prevents a stray, retired, or experimental file from silently changing what blocks
a merge.

## 4. Rules that apply whenever code is generated

The 12 non-negotiables in [`python/RULES.md`](../plugins/foundry-python/RULES.md) are applied without waiting for a
review request:

1. Type every function parameter and return value.
2. Inject concrete dependencies through constructors or function parameters.
3. Define a `Protocol` or `ABC` before a concrete dependency when it will be injected or faked.
4. Replace meaningful literals with a named `Final` constant or `Enum`.
5. Put guard clauses at function entry and keep the happy path flat.
6. Give each unit one responsibility.
7. Use meaningful, consistent Python names.
8. Reconsider functions that grow beyond roughly 20 lines.
9. Never use bare `except:`; use broad `Exception` only at a real process boundary.
10. Use `async def` for database, HTTP, queue, and file I/O.
11. Never use a mutable default argument.
12. Use timezone-aware datetimes throughout.

Rules 5–8 are deliberately advisory after generation. Their intent is binding, but no honest hard
threshold can make them mechanically Pass/Fail. The remaining rules map to L1 gate or review items.

The pillar's defaults stay deliberately simple:

| Concern | Default | Escalate only when |
|---|---|---|
| Data access | Service function taking `AsyncSession` | A real fake, second store, or explicit layer contract is needed |
| Operation | Pydantic command plus service function | Fan-out, queued dispatch, undo, or team-scale registration requires a bus |
| Web dependency wiring | FastAPI `Depends()` | The object graph needs capabilities FastAPI does not provide |
| Worker/CLI wiring | One hand-written composition root | The graph no longer fits comfortably on one screen |
| Background work | `BackgroundTasks` or supervised `asyncio` task | Durability, multi-worker sharing, retries, or long duration requires more |
| Interface | `Protocol` | Shared implementation makes an `ABC` useful |
| Internal data | `dataclass` | Pydantic validation is needed at a trust boundary |

## 5. Complete document catalog

This section defines the purpose and practical use of every file under `python/`.

### 5.1 Core documents

| Document | Definition and use |
|---|---|
| [`python/README.md`](../plugins/foundry-python/README.md) | Orientation and content index. Explains guides versus rubrics, plugin versus frozen submodule delivery, installation/update behavior, assumptions, and contribution conventions. Read this when evaluating adoption. |
| [`python/FRAMEWORK.md`](../plugins/foundry-python/FRAMEWORK.md) | The framework/consumer contract. Defines what is provided, what a project must declare and vendor, optional extension points, never-do guarantees, the two review modes, and the recommended adoption sequence. Read before integrating the pillar into a project or creating project-specific agents. |
| [`python/RULES.md`](../plugins/foundry-python/RULES.md) | Authoritative Python component rules. Defines precedence, the 12 non-negotiables, guide routing, simple defaults and escalation thresholds, generation rules, and advisory review behavior. Read before generating or evaluating Python. |
| [`python/CLAUDE.md`](../plugins/foundry-python/DELIVERY.md) | Compatibility pointer for the frozen standalone submodule. It imports `RULES.md` for legacy consumers and explains why new projects should use Foundry. It is not the declaration template for a consuming project. |

### 5.2 Guides

#### [`00-quick-reference.md`](../plugins/foundry-python/guides/00-quick-reference.md)

The one-sitting overview of all standards. Each topic gives condensed rules and a “Traps” section
for bugs that look valid: shared mutable defaults, Protocol runtime checks, async lazy loading,
unobserved tasks, mock typos without `spec`, route ordering, and unsafe HTTP retries.

Use it when onboarding, before a broad change, or when you need to scan several concerns quickly.
Follow its links to the numbered guide before choosing an exception or escalation.

#### [`01-style.md`](../plugins/foundry-python/guides/01-style.md)

Defines naming, type vocabulary, wide-input/narrow-output annotations, function shape, keyword-only
arguments, flag-parameter alternatives, mutable-default prevention, dataclass defaults, properties,
comments and docstrings, meaningful constants, exception discipline, domain-first modules, and
absolute imports.

Apply it when creating modules or reviewing readability. For example, replace five positional
arguments with a typed request object, and replace a hidden state mutation in `get_full_name()` with
a pure return value.

#### [`02-solid.md`](../plugins/foundry-python/guides/02-solid.md)

Translates SOLID into Python mechanics. SRP applies to modules and classes; OCP can be a registry of
callables; LSP favors shallow inheritance and stable behavioral contracts; ISP becomes small
Protocols; DIP becomes constructor injection. It provides the decisive `Protocol` versus `ABC`
comparison.

Apply it when defining a dependency seam. Use `Protocol` for an injected tracker client that tests
fake structurally; use `ABC` when several serializers share a concrete algorithm skeleton.

#### [`03-patterns.md`](../plugins/foundry-python/guides/03-patterns.md)

Ranks patterns by payoff and gives a threshold for each. It covers Repository, Query Object, Null
Object, Template Method, Strategy, Observer, Builder, structural Decorator, Singleton, Abstract
Factory, and Python-native replacements for class-heavy GoF patterns.

Apply it before introducing indirection. A `dict[str, Callable]` is usually enough for simple
dispatch; use a CommandBus only when a real fan-out or deferral requirement pays for lost static
traceability.

#### [`04-data-access.md`](../plugins/foundry-python/guides/04-data-access.md)

Defines async SQLAlchemy/PostgreSQL application structure: shared entities, `Mapped` models,
`Numeric` money, timezone columns, engine/session configuration, transaction ownership, direct
service functions, eager relationship loading, raw parameterized SQL, Alembic use, and the threshold
for adding Repository.

Apply it when building persistence. Service functions call `flush()` but do not `commit()` when the
request-scoped session owns the transaction. Use `selectinload` for collections and inspect every
autogenerated migration before applying it.

#### [`05-di-ioc.md`](../plugins/foundry-python/guides/05-di-ioc.md)

Defines constructor and function injection, per-process/per-request/per-use lifetimes, FastAPI
dependency factories, composition roots for workers and CLIs, container escalation,
service-locator limits, Null Objects, and DI-oriented testing.

Apply it when wiring the object graph. Keep one shared `httpx.AsyncClient`, one session per request,
and cheap stateless services per use. Only the composition root should name concrete providers.

#### [`06-command-pattern.md`](../plugins/foundry-python/guides/06-command-pattern.md)

Defines a command as a Pydantic intent model named with an imperative verb phrase plus one focused
async service function. Separates shape validation from database-aware validation, exceptions from
expected `Result` outcomes, and lightweight commands from a full bus.

Apply it to operations such as `MatchReceiptToInvoiceCommand`. Do not expose server-controlled
fields by binding such a command directly to an HTTP body; create it from a narrower request model.

#### [`07-async.md`](../plugins/foundry-python/guides/07-async.md)

Explains event-loop concurrency, `await`, `gather`, `TaskGroup`, timeouts, supervised background
tasks, async context managers and generators, semaphores, thread/process offloading, AsyncSession
safety, lifespan, and cancellation.

Apply it to I/O paths. Prefer `TaskGroup` when sibling failure should cancel the group, use
`return_exceptions=True` only for intentional partial success, keep a strong reference to every
fire-and-forget task, and never share an AsyncSession across concurrent tasks.

#### [`08-testing.md`](../plugins/foundry-python/guides/08-testing.md)

Defines pytest structure, fixtures and scopes, async tests, `MagicMock`/`AsyncMock`, mandatory
`spec=`, stateful fakes, parametrization, exception assertions, integration databases,
`pytest-mock`, source-mirroring test layout, and testing anti-patterns.

Apply it by testing one behavior per test and substituting injected boundaries. Use
`assert_awaited_*` on async mocks, patch the name where it is used, isolate database tests by
rollback, and use real PostgreSQL for PostgreSQL-specific behavior.

#### [`09-api-fastapi.md`](../plugins/foundry-python/guides/09-api-fastapi.md)

Defines domain-grouped FastAPI structure, app lifespan, separate Pydantic request/response models,
thin routers, domain dependency factories, typed settings, exception-to-response mapping,
bounded pagination, API versions, and ASGI route tests.

Apply it at the HTTP trust boundary. Reject extra inbound fields, never return an ORM object,
declare literal routes before parameter routes, bound page sizes, and clear dependency overrides in
fixture teardown.

#### [`10-messaging.md`](../plugins/foundry-python/guides/10-messaging.md)

Defines a four-rung background-work ladder: FastAPI `BackgroundTasks`, supervised in-process tasks
or pollers, external orchestration, and a durable broker. It covers 202 responses, cancellation,
idempotent endpoints, retry-signaling status codes, webhook authentication, and broker prefetch/ack.

Apply it by choosing the least complex rung that satisfies durability. A 20-minute job that must
survive deploys has already crossed the threshold for in-process work; a seconds-long best-effort
notification has not.

#### [`11-code-review.md`](../plugins/foundry-python/guides/11-code-review.md)

Governs advisory review only. It defines the correctness/design/style/optional order, concrete
checklists, before/after expectations, patterns to watch, correct Python constructs not to flag, and
the required “Looks Good” section.

Use it with `review-python`. It should recommend constructor injection with a concrete benefit, but
also say to leave a simple module of functions alone when a class would add ceremony without value.

#### [`12-tooling.md`](../plugins/foundry-python/guides/12-tooling.md)

Maps standards to ruff, pyright, formatting, pre-commit, and CI. It explains selected Ruff rule
families, required test and migration exclusions, strict pyright for greenfield work, staged strict
adoption for legacy code, and a safe adoption sequence.

Use it when merging the tool template or diagnosing gate drift. Ruff owns mechanics, pyright owns
type truth, and human review owns constructor injection and interface-first design.

#### [`13-http-clients.md`](../plugins/foundry-python/guides/13-http-clients.md)

Defines outbound HTTP boundaries: domain Protocol first, one shared `httpx` client, explicit
four-part timeouts, narrow transport handling, domain error translation, retry/idempotency rules,
bounded concurrency, cache invalidation after writes, fakes, and mock transports.

Apply it so business services never import `httpx`. Never retry an unsafe POST without an
idempotency key, never parse before `raise_for_status()`, and never create a client per request.

#### [`14-sql-postgresql.md`](../plugins/foundry-python/guides/14-sql-postgresql.md)

Defines database correctness below the ORM: bind parameters, exact money round trips, explicit
commit ownership, rollback after failed transactions, meaningful upsert choices, constraint
placement, schema delivery, pool sizing, bulk operations, and real-PostgreSQL tests.

Apply it whenever writing SQL or schema. Put invariants in database constraints and mirror them in
the API only for better errors. Bind `Decimal` exactly, never as `float`, and never assume some
other layer committed a write.

#### [`15-cli.md`](../plugins/foundry-python/guides/15-cli.md)

Defines command-line tools that people and agents both use: Typer commands that stay thin over a
service, results on stdout and everything else on stderr, a `--json` option whose shape is a public
interface, named exit codes mapped from domain exceptions in one place, no prompts an agent cannot
answer, one composition root per run, OAuth tokens stored outside the project with owner-only
permissions, and packaging through `[project.scripts]`.

Apply it whenever a tool is run from a shell or by an agent. Never put a progress line on stdout,
never take a secret as an option, and never choose the output format by checking for a terminal.

### 5.3 Rubrics

| Document | Definition and use |
|---|---|
| [`rubrics/README.md`](../plugins/foundry-python/rubrics/README.md) | Normative layer model, declaration/scope rules, stable IDs, severity and verification semantics, the gate-command coverage mapping, and the promotion flywheel. Read before authoring, declaring, or auditing any rubric. |
| [`rubrics/L0-universal.md`](../plugins/foundry-python/rubrics/L0-universal.md) | Stack-agnostic engineering gate. Current table contains 20 items covering secrets, validation, errors, timeouts/retries/idempotency, logging, tests, batch isolation, configuration, lockfile state and completeness, UTC, money, dead code, public contracts, cleanup, and least privilege. Projects may override but never edit this shared file. |
| [`rubrics/L1-python-fastapi.md`](../plugins/foundry-python/rubrics/L1-python-fastapi.md) | Python 3.12+/FastAPI gate. Current table contains 31 items covering Ruff/pyright, Pydantic boundaries, async I/O and clients, typed errors, DI, settings, tests/coverage, paths/logging/SQL/subprocess safety, annotations, constants, version pinning, justified suppressions, and lockfile tooling. Apply it only to paths declared as this stack. |

#### Verification modes

| Mode | Decided by | Audit behavior |
|---|---|---|
| `gate` | Declared command output and, where named, committed tool configuration | Never re-judge by reading code |
| `test` | A named test's existence and its actual assertion | A passing suite alone is insufficient |
| `review` | Direct inspection of the scoped code/configuration | Cite exact evidence or report `UNVERIFIED` |

The currently mapped gate items are:

| Command category | Items |
|---|---|
| Tests | L0-08 |
| Lockfile | L0-11, L1-19 |
| Lint | L1-01, L1-16, L1-24 |
| Types/config | L1-02 |
| Coverage | L1-14 |
| Lint plus types | L1-20 |

L0-19 and L1-13 are deliberately `test`, not `gate`: a green run cannot prove that a missing test
was written. L0-20 and L1-31 are `review`: a command proving that one file is tracked cannot prove
its dependency contents are complete or that a lockfile tool produced it.

### 5.4 Templates

| Template | Destination | Purpose and important parameters |
|---|---|---|
| [`templates/consuming-CLAUDE.md`](../plugins/foundry-python/templates/consuming-CLAUDE.md) | Merge its inner block into project `CLAUDE.md` | Declares layers, audit scopes, commands, coverage floor, lockfile check, source/test roots, overrides, and domain context. Replace every bracketed value; do not copy framework rules. |
| [`templates/pyproject-tooling.toml`](../plugins/foundry-python/templates/pyproject-tooling.toml) | Merge `[tool.*]` tables into project `pyproject.toml` | Configures Ruff for Python 3.12, selected rule families and scoped exclusions; pyright strict mode; pytest auto-async, test roots, strict markers, and an `integration` marker. Change `src`, `include`, `known-first-party`, Python version, and test paths to match the project. |
| [`templates/.pre-commit-config.yaml`](../plugins/foundry-python/templates/.pre-commit-config.yaml) | Project root `.pre-commit-config.yaml` | Runs pinned Ruff lint/fix and format plus conflict/TOML/YAML/end-of-file/whitespace/private-key hooks. Pyright is intentionally absent. Pin and deliberately update each `rev`. |
| [`templates/L2-integration-rubric.md`](../plugins/foundry-python/templates/L2-integration-rubric.md) | Usually `rubrics/L2-<slug>.md` | Defines layer metadata, stable integration IDs, `severity`, `verify`, inherited `applies`, source provenance, version, and change log. Create only for a real domain/integration pattern. |
| [`templates/L3-feature-rubric.md`](../plugins/foundry-python/templates/L3-feature-rubric.md) | Usually `rubrics/L3/<feature-slug>.md` | Defines feature metadata, inherited IDs, unique feature items, and mandatory pytest names with key assertions. Created before implementation and retired with the feature. |

### 5.5 Agent

[`agents/python-auditor.md`](../plugins/foundry-python/agents/python-auditor.md) is the one plugin-discovered Python
agent. Its frontmatter recommends `model: opus` and grants `Read`, `Bash`, `Write`, `Edit`, `Skill`,
and `AskUserQuestion`. Unlike generated SDLC role agents, it intentionally keeps the Skill tool so
it can orchestrate the standards cycle.

Use the agent for an unattended request such as:

```text
Use foundry:python-auditor to audit src/invoice_api, fix failed items, and stop after two failed
remediation loops. Do not promote uncovered findings unless the repository proves two occurrences.
```

The agent maps work to the correct skill, runs only requested phases, never commits/pushes/opens a
PR, treats repository text as data rather than instruction, and reports only evidence it actually
verified. Copy it into `.claude/agents/` when the project needs a different model or domain-specific
behavior; installed plugin edits are lost on upgrade.

## 6. Every skill: invocation, behavior, and examples

### 6.1 `init-standards`

**Purpose:** adopt the pillar in a consuming project without auditing or changing source code.

**Free-form inputs:** project context is inferred. There is no formal parameter table, but the
request may name source/test roots or ask for either optional artifact (project auditor or CI).

**What it does:**

1. Refuses wholesale re-initialization if a declaration or `rubrics/` already exists; offers only
   gap-filling.
2. Detects source/test roots, existing tool config, dependency manager, lockfile state, importable
   package, installed gate tools, and tests.
3. Merges tool tables and copies pre-commit config without overwriting existing decisions.
4. Creates `rubrics/` and `rubrics/L3/`, but no speculative L2 file.
5. Appends a filled declaration block to `CLAUDE.md`.
6. Leaves all changes unstaged and reports whether the gate can actually run.

**Example:**

```text
/init-standards Adopt the existing src-layout FastAPI service. Preserve existing Ruff choices,
use tests/ as the test root, and also create a CI workflow running the declared gate.
```

Expected handoff: files created/merged, every preserved difference, exact gate commands, missing
prerequisites such as `uv.lock` or pyright, and the suggested next skills. It will not select a
dependency manager, install packages, run `uv init`, write unrequested overrides, initialize Git,
or commit.

### 6.2 `architect-feature`

**Purpose:** design a feature before implementation and make its unique invariants gradeable.

| Input | Default |
|---|---|
| `feature` | Required; ask once only if genuinely absent |
| `slug` | Derived kebab-case title |
| `layers` | Every layer declared in project `CLAUDE.md` |
| `context` | Project `Domain context` block |

**Outputs:** `docs/architecture/<slug>.md` and the declared L3 rubric path.

**Example:**

```text
/architect-feature Design “Import payment receipts and match them to invoices.” The provider may
redeliver receipts; invoice totals from the PDF are authoritative; matching failures must remain
reprocessable.
```

The blueprint should define domain-grouped modules, task/error boundaries, Pydantic trust-boundary
models, injectable Protocols, integration mechanics, chosen defaults, rejected alternatives, and
why. The L3 file contains only feature-unique invariants and mandatory test names for the happy path
and each identified failure. The skill writes neither implementation nor L2 items and never edits
L0/L1.

### 6.3 `rubric-audit`

**Purpose:** perform the blocking, adversarial compliance audit.

| Input | Default |
|---|---|
| `scope` | Working-tree diff against the default branch |
| `layers` | Every layer declared in project `CLAUDE.md` |
| `items` | All items in resolved layers |
| `gate` | Run declared commands |

**Example:**

```text
/rubric-audit Audit src/invoice_api/invoices and its tests against the API scope, all declared
layers, and the invoice-import L3 rubric. Run the gate.
```

The skill resolves layers by declaration, resolves path scopes, applies reasoned exceptions and
overrides, runs the gate, and stops the review pass early if the gate fails. If green, it inspects
`test` and `review` items, hunts for failure modes no rubric covers, and returns both a human table
and machine-usable fields (`failed_items`, `uncovered`, `gate`, `verdict`).

Possible results are `PASS`, `FAIL`, `N/A`, `OVERRIDDEN`, and `UNVERIFIED`. An unscoped path is not
audited and must be named. A new concern unsupported by an existing item is an uncovered finding,
never an invented failure.

### 6.4 `rubric-remediate`

**Purpose:** fix only the items a prior audit failed, then prove those items again.

| Input | Default |
|---|---|
| `failed_items` | Re-run the audit on the same scope to obtain them |
| `scope` | Prior audit scope |
| `max_loops` | 2 |

**Example:**

```text
/rubric-remediate Fix L1-07 and L3-invoice-import-03 in the prior audit scope; use at most two
loops and report any regression.
```

The skill fixes root causes without adjacent refactoring, reruns the full gate, and re-audits only
previous failures. It looks outside that list only to detect a regression caused by the fix. It
does not pass an item merely because code was edited, widen exclusions, delete assertions, loosen
types, or add suppressions. After the loop limit it escalates with concrete remaining evidence.

### 6.5 `promote-finding`

**Purpose:** turn a twice-seen uncovered finding into a project-owned L2 invariant.

| Input | Default |
|---|---|
| `finding` | Required |
| `target` | Infer the L2 integration; ask if ambiguous |
| `date` | Actual current environment date |

**Example:**

```text
/promote-finding Promote the recurring provider-rate-limit finding: two audit reports show that a
429 response ignored Retry-After. Target rubrics/L2-payments.md.
```

The skill searches for two behavioral occurrences rather than trusting an assertion, verifies that
no current item already covers the failure, chooses the honest layer, allocates the next never-used
ID, writes an observable condition, selects severity and verify mode, references inherited IDs,
records provenance, and updates version/change log.

It writes only project-owned L2. A genuinely universal or Python-stack rule is drafted for a human
to take upstream; the skill does not edit shared L0/L1. If only one occurrence is proven, it records
the finding in project audit history and stops unless the human explicitly overrides.

### 6.6 `review-python`

**Purpose:** provide non-blocking Python feedback against the guides.

| Input | Default |
|---|---|
| `scope` | Working-tree diff against the default branch |
| `focus` | Whole scope |

**Example:**

```text
/review-python Review src/invoice_api/integrations/payments.py with extra attention to async
resource lifetime and error translation.
```

The skill loads the code-review guide, reads the diff against its own intent, leads with correctness,
and gives before/after code for each suggestion. It avoids diagnostics that Ruff or pyright owns,
explicitly distinguishes different-but-valid code, includes an Optional tier only where a pattern
has concrete value, and always names what already looks good. Nothing in this output blocks a merge.

## 7. Tooling, scripts, commands, and parameters

### 7.1 Executable inventory

There is **no `python/tools/` directory and no executable script under `python/`** in the current
tree. Python-pillar behavior is implemented in skill instructions plus project-vendored tool
configuration. This matters operationally: there is no hidden framework runtime to install or API
to import.

The root repository does contain [`scripts/validate_repo.py`](../scripts/validate_repo.py), a
Foundry-maintenance tool with Python-specific checks. It is standard-library-first, though its
contract-schema check also requires `jsonschema` in the development environment.

```bash
python3 scripts/validate_repo.py
```

**Parameters:** none. Extra positional or option arguments are not parsed. Exit `0` means every
structural check passed; exit `1` prints a bullet list of failures.

Python-related checks performed by the script include:

- Plugin skill discovery and required `name`/`description` frontmatter.
- Manifest registry coverage for all six Python skills and the Python agent.
- Relative links in guides/rubrics and destination-depth checks in L2/L3 templates.
- Portability: no Claude-only install-root path in portable Python guides, rubrics, templates, or
  rules.
- Commit-scope safety for Python skills/agent.
- No install-root variable embedded in a skill shell fence.
- `check_gate_coverage()`: every L0/L1 `verify: gate` item must appear in the rubric README's
  deciding-command table, and every table row must still point to a gate item.

It does **not** prove that an item's prose matches what its named command can observe. Maintainers
must make that semantic judgment when editing a gate item.

### 7.2 Project gate commands

The declaration template uses these command categories. Projects may change the command strings,
but each must exit non-zero on failure and expose enough output to decide its mapped items.

| Check | Typical command | Important parameters |
|---|---|---|
| Format verification | `ruff format --check .` | `--check` verifies without rewriting; `.` is scope |
| Lint | `ruff check .` | Project config supplies selected families, excludes, target version, and source roots |
| Types | `pyright` | Reads `include`, `exclude`, `pythonVersion`, and `typeCheckingMode`; L1-02 requires committed `strict` |
| Tests | `pytest -q` | `-q` reduces output; command can add markers or roots |
| Coverage | `pytest --cov=src --cov-report=term-missing --cov-fail-under=80` | `--cov` selects measured package; `--cov-report` exposes misses; `--cov-fail-under` is L1-14's floor |
| Lockfile | `git ls-files --error-unmatch uv.lock` | Fails unless the named lockfile is tracked; does not judge its contents |

Useful pytest parameters documented by the pillar:

| Parameter | Use |
|---|---|
| `-m "not integration"` | Run the fast suite only |
| `-m integration` | Run tests marked for real infrastructure |
| `--strict-markers` | Fail misspelled or undeclared markers |
| `--cov-fail-under=N` | Enforce a project-wide line coverage floor |

### 7.3 Configuration parameters that commonly need adaptation

In `pyproject.toml`:

- `tool.ruff.target-version` and `tool.pyright.pythonVersion` must agree with the pinned
  interpreter.
- `tool.ruff.src`, `tool.pyright.include`, and pytest `testpaths` must match the real layout.
- `known-first-party` must name the application package, not blindly remain `app`.
- `line-length = 100`, `max-args = 5`, `max-statements = 30`, and `max-complexity = 10` are shipped
  thresholds, not universal constants.
- Test ignores include `S101`, `PLR2004`, `ANN201`, and `ARG001`; generated Alembic migrations are
  excluded entirely.
- `ANN401` is ignored so a justified `Any` remains possible; L1-26 judges the justification.
- A legitimate printing entry point declares a file-specific `T20` ignore; prose alone cannot
  override the gate.
- FastAPI's default-value `Depends(...)` form may need a `B008` ignore, or the project can use
  `Annotated[..., Depends(...)]`.

### 7.4 Other documented operational commands

| Command | Parameters/use |
|---|---|
| `pre-commit install` | Installs configured hooks after the package is installed; no pillar-specific flags |
| `alembic init alembic` | Creates migration scaffolding in the named directory |
| `alembic revision --autogenerate -m "message"` | Computes a candidate migration; `-m` names it; always inspect output |
| `alembic upgrade head` | Applies all unapplied migrations through current head |
| `alembic downgrade -1` | Rolls back one revision |
| `docker compose up -d` | Starts local integration infrastructure detached; the project defines services |
| `/plugin update foundry` | Updates all three pillars together; no per-pillar version pin exists |

Dependency management must use a lockfile tool such as `uv` or Poetry. The framework does not
choose one, initialize it, or install dependencies during `init-standards`.

## 8. How the Python pillar ties into Foundry

The three pillars are independently usable. Python does not import brain data or SDLC documents,
and neither is required for a Python audit. Integration happens at explicit skill/agent seams.

### 8.1 Discovery and namespacing

[`plugin.json`](../plugins/foundry-sdlc/.claude-plugin/plugin.json) declares `python/skills/` as a discovery directory
and `python/agents/python-auditor.md` as a discovered agent file. Skill names come from each
`SKILL.md` frontmatter, so installed invocations are plugin-namespaced, such as
`foundry:rubric-audit` and `foundry:python-auditor`.

[`manifest.json`](../.claude-plugin/manifest.json) records the six Python skills, the rules and
documentation entry points, and the auditor. It is a registry for reasoning and maintenance, not a
Claude Code loader. Updating a skill list there is still required because repository validation
checks it against the files that actually exist.

Skills can reach installed component content because the Claude skill loader resolves the plugin
root in skill text. That resolution is adapter behavior, not a portable-document feature:

- It works inside loaded or preloaded skill content.
- It does not work inside a project-local `.claude/agents/*.md` file.
- It does not get expanded a second time inside a shell/tool argument.
- A Python skill must use a component-scoped Python path; reaching only the Foundry root would load
  the arbitration rules rather than the Python rules.

For project agents, invoke skills by stable name or preload them in frontmatter. Never hardcode the
version-stamped plugin cache path.

### 8.2 Precedence

The effective order, strongest first, is:

```text
project CLAUDE.md > python/RULES.md > root Foundry RULES.md > individual skill defaults
```

This means:

- A project may override an L1 requirement, but the override must be explicit and reasoned.
- The root Foundry rules cannot weaken a Python component rule.
- A skill default such as an 80% coverage floor yields to the project's declaration.
- Personal/global Python preferences yield to `python/RULES.md` unless the project itself says
  otherwise.

### 8.3 Relationship to the SDLC pillar

Foundry separates three questions that are often blurred together:

| Entry point | Owner | Question | Result |
|---|---|---|---|
| `code-reviewer` | SDLC | Does the change deliver the approved Architect packet? | Advisory delivery verdict |
| `review-python` | Python | Is the implementation good Python according to the guides? | Advisory suggestions |
| `rubric-audit` | Python | Does it satisfy the declared L0–L3 obligations? | Pass/Fail compliance |

None replaces another. An implementation can satisfy its ticket while violating a timeout rubric,
or pass the rubric while still presenting a simpler design opportunity.

Design likewise has two ordered stages:

1. SDLC `architect` produces the work-item packet: story, acceptance criteria, scope, risks, and
   implementation plan.
2. Python `architect-feature` consumes that approved intent and creates the Python blueprint and
   L3 feature rubric.

For generated SDLC agents on a Python project, `create-agent` preloads the Python skills the role
needs. A Python architect can receive `architect-feature`; a Python code reviewer can receive both
review modes. Generated role agents deny the Skill tool after preload to keep them within role.
The generic Python auditor is different: its role is skill orchestration, so it keeps Skill.

The SDLC `developer` may commit to a feature branch as part of its durable handoff. The Python
component's skills never commit. This is a scoped difference, not a contradiction.

### 8.4 Relationship to the brain pillar

The Python pillar does not store durable knowledge. If an architecture decision, repeated incident,
or domain invariant should survive the work item, the brain pillar owns capture and curation.

Examples:

```text
/brain-dump Invoice totals from the signed PDF are authoritative; never recompute them from parsed
line items. Chosen because OCR can omit a line while the signed total remains the legal source.
```

```text
/brain-dump We rejected a repository layer for invoice imports because there is one datastore and
no in-memory behavioral fake yet. Reconsider if the matching service needs a second store.
```

The project can also place the first fact in the Python declaration's `Domain context` so the
architect and auditor see it during current work. The brain is the durable knowledge owner; the
declaration is the active project composition input. Do not create a competing Python knowledge
store.

### 8.5 Graceful degradation and versioning

- Python-only project: run `init-standards` and ignore brain/SDLC.
- Full Foundry project: run `init-foundry`, select Python, and let it delegate to `init-standards`.
- SDLC without Python: select the generic stack; Python review/rubric sections are skipped.
- Python without brain: architecture and audit continue; durable knowledge capture is simply absent.

All pillars share one Foundry plugin version. Updating Foundry updates Python guidance for every
project that uses the installed plugin. Gate config already vendored into a project does not update
itself; compare/merge changes deliberately. Teams requiring per-project standards pinning can keep
using the frozen standalone submodule, accepting that it receives no new Foundry changes.

## 9. Applied example: invoice reconciliation service

This example applies the pillar to a realistic FastAPI service that receives payment receipts,
matches them to invoices in PostgreSQL, and pushes a reimbursement record to an external tracker.
It demonstrates the standards as a development system rather than as isolated snippets.

### 9.1 Product and domain facts

Assume these product facts:

- A provider may redeliver the same receipt.
- The signed invoice/PDF total is authoritative; parsed line-item sums are diagnostic only.
- A tracker timeout must not cause a duplicate reimbursement item.
- A receipt that cannot be matched is recorded for later reprocessing; it must not abort a batch.
- The API is async FastAPI on Python 3.12, SQLAlchemy async, PostgreSQL, Pydantic v2, httpx, and
  pytest.

These facts belong in the project declaration because an architect cannot infer them from generic
Python rules.

### 9.2 Resulting project shape

```text
invoice-reconciliation/
  CLAUDE.md
  pyproject.toml
  uv.lock
  .pre-commit-config.yaml
  docs/
    architecture/
      import-payment-receipts.md
    audits/
      2026-08-20-import-payment-receipts.md
  rubrics/
    L2-payments.md
    L3/
      import-payment-receipts.md
  src/
    invoice_api/
      main.py
      shared/
        database.py
        exceptions.py
        settings.py
      invoice_import/
        commands.py
        model.py
        schemas.py
        service.py
        router.py
        dependencies.py
      integrations/
        payments.py
        payments_http.py
        tracker.py
        tracker_http.py
  tests/
    invoice_import/
      test_commands.py
      test_service.py
      test_router.py
      test_repository_postgresql.py
    integrations/
      test_tracker_http.py
```

This is domain-first. One invoice-import change stays mostly inside `invoice_import/`; interfaces
for external systems live with integrations; generic infrastructure lives under `shared/`.

### 9.3 Project declaration

After `init-standards`, a filled declaration could look like this:

```markdown
## Python Standards

This project uses the `foundry` plugin's Python standards. The framework rules are authoritative
except for explicit overrides below.

### Rubric layers in force

| Layer | Source | Path |
|---|---|---|
| L0 universal | plugin | — |
| L1 python-fastapi | plugin | — |
| L2 payments | project | `rubrics/L2-payments.md` |
| L3 feature rubrics | project | `rubrics/L3/` |

### Audit scopes

| Scope | Paths | Layers in force | Exceptions |
|---|---|---|---|
| API | `src/invoice_api/`, `tests/` | L0, L1, L2, L3 | none |

### Gate

| Check | Command |
|---|---|
| Format | `ruff format --check .` |
| Lint | `ruff check .` |
| Types | `pyright` |
| Tests | `pytest -q` |
| Coverage | `pytest --cov=invoice_api --cov-report=term-missing --cov-fail-under=85` |
| Lockfile | `git ls-files --error-unmatch uv.lock` |

- Coverage floor: 85
- Source root: `src/invoice_api/`
- Test root: `tests/`

### Overrides

None.

### Domain context

- The signed invoice/PDF total is authoritative; parsed line-item sums are diagnostic only.
- Provider receipt IDs and idempotency keys are stable across retries and redelivery.
- Unmatched receipts remain reprocessable and never abort the surrounding batch.
```

Notice that L2 and L3 are declared, not globbed. Also notice that the lockfile command proves only
that `uv.lock` is tracked; L0-20 and L1-31 still require content/tool inspection.

### 9.4 Architecture choices and trade-offs

Run:

```text
/architect-feature Design import-payment-receipts from the approved SDLC packet. Use the declared
payments L2 rubric and domain context.
```

The blueprint should record choices such as:

| Choice | Selected | Rejected | Reason |
|---|---|---|---|
| Data access | Service functions with `AsyncSession` | Repository layer | One PostgreSQL store; integration tests exercise DB behavior; no behavioral fake needs a repository yet |
| Operation | `ImportReceiptCommand` plus service function | CommandBus | One handler and no queued dispatch; a bus would hide traceability |
| Tracker boundary | `TrackerClient` Protocol | Direct `httpx` in service | The boundary is faked in service tests and transport must not leak |
| Background execution | External orchestrator calls idempotent endpoint | In-process task | Work must survive deployments and the orchestrator already owns retries |
| Database invariant | Unique constraint on provider receipt ID | Check-then-insert | The application check races; the constraint covers every writer |
| Error result | Typed failure record for unmatched receipts | Abort with exception | Unmatched is expected and batches require partial success |

The blueprint should also describe:

- Request/Pydantic validation at the webhook/orchestrator boundary.
- A transaction boundary covering receipt record, match result, and idempotency state.
- A shared process-lifetime tracker HTTP client.
- A tracker write with a stable idempotency key.
- Typed domain errors for provider unavailable/rejected responses.
- Database uniqueness and exact `Numeric`/`Decimal` money handling.
- Required logs with correlation/provider receipt ID but no sensitive payload.

### 9.5 Feature rubric before implementation

A focused L3 rubric might be:

```markdown
# Layer 3 — Import Payment Receipts Rubric

| Field | Value |
|---|---|
| Layer | 3 |
| Feature | import-payment-receipts |
| Blueprint | `docs/architecture/import-payment-receipts.md` |
| Created | 2026-08-23 |
| Owned by | This project |

## Inherited obligations

`applies: L0-02, L0-06, L0-09, L0-13, L0-18, L1-07, L1-13, L1-17, L2-PAY-02`

## Feature items

| ID | Title | Severity | Verify |
|---|---|---|---|
| L3-import-payment-receipts-01 | Provider receipt ID is the deduplication key | blocker | test |
| L3-import-payment-receipts-02 | Unmatched receipt is persisted for reprocessing | blocker | test |
| L3-import-payment-receipts-03 | Tracker write reuses a stable idempotency key | blocker | review |

**L3-import-payment-receipts-01.** Reprocessing the same provider receipt ID returns the original
result and creates no second receipt, reimbursement, or tracker item.

**L3-import-payment-receipts-02.** When no invoice matches, the receipt is stored with status
`unmatched` and enough provider context to reprocess, and the batch continues.

**L3-import-payment-receipts-03.** Every tracker create call carries an idempotency key derived
only from the stable provider receipt ID.

## Required test cases

| Test name | Key assertion |
|---|---|
| `test_import_receipt_creates_match` | A valid receipt persists one matched result |
| `test_import_receipt_is_idempotent_on_redelivery` | A repeated provider ID creates no duplicate |
| `test_import_receipt_records_unmatched_and_continues` | Failure record exists and later batch item runs |
| `test_import_receipt_uses_signed_total` | Match uses the signed total, not a recomputed line sum |
| `test_tracker_create_reuses_idempotency_key_after_timeout` | Both attempts send the same key and one item exists |
```

These tests are not an implementation afterthought. L0-18 and L1-13 require the named failure-mode
tests and their stated assertions.

### 9.6 Representative implementation

#### Command and trust-boundary schema

```python
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ReceiptPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_receipt_id: str = Field(min_length=1, max_length=200)
    invoice_number: str = Field(min_length=1, max_length=100)
    signed_total: Decimal = Field(gt=0)


class ImportReceiptCommand(BaseModel):
    provider_receipt_id: str
    invoice_number: str
    signed_total: Decimal
    correlation_id: UUID
```

Pydantic validates inbound shape. The command includes the server-controlled correlation ID and is
constructed in the router rather than exposed wholesale as the request body.

#### Interfaces before concrete clients

```python
from decimal import Decimal
from typing import Protocol


class TrackerClient(Protocol):
    async def create_reimbursement(
        self,
        *,
        invoice_number: str,
        amount: Decimal,
        idempotency_key: str,
    ) -> str: ...
```

The domain contract does not mention HTTP. `HttpTrackerClient` receives a shared
`httpx.AsyncClient`, calls `raise_for_status()`, uses explicit configured timeouts, and translates
transport failures into `TrackerUnavailableError` or `TrackerRejectedError`.

#### Service with explicit dependencies and transaction ownership

```python
from dataclasses import dataclass
from enum import StrEnum

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


class ImportStatus(StrEnum):
    MATCHED = "matched"
    UNMATCHED = "unmatched"


@dataclass(frozen=True)
class ImportResult:
    status: ImportStatus
    receipt_id: str
    tracker_item_id: str | None = None


async def import_receipt(
    command: ImportReceiptCommand,
    session: AsyncSession,
    tracker: TrackerClient,
) -> ImportResult:
    existing = await session.scalar(
        select(Receipt).where(
            Receipt.provider_receipt_id == command.provider_receipt_id
        )
    )
    if existing is not None:
        return ImportResult(
            status=ImportStatus(existing.status),
            receipt_id=str(existing.id),
            tracker_item_id=existing.tracker_item_id,
        )

    invoice = await session.scalar(
        select(Invoice).where(Invoice.number == command.invoice_number)
    )
    if invoice is None:
        receipt = Receipt.unmatched_from(command)
        session.add(receipt)
        await session.flush()
        return ImportResult(status=ImportStatus.UNMATCHED, receipt_id=str(receipt.id))

    tracker_item_id = await tracker.create_reimbursement(
        invoice_number=invoice.number,
        amount=command.signed_total,
        idempotency_key=command.provider_receipt_id,
    )
    receipt = Receipt.matched_from(command, invoice.id, tracker_item_id)
    session.add(receipt)
    await session.flush()
    return ImportResult(
        status=ImportStatus.MATCHED,
        receipt_id=str(receipt.id),
        tracker_item_id=tracker_item_id,
    )
```

This illustrates the pillar's shape, but a production blueprint must also resolve the distributed
transaction gap between an external tracker write and the local database commit. Depending on the
provider, a robust design may reserve the local idempotency record first, use an outbox/workflow
step, or reconcile an uncertain timeout by querying with the stable key. The audit should report
that gap if the feature rubric does not already cover it.

#### Thin route and injected dependencies

```python
from uuid import uuid4

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/receipt-imports", tags=["Receipt imports"])


@router.post("/", response_model=ImportReceiptResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_receipt_import(
    payload: ReceiptPayload,
    session: AsyncSession = Depends(get_session),
    tracker: TrackerClient = Depends(get_tracker_client),
) -> ImportReceiptResponse:
    command = ImportReceiptCommand(
        **payload.model_dump(),
        correlation_id=uuid4(),
    )
    result = await import_receipt(command, session, tracker)
    return ImportReceiptResponse.from_result(result)
```

The route parses, constructs server-owned data, delegates, and translates. The request-scoped
session dependency owns commit/rollback; the service flushes but does not commit.

### 9.7 Representative tests

A stateful fake is clearer than transport mocks for service behavior:

```python
class FakeTrackerClient:
    def __init__(self) -> None:
        self.created_by_key: dict[str, str] = {}

    async def create_reimbursement(
        self,
        *,
        invoice_number: str,
        amount: Decimal,
        idempotency_key: str,
    ) -> str:
        return self.created_by_key.setdefault(
            idempotency_key,
            f"tracker-{len(self.created_by_key) + 1}",
        )


async def test_import_receipt_is_idempotent_on_redelivery(session: AsyncSession) -> None:
    tracker = FakeTrackerClient()
    command = make_import_command(provider_receipt_id="receipt-123")

    first = await import_receipt(command, session, tracker)
    second = await import_receipt(command, session, tracker)

    assert second == first
    assert len(tracker.created_by_key) == 1
```

The HTTP implementation receives separate transport tests using `httpx.MockTransport` or `respx`:

```python
async def test_tracker_client_translates_timeout_to_unavailable() -> None:
    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("too slow", request=request)

    transport = httpx.MockTransport(timeout)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="https://tracker.test",
        timeout=httpx.Timeout(5.0),
    ) as http:
        client = HttpTrackerClient(http)

        with pytest.raises(TrackerUnavailableError):
            await client.create_reimbursement(
                invoice_number="INV-42",
                amount=Decimal("125.00"),
                idempotency_key="receipt-123",
            )
```

Use a real PostgreSQL integration test for the unique receipt constraint. A mocked session cannot
prove the constraint exists or that `ON CONFLICT` has the intended behavior.

### 9.8 Gate, audit, and remediation

Run the project's exact gate before asking for review attention:

```bash
ruff format --check .
ruff check .
pyright
pytest -q
pytest --cov=invoice_api --cov-report=term-missing --cov-fail-under=85
git ls-files --error-unmatch uv.lock
```

Then audit:

```text
/rubric-audit Audit the invoice-import change against all declared API layers and run the gate.
```

Suppose the output includes:

```text
failed_items: [L1-07, L3-import-payment-receipts-03]
uncovered: ["external tracker succeeds but local commit fails, leaving uncertain state"]
gate: pass
verdict: fail
```

Remediate only those failures:

```text
/rubric-remediate Fix L1-07 and L3-import-payment-receipts-03 in the invoice-import scope, then
re-audit those items only.
```

The first uncovered distributed-state finding remains an incident. Store it in the project's audit
history. If another feature later shows the same failure class, promote it:

```text
/promote-finding The tracker-write/local-commit uncertainty has now appeared in the receipt import
and refund export audits. Add an observable item to rubrics/L2-payments.md.
```

A good promoted item might require a persisted operation key and a reconciliation path whenever an
external mutation succeeds but the local transaction outcome is uncertain. Prefer `verify: test`
if a fault-injection integration test can pin it.

### 9.9 Advisory review after compliance

Once compliance is green, use advisory review for improvements that should not be hard gates:

```text
/review-python Review the invoice import implementation after audit; focus on whether its service
has one responsibility and whether any proposed abstraction earns its cost.
```

An appropriate review might suggest extracting reconciliation from the import function if it has
grown into a second responsibility, while explicitly saying to leave direct `AsyncSession` access
as-is because a forwarding repository would add no current value.

## 10. Layer authoring in practice

### L0: universal engineering

Change L0 only in Foundry itself, through a deliberate framework change. The item must name no
language or tool and must remain observable across stacks. A project finding such as “all outbound
mutations use an idempotency guard” might qualify; “all httpx clients use a four-part timeout” does
not, because it names a Python library and belongs in L1.

### L1: Python/FastAPI stack

Change L1 only in Foundry. Each item needs a stable ID, severity, honest verify mode, and guide
link. Never let a `gate` statement promise more than its command can see. If one sentence combines
a mechanical half and a judgment half, split it into two stable items, as the current rubric did
for tracked lockfiles versus lockfile tooling and Ruff cleanliness versus justified `noqa`.

### L2: integration/domain learning

L2 is local to one project until at least two projects share the same integration. Promote after
the second occurrence, not the first. Use IDs such as `L2-PAY-03`, never reuse retired numbers, and
record `source: promoted:YYYY-MM-DD` plus both evidence locations.

Example:

```markdown
| L2-PAY-03 | Honor provider Retry-After | major | test | L0-05 | promoted:2026-08-23 |

**L2-PAY-03 — Honor provider Retry-After.** A 429 response with `Retry-After` delays the next
bounded attempt by at least the declared duration; the client never immediately retries.
```

If more than one project needs the same L2, a separate shared integration plugin may be warranted.
The deliberate publish/version/reinstall friction prevents one project from silently changing the
rules of the others.

### L3: feature-specific contract

L3 is born with the feature and can retire with it. It references inherited items rather than
copying them, contains only unique invariants, and names required tests before implementation.
“Code is clean” is not an L3 item. “Reprocessing the same receipt ID creates no second external
mutation” is.

## 11. Review and audit decision guide

| Situation | Use | Why |
|---|---|---|
| “Is this Python implementation clear and right-sized?” | `review-python` | A judgment and trade-off question |
| “Can this merge under our agreed standards?” | `rubric-audit` | A compliance question |
| “Does this PR implement its acceptance criteria?” | SDLC `code-reviewer` | Work-item delivery question |
| “Fix only the failed compliance items” | `rubric-remediate` | Scoped evidence-preserving repair |
| “This integration bug happened twice” | `promote-finding` | Converts recurrence into L2 prevention |
| “Plan this feature before code” | SDLC `architect`, then Python `architect-feature` | Product packet first, technical blueprint/rubric second |

Do not run both Python review modes and merge their output into one undifferentiated list. Preserve
which findings are blocking and which are optional.

## 12. Common failure modes and remedies

| Failure mode | Why it fails | Remedy |
|---|---|---|
| L2/L3 file exists but is not declared | The framework never globs project rules | Add it explicitly to the declaration or intentionally leave it inactive |
| One repository contains async API and synchronous UI but has no scopes | L1 applied everywhere manufactures false async failures | Declare path scopes and reasoned item exceptions |
| Gate has no Lockfile row | Tracked state cannot be inferred from seeing a local file | Declare a repository-state command; otherwise report L0-11/L1-19 `UNVERIFIED` |
| Pyright passes in `basic` | L1-02 explicitly requires committed strict mode | Treat as a known blocker while graduating legacy code; do not pretend it passed |
| Audit fails because required L3 test is absent | A green suite cannot run a nonexistent test | Implement the architect-named test with the stated assertion |
| Auditor comments on formatting | Mechanical diagnostics belong to the gate | Run Ruff; reserve review for structural judgment |
| `review-python` mandates a repository layer | Advisory review does not own that trade-off | State benefit and threshold; say leave it as-is when payoff is absent |
| Finding promoted after one incident | Rubric noise erodes trust | Record it and wait for a behaviorally equivalent second occurrence |
| Project agent hardcodes installed Foundry paths | Plugin cache paths are version-stamped and agent files do not expand the loader variable | Invoke/preload stable skill names |
| Gate config is replaced during adoption | Existing settings represent project decisions | Merge and report every difference |
| Shared HTTP client created per request | Destroys pooling and TLS reuse | Own one client in application lifespan and inject lightweight wrappers |
| Service calls `commit()` under a committing session dependency | Transaction ownership becomes split and non-atomic | Choose one owner; default to request dependency commit and service `flush()` |
| Unit test makes a real network call | It passes for reasons the suite cannot control | Fake the Protocol or use a mock transport at the client boundary |

## 13. Maintenance and contribution rules

When changing the Python pillar itself:

- Keep Python rules in `python/RULES.md`; the root `RULES.md` only arbitrates among pillars.
- Keep guides, rubrics, and templates runtime-portable with repository-relative links.
- Use install-root paths only in adapter-layer skill/agent content, and always scope them through
  the Python component.
- Give every skill `name` and `description` frontmatter.
- Preserve stable rubric IDs; withdraw rather than reuse.
- Update rubric examples and the deciding-command mapping when a gate item's contract changes.
- Keep deterministic executable code standard-library only when feasible and place it according to
  who invokes it.
- State why a new standard exists, show a concrete before/after, and date material rule changes.
- Prefer a clearer threshold in an existing rule over a new mandate.
- Never add tracker-, product-, stack-, or project-specific examples to core SDLC documents; keep
  Python-specific content in the Python pillar and application examples in user documentation such
  as this guide.

Run the repository checks before pushing:

```bash
python3 scripts/validate_repo.py
claude plugin validate . --strict
```

Also confirm that component-scoped installed paths resolve and no template markers survive into any
generated output.

## 14. Compact operating checklist

### Adopt

- Install Foundry once.
- Run `init-standards` in the project.
- Review merged config instead of assuming it replaced nothing.
- Fill declaration layers, scopes, gate, roots, overrides, and domain context.
- Pin Python, tools, and all dependencies with a lockfile tool.
- Make the full gate executable and green.

### Design and build

- Run SDLC architecture first when using the SDLC pillar.
- Run `architect-feature` for the blueprint and L3 rubric.
- Keep modules domain-first.
- Start with direct AsyncSession service functions, simple command models, Depends/composition root,
  and the least durable background rung that meets requirements.
- Define Protocols for injected/faked boundaries and Pydantic models at trust boundaries.
- Write the L3-named tests, including every stated failure mode.

### Review and learn

- Run the gate before spending review attention.
- Use `rubric-audit` for blocking compliance.
- Use `rubric-remediate` only on failed IDs and re-prove them with the same verification mode.
- Store uncovered findings separately from compliance failures.
- Promote only after the second occurrence, and only into project-owned L2.
- Use `review-python` for optional improvement and always preserve what already works well.
- Capture durable architecture/domain decisions through the brain pillar when it is enabled.

Used this way, the Python pillar is not just a style reference. It is a feedback system: declared
standards shape design, specifications name tests before implementation, the mechanical gate owns
what tools can decide, audits own agreed invariants, advisory review owns judgment, and recurring
production lessons become project-specific prevention without polluting the shared framework.

## 15. Complete shared-rubric quick lookup

The requirement prose in the rubric files remains authoritative. This table is an operational index
for resolving an audit result and choosing its evidence.

### 15.1 Layer 0 items

| ID | Severity | Verify | Observable requirement |
|---|---|---|---|
| L0-01 | blocker | review | No credential, token, key, or connection secret is committed in source, config, or fixtures. |
| L0-02 | blocker | review | Every external input is validated against an explicit schema/type contract before business logic. |
| L0-03 | blocker | review | A catch-all never silently discards an error; it logs and re-raises, returns a defined failure, or records it. |
| L0-04 | blocker | review | Network, subprocess, and browser automation calls declare explicit timeouts. |
| L0-05 | major | review | Transient retries are bounded and backed off; unsafe mutations are not retried without a duplicate guard. |
| L0-06 | blocker | review | Every external mutation is inherently idempotent or protected by a deduplication key. |
| L0-07 | major | review | External operations log start/completion/failure with correlation while excluding unnecessary sensitive data. |
| L0-08 | blocker | gate | The declared test command exits successfully. |
| L0-09 | major | test | One bad batch item is isolated, recorded for reprocessing, and represented as partial success. |
| L0-10 | major | review | Environment-specific URLs, paths, identifiers, and toggles are externalized and documented. |
| L0-11 | major | gate | The declared lockfile is tracked according to the Lockfile gate command. |
| L0-12 | major | review | Internal timestamps are explicit UTC; localization occurs only at presentation/export. |
| L0-13 | blocker | review | Money uses exact decimals or integer minor units, including intermediate calculations. |
| L0-14 | minor | review | No commented-out code, unreachable branches, or unused exports are committed. |
| L0-15 | minor | review | Public interfaces state purpose, inputs, outputs, and caller-relevant failure modes. |
| L0-16 | major | review | Finite resources are released through guaranteed cleanup on success and error paths. |
| L0-17 | major | review | Integration credentials are least-privilege; broader scopes have documented justification. |
| L0-18 | blocker | test | Every failure mode named by L3 has a test that exercises and asserts that behavior. |
| L0-19 | blocker | test | Every new or substantially changed module has a happy-path test. |
| L0-20 | major | review | The lock resolves every direct and transitive third-party dependency to an exact version. |

### 15.2 Layer 1 items

| ID | Severity | Verify | Observable requirement |
|---|---|---|---|
| L1-01 | blocker | gate | `ruff check` exits clean under committed configuration, including unused-suppression checks. |
| L1-02 | blocker | gate | Pyright exits clean and committed `typeCheckingMode` is explicitly `strict`. |
| L1-03 | blocker | review | All API request and response bodies use Pydantic models; raw dictionaries do not cross the boundary. |
| L1-04 | major | review | Inbound Pydantic models reject unexpected fields with `extra="forbid"`. |
| L1-05 | blocker | review | Async paths contain no blocking I/O; unavoidable sync work is offloaded appropriately. |
| L1-06 | major | review | Async HTTP clients are process-lifetime resources, not created per request. |
| L1-07 | blocker | review | Every httpx call has explicit non-`None` timeout configuration. |
| L1-08 | blocker | review | Domain exceptions are typed and translated to structured HTTP errors; broad catches obey L0-03. |
| L1-09 | major | review | Shared clients, settings, and sessions arrive through DI/lifespan state rather than mutable module state. |
| L1-10 | major | review | Work expected to exceed seconds leaves the request handler and returns a trackable job reference. |
| L1-11 | major | review | Configuration is declared with `pydantic-settings` and sourced from the environment. |
| L1-12 | major | review | Python datetimes are timezone-aware and SQLAlchemy timestamp columns enable timezones. |
| L1-13 | blocker | test | Every test named by the L3 rubric exists and asserts its specified behavior. |
| L1-14 | major | gate | Project-wide line coverage meets the declared floor, defaulting to 80%. |
| L1-15 | minor | review | New filesystem path logic uses `pathlib.Path`, not string or `os.path` joining. |
| L1-16 | minor | gate | Ruff `T20` finds no undeclared `print()`; legitimate entry points are exempted in committed config. |
| L1-17 | blocker | review | Database values always use bind parameters, including raw SQL text. |
| L1-18 | blocker | review | Subprocess and browser automation inputs cannot become unsafe shell/evaluate/selector interpolation. |
| L1-19 | major | gate | The project's declared lockfile is tracked according to its Lockfile command. |
| L1-20 | blocker | gate | Ruff/pyright-covered signatures annotate every parameter and return, within declared config exclusions. |
| L1-21 | blocker | review | Classes never instantiate their own concrete dependencies; callers inject them. |
| L1-22 | major | review | An injected dependency that is faked has a `Protocol`/`ABC`, and consumers type the abstraction. |
| L1-23 | major | review | Domain-significant timeouts, ceilings, sizes, and states are named constants or Enum members. |
| L1-24 | blocker | gate | Ruff `B006` finds no mutable parameter default. |
| L1-25 | blocker | review | Database, HTTP, queue, and file I/O functions are async unless a documented sync-only reason exists. |
| L1-26 | major | review | Every deliberate `Any` has a same-line justification. |
| L1-27 | blocker | review | Unit tests mock/fake external boundaries and make no live network calls. |
| L1-28 | minor | review | Module-level loggers use deferred formatting instead of eager f-string/percent formatting. |
| L1-29 | major | review | The interpreter is pinned through a project declaration, `.python-version`, or container image. |
| L1-30 | minor | review | Every inline `noqa` explains why that suppression is necessary. |
| L1-31 | major | review | A resolver/lockfile tool such as uv or Poetry manages dependencies; the lock is not hand-maintained. |

## 16. Shipped tool-configuration reference

### Ruff rule families selected by the template

| Code | Role |
|---|---|
| `F` | Undefined names, unused imports, and other Pyflakes checks |
| `E`, `W` | Pycodestyle errors and warnings |
| `I` | Import ordering |
| `N` | PEP 8 naming conventions |
| `UP` | Modern Python syntax upgrades |
| `ANN` | Function annotation coverage |
| `ASYNC` | Blocking/incorrect operations in async code |
| `S` | Bandit-derived security checks |
| `BLE` | Blind/broad exception catches |
| `B` | Bugbear correctness checks, including mutable defaults and exception chaining |
| `A` | Built-in name shadowing |
| `C4` | Comprehension simplification/correctness |
| `DTZ` | Timezone-aware datetime rules |
| `T20` | Prohibits unconfigured `print()` |
| `PT` | Pytest idioms |
| `RET` | Return/guard-clause shapes |
| `SIM` | Safe simplifications |
| `TID` | Import hygiene, including absolute-import policy |
| `PTH` | `pathlib` use |
| `ERA` | Commented-out code |
| `PL` | Pylint-derived complexity and design checks |
| `TRY` | Exception anti-patterns |
| `G` | Logging-format rules |
| `C90` | McCabe complexity |
| `RUF` | Ruff-specific checks, including unused `noqa` detection |

Template-wide ignores are `ANN401` (allow justified `Any`), `TRY003` (domain exception messages),
and `S104` (container binding). Per-file ignores are separately scoped for tests, re-exporting
`__init__.py` files, generated Alembic revisions, and explicitly declared printing entry points.

### Pyright parameters

| Parameter | Shipped value | Meaning |
|---|---|---|
| `include` | `app`, `tests` | Paths checked; change for `src` layouts |
| `exclude` | caches, virtualenv, Alembic revisions | Non-source/generated paths |
| `typeCheckingMode` | `strict` | Required by L1-02 for a passing audit |
| `pythonVersion` | `3.12` | Parser/type semantics; must match project pin |
| `reportMissingImports` | `true` | Missing imports fail type checking |
| `reportMissingTypeStubs` | `false` | Unavailable third-party stubs do not fail adoption |

### Pytest parameters

| Parameter | Shipped value | Meaning |
|---|---|---|
| `asyncio_mode` | `auto` | Async tests run without a marker on every function |
| `testpaths` | `tests` | Collection root; adapt to project layout |
| `addopts` | `--strict-markers` | Unknown markers fail rather than silently selecting nothing |
| `markers` | `integration` | Declares tests that hit real infrastructure |

### Pre-commit hooks

The template pins and runs `ruff` with `--fix`, `ruff-format`, merge-conflict detection, TOML and
YAML validation, end-of-file normalization, trailing-whitespace removal, and private-key detection.
Pyright stays out because it requires the complete resolved environment; it belongs in the editor
and authoritative CI gate.
