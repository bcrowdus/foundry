# Foundry review and test-project candidates

**Review date:** 2026-08-23  
**Repository version reviewed:** `1.3.0` at commit `e43976f`  
**Review scope:** the root composition model, all three components, all 25 skills, the Python
auditor, all five generated-agent templates, the layered rubrics, the SDLC task contract, setup
guidance, prior smoke-test evidence, repository validation, and candidate projects for an initial
real-world trial.

This document has two purposes:

1. Record how Foundry is designed to work, what is already strong, and what should be fixed or
   improved before treating it as proven.
2. Describe several small Python projects in enough detail to choose two that will exercise the
   brain, Python, and SDLC pillars deliberately.

The proposed projects assume Python 3.12+, FastAPI, PostgreSQL, SQLAlchemy async, Alembic, pytest,
and a Streamlit interface. They are intentionally small enough to finish, but not toy programs
whose only acceptance criterion is that a page loads.

---

## Executive assessment

Foundry has a strong underlying architecture. The three components are complementary rather than
three unrelated prompt collections:

```text
Brain: durable decisions, lessons, gaps, and proposals
          ↓ query before work / capture after work

SDLC: backlog → architecture → development → code review → QA → complete
                        ↓
Python: blueprint → L3 rubric → gate/audit → remediation → promotion
```

The repository currently passes both of its validation paths:

```bash
python3 scripts/validate_repo.py
claude plugin validate . --strict
```

No current manifest, JSON syntax, frontmatter, or checked-link defect prevents the plugin from
validating. The remaining concerns are behavioral and cross-document issues that those structural
checks do not presently cover.

The repository is suitable for a controlled pilot after the high-priority release, rubric, and
Streamlit-scoping issues below are addressed or explicitly worked around. It should not yet be
treated as proven for unattended or general project use; completing two real projects is the right
next test.

---

## How the three pillars work

### Pillar 1: brain and durable knowledge

The brain is an epistemic system rather than simply a notes directory. It distinguishes material
by how trustworthy and current it is:

| Surface | Meaning |
|---|---|
| `wiki/` | Curated, current knowledge. Current positions take precedence over history. |
| `projects/` | Optional project-scoped curated knowledge. |
| `raw/` | Unprocessed provenance. It can support a claim but is never an answer by itself. |
| `raw/local/` | Local-only material that models may read but the workflow never commits or moves. |
| `archive/` | Immutable processed captures and operational absorption/digest ledgers. |
| `gaps.md` | A derived view of important missing knowledge recorded on curated pages. |
| `proposals/` | Quarantined model inference. It is never testimony and the digest never reads it. |

The main loop is:

1. `brain-dump` captures supplied material immediately, or `interview-brain` draws out knowledge
   one question at a time.
2. `digest-brain` searches for related pages, merges rather than overwrites, records changed
   thinking under `## Evolution`, regenerates the gap sheet, archives processed material, and
   optionally commits the brain changes.
3. `query-brain` answers from curated current knowledge first and preserves uncertainty and source
   basis.
4. `review-brain` and `validate-brain` surface decay or structural problems without silently
   changing knowledge.
5. `consult-brain` performs the analytical part: it identifies tensions and patterns, then offers
   one grounded suggestion at a time. Its suggestions are stored in `proposals/`, isolated from
   the digest so the model cannot turn its own inference into apparent fact.
6. `upgrade-brain` applies authored structural migrations, while `absorb-projects` selectively
   promotes cross-project lessons from explicitly registered project brains.

This trust separation is the most distinctive part of Foundry. In particular, rule 19 prevents
historical or raw material from being reported as a current decision, while rules 25–28 separate
recommendations from testimony and keep agents from silently expanding product scope.

### Pillar 2: Python patterns, practices, and compliance

The Python component provides fifteen guides, two framework-owned rubric layers, project-owned
extension layers, six skills, gate configuration, and the default `python-auditor` agent.

Its four rubric layers are:

| Layer | Ownership | Purpose |
|---|---|---|
| L0 | Foundry | Universal engineering requirements such as secrets, timeouts, idempotency, cleanup, money, and UTC. |
| L1 | Foundry | Python/FastAPI requirements such as strict typing, Pydantic boundaries, async I/O, dependency injection, and PostgreSQL safety. |
| L2 | Consuming project | Recurring integration or domain failures promoted after the second occurrence. |
| L3 | Consuming feature | Feature-specific invariants and mandatory test names written before implementation. |

The core cycle is:

```text
architect-feature
  → blueprint + L3 rubric + required test names
  → implementation
  → rubric-audit
  → rubric-remediate when needed
  → promote-finding when the same uncovered failure occurs twice
```

The most important distinction is between two review modes:

- `review-python` asks whether correct code could beneficially improve. It is advisory, includes
  before/after examples, and must be willing to say “leave this as-is.”
- `rubric-audit` asks whether code violates a rule already agreed to. It is blocking, reports
  Pass/Fail or Unverified per item, and cannot invent a requirement during the audit.

The guides also avoid automatic over-engineering. Direct service functions, FastAPI `Depends`,
Pydantic command models, and in-process background work are defaults. Repositories, dependency
containers, command buses, orchestrators, and message brokers must earn their added complexity
through an explicit threshold.

### Pillar 3: the agentic SDLC

The core flow is:

```text
Backlog → Architecture & Design → Development → Code Review → QA → Complete
                         ↘ Product Owner Review
```

The five roles have intentionally narrow ownership:

| Role | Owns | Does not own |
|---|---|---|
| Story Editor | Plain-language quality of the Story | Scope, criteria, risk, or design |
| Architect | The buildable issue packet and risk classification | Implementation or missing product intent |
| Developer | The approved implementation and objective checks | Scope expansion, Product Owner decisions, or merging |
| Code Reviewer | Independent conformance of the change to its packet | Replacing the design with a personal preference |
| QA | Evidence for every acceptance criterion | Subjective product judgement or test-strategy design |

Every item receives a Story, one to four acceptance criteria, an out-of-scope boundary, a technical
plan, a verification approach, and a risk classification before Development begins.

Normal work proceeds without routine Product Owner approval. Work stops at Product Owner Review
only when an agent would otherwise make an unbounded real-world change, access sensitive systems
beyond recorded authority, choose an unsettled product/security/dependency/cost trade-off, or act
without a credible recovery path. High-risk review uses the same Code Reviewer at greater depth in
a context independent from Development.

### How the pillars compose on one work item

For a Python project with a brain enabled, the expected flow is:

1. The Architect reads the backlog item, inspects the product and code, and queries the brain for
   relevant prior decisions.
2. The Architect writes the SDLC packet.
3. The Architect follows `architect-feature` to create the Python blueprint and L3 rubric before
   implementation.
4. A Story Editor optionally improves only the Story.
5. The Developer queries applicable decisions, implements the packet and required tests, runs the
   mechanical gate, captures durable implementation decisions, commits on a feature branch, and
   opens a pull request.
6. A fresh Code Reviewer checks packet conformance and performs the L0–L3 rubric audit. Advisory
   Python suggestions remain distinct from blocking failures.
7. QA runs the promised checks and records evidence for each criterion.
8. Important new decisions and lessons are captured to the brain. The human deliberately runs the
   digest to curate them.
9. Recurring uncovered Python findings are promoted into L2 after the second occurrence.

---

## Findings and recommended fixes

### High priority: fix before relying on the pilot result

#### 1. Release version and installed-cache integrity

The plugin and marketplace still declare version `1.3.0`, but commits `a5d18da` and `e43976f`
made substantial runtime safety corrections after commit `4155541` introduced version 1.3.0. The
repository also has no `v1.2.0` or `v1.3.0` tag.

Claude caches installed plugins by version. A machine that installed the original 1.3.0 can retain
the pre-fix implementation even after a reinstall. This is the same class of issue previously
encountered during the 1.0.0 to 1.0.1 update.

**Recommended fix:** bump the plugin and marketplace to `1.3.1`, tag it, install it into a clean
cache, and repeat the installed-copy smoke checks.

#### 2. Several `verify: gate` requirements are not decidable from gate output

`rubric-audit` states that a gate item is decided from the configured command output alone. Several
items currently include obligations those commands cannot prove:

- L0-08 requires tests for the happy path and every failure mode. A passing pytest process cannot
  prove that all required failure modes were enumerated.
- L0-11 and L1-19 require a committed lockfile, but the declared gate has no lockfile or repository
  state check.
- L1-02 requires every use of `Any` to carry a same-line justification. Pyright does not enforce
  that comment, and the Ruff template explicitly ignores `ANN401`.
- L1-13 requires exact L3 test names and mocked external boundaries. A plain pytest exit code
  cannot prove either condition.
- L1-16 requires a module-level logger and deferred formatting. Ruff can catch `print()` and some
  logging patterns, but not the whole requirement.

**Recommended fix:** split mixed requirements into separately verifiable items, reclassify their
verify mode, or add deterministic repository checks whose output the audit consumes. Until then,
the audit should report the undecidable portion as `UNVERIFIED`, not Pass.

#### 3. Define the Streamlit applicability boundary

The current L1 rubric applies to FastAPI backends and requires database, HTTP, queue, and file I/O
to be async. Conventional Streamlit code is synchronous and rerun-driven. Applying the same L1
rules indiscriminately to an entire FastAPI + Streamlit repository will create false failures or
encourage awkward event-loop bridges.

For the pilot, use this boundary:

```text
Streamlit UI → FastAPI API → services → async SQLAlchemy → PostgreSQL
                         ↘ external clients/background work
```

- Streamlit never reads PostgreSQL directly.
- The FastAPI package receives the complete L0/L1 audit.
- The Streamlit package is audited as an explicit separate scope.
- Any necessary synchronous-I/O exception is written as a project override with a concrete reason,
  not silently ignored.

**Longer-term enhancement:** allow rubric layers to declare applicable paths, or split Python core,
FastAPI, and Streamlit into composable stack layers.

### Important hardening work

#### 4. Strengthen the task contract or add a semantic validator

The JSON Schema currently accepts all of the following:

- `state: complete` with no review or evidence and unverified criteria;
- High-risk work with an empty `risk_reason`;
- Product Owner Review with an empty `product_owner_decision` object; and
- unknown typo fields such as `statte`.

The documentation correctly says some workflow rules are policy checks rather than schema checks,
but several of these conditions can be expressed mechanically.

**Recommended fix:** add `additionalProperties: false`, nested required fields, non-empty strings,
and stronger state-specific conditions. Add a small semantic validator for rules that JSON Schema
cannot express cleanly, especially evidence-to-criterion completeness and legitimate state
transitions.

#### 5. Preserve initialized brain structure across a fresh clone

For a technical project, `init-brain` creates `raw/`, `wiki/`, and `archive/` but intentionally
does not write the explanatory README files used by a plain-language brain. Empty directories are
not stored by Git, so a fresh clone may contain the `CLAUDE.md` declaration without the declared
brain structure.

**Recommended fix:** use intentional placeholder files, or require every consuming brain skill to
create a missing declared directory safely and report the repair.

#### 6. Limit brain and developer commits to owned files

`digest-brain` and `upgrade-brain` may commit inside a consuming repository, and the Developer role
commits the implementation. None explicitly requires inspecting dirty state and staging only the
files that operation owns. In a dirty worktree, an overly broad `git add` can accidentally commit
unrelated human work.

**Recommended fix:** add a shared invariant: inspect status first, identify exact owned paths,
stage those paths only, verify the staged diff, and never include unrelated pre-existing changes.

#### 7. Correct dead or unreliable paths in copied/read documents

- `python/templates/L2-integration-rubric.md` contains a `${CLAUDE_PLUGIN_ROOT}` link. Once copied
  into a project rubric, that variable will not resolve.
- The L3 template lives under `rubrics/L3/` but links to `../docs/architecture/`; it needs to go up
  two directory levels.
- `brain/migrations/1-to-2.md` refers to a `${CLAUDE_PLUGIN_ROOT}` path from inside a migration
  document. Smoke testing established that substitution happens in skill text, not arbitrary files
  read later by a tool.
- The work-item and tracker documents also contain plugin-root links that are informationally dead
  when read as ordinary Markdown, although `init-tracker` carries a usable resolved source path.

**Recommended fix:** pass resolved paths from the loading skill, use consuming-project-relative
links where the artifact is copied, and extend validation to cover rendered/copied template paths.

#### 8. Reconcile stale setup documentation

The root README and Getting Started guide still say the plugin has 22 skills. It now has 25:
10 brain, 6 Python, and 9 SDLC. The root list omits `upgrade-brain` and `consult-brain`.

Getting Started also says generated agents retain `Grep` and `Glob`, contradicting the verified
finding that Claude Code 2.1.224 exposes neither. The SDLC README describes copying or mounting the
SDLC documents as its ordinary setup, while `init-foundry` says the normal plugin setup leaves
those documents in the plugin.

**Recommended fix:** make the root README and Getting Started guide the current operational path;
mark submodule/copy instructions explicitly as the legacy or pinned alternative.

#### 9. Report incomplete greenfield Python setup honestly

`init-standards` can create the declaration and tool configuration before a greenfield project has
a `[project]` table, dependency manager, lockfile, package, or installed gate tools. It should not
imply that the declared gate can run at that point.

**Recommended fix:** its final report should list every prerequisite still needed before the first
gate run, without taking ownership of the user's dependency-manager choice.

### Valuable enhancements

#### 10. Make generated-agent rendering deterministic

`create-agent` asks the model to interpret Jinja-style templates rather than using a renderer.
This has worked in the measured cases, but rendering conditionals, boolean expressions, YAML lists,
and numbering is deterministic work.

Add a small packaged renderer and snapshot tests for all 20 combinations:

```text
5 roles × Python/generic × brain/no-brain
```

Tests should also verify role-card synchronization, valid YAML, skill lists, no template markers,
no plugin paths, and the `disallowedTools: Skill` contract.

#### 11. Make model choice a project decision

All five generated roles and `python-auditor` hardcode `model: opus`. This can be expensive and
prevents a project from assigning different models by stage.

**Recommended fix:** inherit by default or ask during `init-foundry`, with an optional per-role
mapping. Independence for Code Review should remain a project/runtime property rather than being
confused with the model label in the template.

#### 12. Add a consuming-project doctor and fixture

A read-only `validate-foundry` or `doctor-foundry` skill would close an important setup gap. It
could check:

- the expected `CLAUDE.md` blocks and absence of duplicate blocks;
- generated agent YAML, preload lists, and leftover template markers;
- gate commands, installed tools, strict Pyright mode, and lockfile presence;
- brain schema, directory presence, and ignored local material;
- tracker mapping and task-contract vocabulary; and
- Streamlit/FastAPI applicability declarations.

A checked-in minimal consuming-project fixture would let CI exercise initialization artifacts and
fresh-clone behavior without turning Foundry itself into a product repository.

#### 13. Turn strict plugin validation into a hard CI gate when possible

The repository's structural validation is a hard CI gate, but `claude plugin validate --strict`
still uses `continue-on-error: true`. Local validation currently passes. Once an unauthenticated CI
run is confirmed, make that job blocking so future platform-level manifest drift cannot ship.

#### 14. Explicitly smoke-test the plugin-owned Python auditor's path behavior

The plugin agent loads as `foundry:python-auditor`, but its body contains a direct
`${CLAUDE_PLUGIN_ROOT}` path. Existing smoke tests prove expansion in preloaded skill text and
failure in project-local agent definitions; they do not explicitly record whether a plugin-owned
agent body receives substitution.

Add one installed-copy smoke test that asks the auditor to read its Python rules and reports the
resolved path. If plugin-agent bodies do not expand, preload a suitable entry skill or remove the
direct path dependency.

---

## Project ranking method

A 1–10 scale is used because 1–5 compresses materially different levels of coverage. A score is
not a judgement of whether an idea is a good product. It measures how thoroughly the project can
exercise one Foundry pillar during the planned pilot.

| Score | Meaning |
|---|---|
| 1–2 | Incidental use. The pillar is installed but contributes little to the project. |
| 3–4 | Limited use. A few core operations run, without much depth or evolution. |
| 5–6 | Meaningful partial use. The project exercises several important capabilities. |
| 7–8 | Broad use. Most important capabilities arise naturally across multiple work items. |
| 9 | Near-complete pressure test. Almost every major capability is deliberately exercised. |
| 10 | Full pilot use. The project is specifically shaped to exercise nearly every major capability, including difficult paths. |

The ratings assume the project follows the proposed backlog, including a real decision reversal,
an independent review, a High-risk/Product Owner gate, and at least one recurring Python finding.
Building only the first CRUD screen would earn substantially lower scores.

### Summary ranking

| Pilot rank | Project | Brain | Python | SDLC | Total / 30 | Product usefulness after pilot |
|---:|---|---:|---:|---:|---:|---|
| 1 | Spending tracker | 8 | 9 | 10 | 27 | Useful spending-analysis tool; not yet a complete budgeting system |
| 2 | Webhook relay | 7 | 10 | 10 | Useful local webhook relay/lab; needs hardening for public production traffic |
| 3 | Availability monitor | 7 | 10 | 9 | Usable personal/small-project availability monitor |
| 4 | Data-quality workbench | 8 | 9 | 8 | Usable local CSV data-quality workbench |
| 5 | Feed digest | 8 | 9 | 9 | Usable personal feed collector and digest, with a deliberately narrow reader experience |
| 6 | Experiment journal | 10 | 7 | 8 | Usable personal experiment and decision tracker; strongest brain test |
| 7 | Maintenance planner | 9 | 8 | 8 | Usable personal maintenance record and planner after reminder work |
| 8 | Pantry tracker | 7 | 8 | 7 | Usable pantry inventory prototype; long-term accuracy depends on easy data entry |

---

## Project 1: Spending tracker

### What it is

The spending tracker is a personal transaction ledger and spending-analysis application. The pilot is not a
full-fledged budgeting platform. Its purpose is to import transactions, make them trustworthy,
categorize them, and answer questions about where money went.

The user imports a bank CSV through Streamlit. FastAPI validates every row, stores accepted
transactions in PostgreSQL, and returns rejected rows with specific reasons without aborting the
whole batch. The user can create categories and categorization rules, correct a transaction, and
view spending by category and date range. An optional foreign-exchange integration converts report
totals while preserving the original transaction currency and exact value.

### How usable the pilot would be

The completed pilot would be a genuinely useful personal spending tracker for someone comfortable
with manual bank CSV exports. It could answer:

- How much did I spend by category this month?
- Which transactions failed to import, and why?
- Which merchants are still uncategorized?
- How did spending change between two periods?
- What is a report total in another selected currency?

It would **not yet be a complete budgeting system**. A full budget product would normally need
planned monthly allocations, income planning, rollover rules, account reconciliation, transfers,
split transactions, recurring bills, savings goals, forecasting, bank synchronization, and perhaps
shared household access. Those are intentionally excluded from the pilot so the project proves
Foundry rather than becoming a months-long finance product.

After the Foundry pilot, a practical “personal budget v1” could add category targets, monthly
budget-versus-actual reporting, recurring-income expectations, transfer handling, and account
reconciliation. The initial ledger remains the correct foundation for that product.

### Proposed pilot features

1. Service skeleton, settings, health endpoint, PostgreSQL migration, and green CI gate.
2. CSV import with a declared input format, exact money representation, duplicate detection, and
   per-row rejection results.
3. Categories, merchant categorization rules, and manual correction.
4. Category/date-range reports, including an objectively tested empty range.
5. Streamlit import, correction, and reporting screens that communicate only through FastAPI.
6. Foreign-exchange conversion through a public API with explicit timeouts and error translation.
7. Daily FX caching and a defined stale-rate behavior when the provider is unavailable.
8. Export-before-purge and date-range deletion, treated as High-risk until the Product Owner
   records an acceptable recovery procedure.

### What is deliberately out of scope

- Direct bank login or account aggregation.
- Payment initiation or movement of money.
- Investment, tax, debt-payoff, or credit-score features.
- Multi-user authorization.
- Predictive financial advice.
- Complete zero-based or envelope budgeting.

### Pillar ratings

**Brain: 8/10.** The project naturally creates decisions about integer minor units versus Decimal,
CSV date interpretation, transfer treatment, category ownership, and whether cached FX values are
acceptable. The FX cache creates a planned reversal from a per-request design, which tests
Evolution history and current-versus-superseded answers. It does not require the brain's deepest
cross-project absorption features.

**Python: 9/10.** It exercises Pydantic input boundaries, async SQLAlchemy, PostgreSQL constraints,
exact money, batch isolation, HTTP clients, timeouts, caching, dependency injection, migrations,
unit/integration testing, L3 tests, and an L2 FX rubric. It touches nearly all relevant L0/L1
concerns without requiring a broker or large-scale concurrency.

**SDLC: 10/10.** The work divides cleanly into Normal items, a dependency decision, a meaningful
High-risk purge, objective criteria, independent review, QA evidence, and a recurring integration
finding suitable for promotion. The documented task-contract example already uses its reporting
domain, making it the strongest test of whether actual agent packets match Foundry's promises.

### Brain moments to script

- **Capture:** choose integer minor units or Decimal and record the rejected alternative.
- **Reversal:** replace per-request FX fetching with daily cached rates and a defined stale-data
  policy.
- **Consultation:** after several imports, ask the brain what operational gap is most likely to make
  reports misleading. Keep any suggestion quarantined until the Product Owner accepts it.

### Honest High-risk path

Purging transaction history is irreversible at the data level unless an export or backup procedure
is defined and tested. The Product Owner should decide the recovery boundary before Development,
then QA should prove the bounded procedure with synthetic data.

---

## Project 2: Webhook relay

### What it is

The webhook relay is a webhook receiver and relay. Another system sends it an event; the webhook relay verifies the
sender, stores the event, acknowledges receipt, and forwards it to a configured downstream URL.
Delivery systems retry, arrive out of order, time out, and occasionally send the same event more
than once, so correctness depends on handling failure rather than merely handling the happy path.

Streamlit provides an operations dashboard: accepted and rejected deliveries, forwarding status,
attempt history, dead-lettered events, and guarded replay controls. PostgreSQL stores the original
validated event, delivery identity, attempts, terminal state, and audit timestamps.

### How usable the pilot would be

The pilot would be a useful local webhook development tool or a relay for a small trusted personal
integration. It could sit between a test sender and a local application and make retries and
failures visible.

It would not yet be a general public webhook platform. Production use would need tenant
isolation, authentication for the dashboard, encrypted secret management, rate limiting, payload
size limits, abuse protection, queue-backed workers, operational alerting, deployment redundancy,
retention policies, and stronger observability.

### Proposed pilot features

1. Service skeleton, PostgreSQL schema, settings, and gate.
2. Signed receive endpoint with HMAC verification and bounded payload size.
3. Delivery-ID deduplication: duplicates are acknowledged but never stored or forwarded twice.
4. Downstream forwarding with explicit timeouts and typed error translation.
5. Bounded retry scheduling with backoff and a terminal dead-letter record.
6. Streamlit delivery timeline and dead-letter dashboard.
7. Guarded manual replay with a recorded reason and a duplicate-effect warning.
8. Filters, retention reporting, and an export of delivery evidence.

### What is deliberately out of scope

- Multi-tenant public hosting.
- Arbitrary customer-written transformation code.
- Exactly-once guarantees across systems that do not support idempotency.
- A distributed message broker in the initial architecture.
- Production secrets administration through the UI.

### Pillar ratings

**Brain: 7/10.** It produces durable knowledge about signature formats, deduplication identity,
retryable status codes, and what “exactly once” can honestly mean. Replay forces a meaningful
revision to the original deduplication model. It generates fewer product-domain decisions than
the spending tracker or the experiment journal.

**Python: 10/10.** This is the most demanding Python test: HMAC boundaries, secret handling,
idempotency, concurrency, shared HTTP clients, explicit timeouts, bounded retries, backoff, partial
failure, state machines, background work, PostgreSQL uniqueness, test doubles, integration tests,
and adversarial audit findings all arise naturally.

**SDLC: 10/10.** The packet boundaries and objective criteria are clear, while replay creates an
honest Product Owner gate because it can duplicate an external effect. Reviewer independence and
QA evidence matter materially. A recurring downstream HTTP failure is an excellent L2 promotion
test.

### Brain moments to script

- **Capture:** decide whether the sender's delivery ID, a payload hash, or a composite key defines
  a duplicate.
- **Reversal:** manual replay changes the original promise from “forward once” to a more precise
  bounded delivery contract.
- **Consultation:** ask what assumption about downstream behavior is least supported by evidence.

### Honest High-risk path

Manual replay can cause a downstream system to repeat a charge, message, or record creation. The
Product Owner must decide when replay is authorized, what downstream idempotency evidence is
required, and how the action is recorded.

---

## Project 3: Availability monitor

### What it is

The availability monitor is a small availability monitor. A user registers HTTP endpoints, chooses a check
interval and expected response conditions, and sees current status, response time, and incident
history in Streamlit. FastAPI manages monitors and results; a bounded background loop performs
checks; PostgreSQL stores monitor definitions, samples, and incidents.

An incident begins only after a declared failure threshold and closes only after a declared
recovery threshold. That avoids sending an alert for one transient network error. A later feature
can send notifications through email or a webhook, deduplicated so one incident produces one open
and one recovery notification rather than a message on every check.

### How usable the pilot would be

The pilot could genuinely monitor a handful of personal sites, home services, or development APIs.
It would provide useful historical evidence and could run continuously on one small host.

It would not compete with a commercial observability platform. It excludes geographically
distributed probes, synthetic browser journeys, log/trace ingestion, on-call scheduling,
large-scale retention, advanced service-level objectives, and high-availability monitoring of the
monitor itself.

### Proposed pilot features

1. Monitor CRUD and input validation.
2. Bounded scheduled checks with per-host concurrency limits and shared HTTP clients.
3. Success criteria for status code, response time, and optional response-text matching.
4. Incident opening and recovery thresholds.
5. Streamlit current-status board and response-time history.
6. Notification integration with one alert per incident state transition.
7. Pause/resume and maintenance windows.
8. Retention cleanup with an export or backup rule.

### Pillar ratings

**Brain: 7/10.** The brain records why intervals, thresholds, timeouts, and maintenance behavior
were selected. Real observations can overturn the initial threshold design. The knowledge is
useful, though less semantically rich than a decision-centric application.

**Python: 10/10.** It exercises async concurrency, timeouts, cancellation, background lifecycle,
HTTP client reuse, resource limits, time-series queries, idempotent notifications, PostgreSQL
state transitions, and deterministic tests around time.

**SDLC: 9/10.** It supports several objectively verifiable packets and a meaningful dependency and
external-notification gate. Its deletion path can also test recovery. It is slightly less direct
than the webhook relay for replay and duplicate external effects.

### Brain moments to script

- **Capture:** why a monitor becomes unhealthy after a specific number of consecutive failures.
- **Reversal:** observed flapping causes a switch from a single threshold to separate failure and
  recovery thresholds.

### Honest High-risk path

Sending real notifications is an external commitment. The Product Owner decides approved
recipients, rate limits, quiet hours, and how a notification storm is stopped and recovered.

---

## Project 4: Data-quality workbench

### What it is

The data-quality workbench is a local CSV data-quality workbench. A user uploads a dataset in Streamlit, selects or
creates a validation profile, and receives accepted rows, rejected rows, rule-by-rule counts, and a
downloadable error report. PostgreSQL stores dataset metadata, profile versions, run summaries,
and optionally accepted normalized records; original files can remain on local disk or object
storage depending on the chosen boundary.

A validation profile can specify required columns, data types, allowed values, ranges, uniqueness,
date formats, and cross-field conditions. Profiles are versioned so a later run can explain which
rules produced its result.

### How usable the pilot would be

The pilot would be a useful personal tool for inspecting exports before loading them elsewhere. It
could validate bank exports, inventory lists, contact lists, or other CSV files without writing a
new script each time.

It would not yet be an enterprise data catalog or ETL platform. It excludes distributed
processing, arbitrary SQL pipelines, lineage across many systems, role-based governance,
petabyte-scale files, automatic schema inference treated as truth, and scheduled production loads.

### Proposed pilot features

1. File upload with size/type constraints and streaming-safe handling.
2. Schema discovery presented as a suggestion, never silently enforced.
3. Versioned validation profiles.
4. Per-row validation with batch failure isolation.
5. Streamlit run summary, error exploration, and downloadable error report.
6. Comparison of quality results across profile versions or repeated datasets.
7. Optional normalization preview before accepted data is stored.
8. Data purge with retention and recovery rules.

### Pillar ratings

**Brain: 8/10.** Schema meaning, null interpretation, authoritative identifiers, and validation-rule
changes create valuable durable knowledge. Gaps are especially natural: an unknown column or
ambiguous code can be recorded as askable or blocked rather than guessed.

**Python: 9/10.** It exercises file boundaries, Pydantic validation, streaming and memory limits,
batch isolation, PostgreSQL JSON/schema representation, deterministic rule engines, exact error
reporting, and extensive parameterized tests. It has less external-HTTP depth unless an optional
storage or schema-registry integration is added.

**SDLC: 8/10.** Acceptance criteria are exceptionally objective, which is excellent for QA. It
offers High-risk retention/deletion decisions and strong L3 rubrics, but fewer independent external
effects than the webhook relay or the availability monitor.

### Brain moments to script

- **Capture:** decide whether schema inference is advisory or authoritative.
- **Reversal:** a real ambiguous column forces a validation profile from coercion to explicit
  rejection, preserving the earlier rationale under Evolution.

### Honest High-risk path

Persisting or deleting uploaded data can affect sensitive material. The Product Owner decides
whether raw files are retained, where they live, how long they remain, and how a purge is verified.

---

## Project 5: Feed digest

### What it is

The feed digest is a personal RSS/Atom collector and daily digest service. A user registers feeds, the
system fetches them on a schedule, validates and normalizes entries, deduplicates repeated items,
and presents a daily digest in Streamlit. PostgreSQL stores feed configuration, fetch attempts,
entries, and read/saved state.

One broken or slow feed never blocks the others. The dashboard shows stale feeds and the reason
their last fetch failed. A later feature can send a bounded email digest or expose a read-only API
for another personal tool.

### How usable the pilot would be

The pilot would be a useful private feed reader and failure-transparent daily digest for a modest
number of feeds. It would be deliberately simpler than a polished commercial reader.

It would not initially include mobile applications, social sharing, full-text scraping of every
site, machine-learning ranking, team collaboration, offline synchronization, or a general-purpose
newsletter inbox.

### Proposed pilot features

1. Feed registration and format validation.
2. Scheduled fetching with shared clients, timeouts, bounded concurrency, and per-feed failure
   isolation.
3. Entry normalization and stable deduplication.
4. Daily digest query with pagination and saved/read state.
5. Streamlit digest and feed-health screens.
6. Retry/backoff behavior for transient failures.
7. Email or webhook delivery of one bounded daily digest.
8. Retention and feed-removal behavior that preserves or explicitly deletes history.

### Pillar ratings

**Brain: 8/10.** It creates decisions around duplicate identity, feed freshness, scheduling,
retention, and whether full-text extraction is ethical and necessary. A scheduler escalation or
ranking change gives the brain meaningful evolution.

**Python: 9/10.** It exercises external parsing boundaries, async HTTP, background scheduling,
batch isolation, timeouts, retries, deduplication, pagination, and PostgreSQL. It can produce a
strong L2 feed-integration rubric.

**SDLC: 9/10.** The work splits into clean packets and objective checks. Email delivery supplies a
real external-effect decision. It offers slightly weaker High-risk behavior than replay in the webhook relay.

### Brain moments to script

- **Capture:** choose the stable entry identity when feeds provide inconsistent GUIDs.
- **Reversal:** move from a simple in-process schedule to a more durable mechanism only after a
  measured reliability signal crosses the guide's escalation threshold.

### Honest High-risk path

Email delivery requires approved recipients, frequency, failure behavior, and duplicate prevention.
The Product Owner also decides whether fetching full article content is in scope rather than letting
an agent silently turn a feed reader into a scraper.

---

## Project 6: Experiment journal

### What it is

The experiment journal helps one person make and review small decisions deliberately. A user records a
hypothesis, alternatives, expected outcome, confidence, measures, and a review date. Later they
record observations and an outcome. The application compares expectations with results and offers
simple evidence-backed prompts such as “this assumption has failed in three related experiments.”

FastAPI and PostgreSQL store structured experiment records. Streamlit supports creation, progress,
review, and comparison. The product's recommendations remain explainable rules or summaries; it is
not an opaque machine-learning prediction system.

### How usable the pilot would be

The pilot could be a genuinely useful personal decision and learning journal. It would help with
development practices, routines, purchases, study methods, or other bounded experiments.

It would not be a scientific laboratory information system, statistical analysis suite, project
management product, or autonomous decision maker. It would not prove causation or recommend
high-stakes medical, legal, or financial actions.

### Proposed pilot features

1. Experiment, alternative, measure, and review schemas.
2. Status workflow: proposed, active, awaiting review, completed, abandoned.
3. Expected versus observed outcome capture.
4. Streamlit review queue and comparison dashboard.
5. Rule-based surfacing of repeated assumption failures or overdue reviews.
6. Links between related experiments and decisions.
7. Export and deletion with a clear retention policy.
8. Optional reminder integration.

### Pillar ratings

**Brain: 10/10.** This is the strongest possible brain pilot. The product domain itself generates
decisions, evidence, contradictions, changing confidence, gaps, interviews, review cycles, and
grounded proposals. It can also test the boundary between structured application data and curated
development/product knowledge: the brain should learn durable lessons, not mirror every database
row.

**Python: 7/10.** It exercises modeling, PostgreSQL, API boundaries, state transitions, rule-based
analysis, testing, and Streamlit. It has less natural pressure on concurrency, retries,
idempotency, and external HTTP unless reminders are added.

**SDLC: 8/10.** Features are easy to packetize, and product-language decisions are meaningful.
However, most work is Normal and internally recoverable, so the High-risk and independent-effect
paths are less demanding.

### Brain moments to script

- **Capture:** define what evidence is sufficient to call an experiment completed.
- **Reversal:** an early “confidence score” design is revised after the first reviews show that
  confidence and evidence strength are different concepts.
- **Consultation:** ask the brain to identify one recurring unsupported assumption, then verify
  that its suggestion remains a proposal until the human promotes it.

### Honest High-risk path

Recommendations must be explicitly bounded as prompts for reflection rather than authoritative
advice. The Product Owner decides prohibited high-stakes domains and the language used to prevent a
model-generated suggestion from reading as fact.

---

## Project 7: Maintenance planner

### What it is

The maintenance planner is a household maintenance record and planner. A user records assets such as an HVAC unit,
water heater, vehicle, appliance, or smoke detector; stores model information and maintenance
history; defines recurring tasks; and sees what is due soon in Streamlit. PostgreSQL stores assets,
tasks, service events, costs, and supporting notes.

The pilot can calculate due dates from the last completed event and a declared interval. A later
integration might use local weather to adjust seasonal reminders or send a bounded reminder.

### How usable the pilot would be

After its core and reminder features, the pilot would be a useful private maintenance log and
planning tool. Its value grows over time as service history accumulates.

It would not be a contractor marketplace, warranty claim service, predictive-maintenance system,
home automation controller, or authoritative safety inspector. It should never recommend that a
user ignore manufacturer or professional safety guidance.

### Proposed pilot features

1. Asset registry and attachments/notes metadata.
2. Recurring maintenance tasks and due-date calculation.
3. Completion history, exact cost tracking, and next-due calculation.
4. Streamlit due-soon dashboard and asset timeline.
5. Reminder delivery with quiet hours and duplicate prevention.
6. Optional weather-assisted seasonal suggestions.
7. Export of one asset's complete history.
8. Archive versus purge behavior for retired assets.

### Pillar ratings

**Brain: 9/10.** Maintenance decisions, owner-manual guidance, observed service intervals, vendor
advice, and real changes over years create rich provenance and Evolution history. `interview-brain`
can capture unwritten household procedures particularly well.

**Python: 8/10.** It exercises dates, recurrence, exact money, PostgreSQL relations, attachments,
notifications, external weather data, and testing around time. Its async and failure depth is lower
than the availability monitor or the webhook relay.

**SDLC: 8/10.** The product supports clear feature packets and meaningful reminder/data-retention
decisions. Many criteria are objective, but its riskiest domain statements must remain carefully
bounded as suggestions rather than certified safety advice.

### Brain moments to script

- **Capture:** record the basis for a maintenance interval—manual, technician, direct observation,
  or inference.
- **Reversal:** observed usage or a later manual changes the interval while preserving the old
  recommendation and its source.

### Honest High-risk path

The Product Owner decides how safety-related suggestions are phrased and whether reminders can be
sent automatically. The application must distinguish a stored manufacturer recommendation from an
inference generated by the application or brain.

---

## Project 8: Pantry tracker

### What it is

The pantry tracker is a pantry inventory and expiry tracker. A user records products, quantities, storage
locations, opened dates, and expiry or best-before dates. Streamlit shows items expiring soon and
supports quick consumption, disposal, or quantity adjustment. FastAPI owns all operations and
PostgreSQL stores the inventory and history.

An optional Open Food Facts integration can fill product names and package details from a barcode.
A simple suggestion screen can identify items that might be used soon, but it should not make food
safety claims beyond recorded rules and clearly identified sources.

### How usable the pilot would be

The pilot could be useful for a small pantry if data entry is quick and the user updates quantities
consistently. Its primary product risk is not technical sophistication; it is stale inventory when
recording an item is more work than the value received.

It would not include grocery delivery, precise nutritional advice, household-user synchronization,
receipt OCR, automatic shelf sensors, authoritative food-safety decisions, or a sophisticated meal
planner.

### Proposed pilot features

1. Pantry item and location CRUD.
2. Expiring-soon calculation with clear local-date presentation.
3. Quantity adjustment and immutable inventory-event history.
4. Streamlit dashboard and fast consume/discard actions.
5. Barcode lookup with timeout, error translation, and cached product metadata.
6. “Use soon” suggestions grounded only in current inventory.
7. Shopping-list export for depleted staples.
8. Archive/purge behavior for item history.

### Pillar ratings

**Brain: 7/10.** The brain can record terminology, household preferences, barcode-provider limits,
and changes to date interpretation. The knowledge is useful but usually less consequential than
the spending tracker's financial semantics or the maintenance planner's long-lived procedures.

**Python: 8/10.** It exercises CRUD, PostgreSQL history, date handling, an external HTTP client,
caching, exact quantities, and Streamlit boundaries. It offers less concurrency and retry depth
than the webhook relay, the availability monitor, or the feed digest.

**SDLC: 7/10.** The features produce clean packets and objective QA, but the normal workflow is
mostly straightforward. Food-safety wording and destructive history purge provide Product Owner
gates, although they are less central to the product than replay is to the webhook relay.

### Brain moments to script

- **Capture:** decide how expiry, best-before, and opened-on dates differ in the product.
- **Reversal:** actual use reveals that manual quantity accuracy is unrealistic, leading to a
  simpler in-stock/low/out model while preserving the old design rationale.

### Honest High-risk path

The Product Owner decides the boundary between neutral inventory reminders and food-safety advice.
The system must never silently present a generated inference as proof that an item is safe to eat.

---

## Recommended project pairs

### Best proof of Foundry overall: Spending tracker + Webhook relay

The spending tracker is the best first project because its behavior is understandable, its results are
objective, and its reporting feature mirrors Foundry's task-contract example. It tests money,
batch imports, PostgreSQL, reporting, an external API, a genuine decision reversal, and a bounded
destructive action.

The webhook relay is the best second project because it tests the failure modes the spending tracker only touches:
idempotency, retries, replay, deduplication, background delivery, and external side effects. If
Foundry works across both, it has been tested on both ordinary business data and adversarial
integration behavior.

### Best pair for learning Streamlit: Spending tracker + Data-quality workbench

Both products make the UI valuable rather than decorative. The spending tracker provides forms, corrections,
filters, and reports. The data-quality workbench adds file upload, error exploration, version comparison, and
downloads. This pair gives less retry/replay depth than the webhook relay but is the strongest test of the
FastAPI/Streamlit boundary.

### Best pair for the brain pillar: Experiment journal + Maintenance planner

These create the richest long-lived knowledge, interviews, changed positions, review signals, and
grounded proposals. They are weaker as an adversarial distributed-systems test, so they are better
when the brain is the main question rather than the Python audit flywheel.

### Best pair for Python engineering depth: Webhook relay + Availability monitor

This pair heavily exercises async I/O, HTTP clients, concurrency limits, lifecycle management,
retries, idempotency, notifications, time, PostgreSQL state transitions, and failure isolation. It
is the least representative pair for ordinary CRUD/product work but the strongest technical stress
test.

---

## What happens after two projects are selected

The setup plan for each selected project should include:

1. Resolve the high-priority Foundry issues that would invalidate the pilot, or record an explicit
   temporary workaround.
2. Define the project repository layout and the separate FastAPI and Streamlit applicability
   boundaries.
3. Create the Python package and lockfile, Docker/PostgreSQL environment, Alembic configuration,
   and green empty-project gate.
4. Run `init-foundry` interactively with explicit role, stack, brain, model, and project-context
   answers.
5. Inspect every generated agent and configuration block before committing setup.
6. Initialize the tracker and record its stage mapping.
7. Create the first six to eight backlog items without pre-writing the Architect's packet or L3
   tests for the agents.
8. Script the brain capture, reversal, query, review, and consultation moments.
9. Run early items manually through every SDLC stage in separate contexts.
10. Record rubric failures, remediation loops, uncovered findings, and the first justified L2
    promotion.
11. Test at least one Normal item and one honest Product Owner decision gate.
12. Finish with a Foundry evaluation report: which mechanics worked, which required human rescue,
    what drifted, and what must change in the plugin before a larger personal product begins.

The project should be judged twice: once as software that a person can use, and once as a test
harness for Foundry. A polished application that quietly bypasses the brain or role handoffs is a
failed Foundry pilot; a ceremonially perfect pipeline that produces unusable software is also a
failed pilot.
