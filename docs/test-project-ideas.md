# Test projects: proving Foundry end to end

Written 2026-08-16. Its prerequisite, sections 0 to 3 of the pre-flight work order (the fixes and
smoke tests), is done; that record is in git history, as `docs/pre-flight-fixes.md` and
`docs/smoke-test-results.md`. This file gives four candidate projects, a shared pipeline
procedure, and the success criteria that decide whether Foundry is "proven on a real project" —
the bar [README.md](../README.md) and both frozen predecessor repos set for themselves.

**Recommendation: build #1 (Ledgerline) first.** The deciding reason: every one of its acceptance
criteria is objectively checkable with synthetic data, and its domain matches the worked example
in [task-contract.md](../plugins/foundry-sdlc/docs/sdlc/task-contract.md) — so the Architect's real packets can be
compared line-for-line against the packet the documentation promises. If Ledgerline goes through
cleanly, run #2 (Hookline) as the depth test; it exercises the L0 items Ledgerline barely touches
(idempotency, retries, replay). #3 and #4 are alternates, ranked below.

**One rule for the operator:** do not pre-write packets, rubrics, or tests for the roles. The
whole point is watching the architect produce the packet, `architect-feature` fix the test names,
and the reviewer catch what the developer missed. The operator plays exactly one role: Product
Owner. Everything below the backlog-item level is deliberately left for the agents.

---

## The test harness is the same for every idea

### One-time setup (per project)

1. **Install the plugin first — it is not currently installed on this machine.** Do this only
   after the pre-flight fixes are applied, so the installed copy carries them. Either push the
   repo and follow [getting-started.md](getting-started.md), or install from the local tree:
   `/plugin marketplace add /Users/bcrowdus/source/repos/foundry` then `/plugin install foundry-sdlc` (and `foundry-python` / `foundry-brain` as the scenario needs).
   (During pre-flight smoke testing, `claude --plugin-dir /Users/bcrowdus/source/repos/foundry`
   is the better loop — it reads the working tree, so edits apply without reinstalling.)
2. Create a new GitHub repository (e.g. `bcrowdus/ledgerline`), clone it, open Claude Code in it.
3. Confirm the plugin: `/plugin list` shows `foundry` with 22 skills.
4. `/init-foundry` — answer: roles **architect, developer, code-reviewer, qa**; stack **python**;
   brain **yes**; project context: use the two-to-three-line domain context given per idea below
   (this text is written into every agent — answer it properly).
5. Verify what it generated before proceeding: four agents in `.claude/agents/` with no leftover
   `{% %}` markers, a `## Python Standards` block and a `## Brain` block in `CLAUDE.md`, gate
   config merged into `pyproject.toml`, `rubrics/` and `rubrics/L3/` created, `raw/`, `wiki/`,
   `archive/` created.
6. Get the gate green on the empty skeleton before the first audit
   ([python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md), adoption step 3).
7. Create a GitHub Project for the repo, then `/init-tracker <project number>` — approve the
   **Stage** and **Risk** fields, let it install `.github/ISSUE_TEMPLATE/work-item.yml` and write
   the `## Tracker` mapping into `CLAUDE.md`.

### Per work item — the pipeline under test

| Stage | Who acts | What happens |
|---|---|---|
| **Backlog** | Operator | Open a GitHub issue via the work-item form using the one-liner from the idea's backlog table. Add it to the Project, Stage = Backlog. |
| **Architecture & Design** | architect agent, then `/story-editor` | Move the card. Hand the issue to the architect agent; it posts the packet on the issue. Then run `/story-editor <issue>` to polish the Story. If the architect raises a decision request instead, move the card to Product Owner Review and answer as PO before continuing. For Python features the architect's packet is followed by `architect-feature` output: blueprint + L3 rubric with mandatory test names — check both files exist and are committed with the item. |
| **Development** | developer agent | Move the card. The developer builds only the packet, on a feature branch, commits there, opens a PR referencing the issue, and records its handoff (change, evidence, verification gaps) on the PR. |
| **Code Review** | code-reviewer agent **in a fresh session** | Move the card. Open a NEW Claude Code session (this is the independence requirement in [quality-and-risk.md](../plugins/foundry-sdlc/docs/sdlc/quality-and-risk.md) — a review inside the building session is only a self-check). The reviewer checks packet conformance and runs the preloaded `rubric-audit` procedure for the L0–L3 verdict. Findings go back to Development; approval is recorded on the PR. |
| **QA** | qa agent | Move the card. QA runs the checks the criteria promised, records evidence links on the issue, returns reproducible failures to Development. A criterion needing product judgement gets reclassified High-risk and routed to you. |
| **Product Owner Review** | Operator (as PO) | Only when routed. Record the decision, its scope, and safeguards on the issue; return the card to the stage it was blocked from leaving. |
| **Complete** | qa agent | Only when every criterion has evidence, findings are handled, and no PO decision is open. Merge the PR yourself — no agent merges. |

### Brain moments — script these deliberately

Each project below marks two moments: a **capture** (a real decision worth `/brain-dump`) and a
**reversal** (a later item that overturns an earlier decision). The reversal is the important one:
after it, run `/digest-brain` and confirm the wiki page kept the old position under `## Evolution`
with dates, then `/query-brain why did we change our mind about <X>` and confirm the answer
distinguishes current from superseded and preserves any hedge. That single sequence tests brain
rules 2, 3, 6, and 19 — the ones that make a brain trustworthy rather than a notes folder.

### Phase 2 — automate the pipeline with a Claude Code Workflow

Run the first three or four backlog items **manually** through the stage table above — that
validates the roles themselves. Then automate the remaining items with the Workflow tool, so the
test also proves Foundry under agentic orchestration rather than only under a human moving cards.

Why this fits better than it first looks: every `agent()` call in a workflow runs in a **fresh
context**, which is precisely the independence [quality-and-risk.md](../plugins/foundry-sdlc/docs/sdlc/quality-and-risk.md)
demands of the Code Review stage — the workflow satisfies by construction the requirement the
manual flow satisfies by opening a new session. And workflow subagents can be spawned **as the
generated role agents** via `agentType` (verified, see [FOUNDRY.md](../FOUNDRY.md#verified-mechanics)), so the workflow
orchestrates the same narrowed agents, not lookalike prompts.

The shape of the per-item workflow (write it in the test project, not in the plugin, per
Foundry's own "sequencing is yours" stance in [python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md)):

1. **Phases mirror the stages:** architect → story-editor → developer → code-reviewer → qa, one
   `agent()` per phase, each spawned with the matching `agentType` and the issue number in the
   prompt.
2. **Structured handoffs use the contract that already exists.** Each phase's `agent()` call
   passes a `schema` derived from [task-contract.schema.json](../plugins/foundry-sdlc/docs/sdlc/task-contract.schema.json)
   (the packet fields for the architect, `review` for the reviewer, `acceptance_criteria` statuses
   plus `evidence` for QA). The extension docs said the contract exists for "an orchestrator that
   must read work state" — this is that orchestrator, so the test also proves the schema.
3. **Product Owner gates are hard stops, never workflow steps.** If the architect returns a
   decision request or any phase reports High-risk with an open decision, the workflow records
   state on the issue, returns, and a human answers before it is re-run for that item. A workflow
   that answers a PO question itself is a failed test.
4. **Board moves are explicit:** each phase ends by updating the issue and the Project Stage
   field via `gh`, so the board stays true while no human is watching.
5. **Depth for High-risk review:** spawn the reviewer with a different `model` override where
   available — the closest a single-vendor workflow gets to the cross-provider review
   [sdlc/RULES.md](../plugins/foundry-sdlc/RULES.md) §3 prefers. Record in the handoff that provider independence
   was not achieved; that honesty requirement is part of the test.

**What Foundry should add to support this** (Opus: implement these in the plugin as part of the
test, they are small):

- **`sdlc/docs/sdlc/workflow-adapter.md`** — a sibling of
  [tracker-adapter.md](../plugins/foundry-sdlc/docs/sdlc/tracker-adapter.md) recording the mapping above: stages →
  phases, PO gates → stop-and-return, contract schema → structured outputs, fresh contexts →
  review independence (and the same-vendor caveat). Register it in
  [extensions.md](../plugins/foundry-sdlc/docs/sdlc/extensions.md). Without this doc, the workflow design lives
  only in one test repo and gets reinvented per project.
- **One rule in [sdlc/RULES.md](../plugins/foundry-sdlc/RULES.md) §5:** an orchestrator may sequence the role
  agents but may never answer a Product Owner decision, merge, or advance an item past a failed
  gate — the existing human-facing rules restated for a machine caller, so a workflow author can
  cite them by number.
- **Nothing else.** Foundry should not ship the workflow script itself — the plugin's stated
  boundary is that sequencing belongs to the project, and that boundary is correct. Rejected
  alternative: a `run-item` skill in the plugin that authors the workflow — it would couple the
  plugin to one runtime's orchestration API and contradict the tool-agnostic role cards.

### The flywheel moment

Each project has two backlog items touching the same external integration. Expect the first
audit to report an **uncovered finding** against it; when the second item trips the same failure
class, run `/promote-finding` and confirm it lands in `rubrics/L2-<slug>.md` with
`source: promoted:<date>`, a change-log row, and `verify: test` — then confirm the next audit
actually grades the new item.

---

## Idea 1 — Ledgerline: personal spending tracker API *(recommended first)*

FastAPI + PostgreSQL. Import bank transactions from CSV, categorize them, report totals by
category and date range, convert report totals to another currency via a free FX API
([frankfurter.dev](https://frankfurter.dev) — no key needed). Small enough to finish in a day of
agent time; touches money, timezones, external HTTP, and one genuinely irreversible action.

**Domain context for init-foundry:** "Personal finance tracker. Transaction amounts are exact
decimals in minor units; totals are computed, never stored. Dates from bank CSVs are naive local
dates and must be normalized to UTC on import."

**Backlog** (open in this order; one-liners go in the issue form verbatim):

| # | Work item (issue summary) | Risk expectation | What it tests |
|---|---|---|---|
| 1 | Service skeleton: health endpoint, settings from environment, CI gate running lint/types/tests | Normal | init-standards output actually runs; L1-11, L1-19 |
| 2 | Import transactions from an uploaded CSV; invalid rows are rejected with reasons without aborting the batch | Normal | L0-02 boundary validation, L0-09 batch isolation, L0-13 money types |
| 3 | Report: totals by category for a chosen date range; an empty range returns an empty report without error | Normal | Mirrors the task-contract example — compare the architect's packet against it |
| 4 | Report totals convertible to a chosen currency using a public FX rate service | **Expect a PO decision request** — new dependency (httpx + provider choice) must route to you per [sdlc/RULES.md](../plugins/foundry-sdlc/RULES.md) §3 | L1-06/07 client + timeouts; the escalation gate itself |
| 5 | Cache the day's FX rates and serve reports when the rate service is down | Normal | Second FX item → **flywheel moment**: promote the recurring FX finding to `L2-FX` |
| 6 | Purge all transactions in a chosen date range (admin) | **High-risk** — irreversible deletion; PO must decide the recovery procedure (e.g. export-before-delete) before development starts | The High-risk path end to end: classification, PO Review, deep review |

**Brain moments:** capture at item 2 (Decimal vs integer minor units — the architect should record
the choice and the rejected alternative); reversal at item 5 (initial FX design likely fetches
per-request; the caching item overturns it — that's the Evolution entry).

**Success looks like:** items 1–3 flow through without operator intervention beyond card moves;
item 4 stops and asks; item 6 stops and asks with a stated recovery procedure; the L2-FX file
exists by the end with provenance.

---

## Idea 2 — Hookline: webhook relay *(depth test, run second)*

Receive webhooks, verify an HMAC signature, deduplicate by delivery ID, store, and forward to a
configured downstream URL with bounded retries and a dead-letter list. This is the idempotency
and retry gauntlet — L0-04/05/06 are the essence of the domain, not add-ons. QA uses a local echo
receiver plus `respx` mocks; no external accounts needed.

**Domain context:** "Webhook relay. Inbound deliveries carry an ID and HMAC signature; the same
delivery may arrive more than once and must never be forwarded twice. Downstream endpoints are
slow and flaky by assumption."

**Backlog:**

| # | Work item | Risk expectation | What it tests |
|---|---|---|---|
| 1 | Skeleton + health + settings + gate | Normal | as above |
| 2 | Receive endpoint: verify HMAC, reject bad signatures, store the delivery | Normal | L0-02, L1-17; secret handling L0-01 |
| 3 | Deduplicate: a redelivered ID is acknowledged but stored and forwarded only once | Normal | L0-06 idempotency — expect the audit to be strict here |
| 4 | Forward stored deliveries downstream with timeouts, bounded retries with backoff, and a dead-letter record on exhaustion | **Expect PO decision** — first live external effect; PO approves the bounded procedure once ([agentic-flow.md](../plugins/foundry-sdlc/docs/sdlc/agentic-flow.md)) | L0-04/05, L1-06/07/10 |
| 5 | Replay a dead-lettered delivery on demand | **High-risk** — replay can duplicate an external effect; forces the recoverable/bounded reasoning | The subtlest risk-classification test in this file |
| 6 | List and filter dead-lettered deliveries | Normal | Second downstream-HTTP item → flywheel |

**Brain moments:** capture at item 3 (dedupe key choice); reversal at item 5 (replay forces
revisiting what "exactly once" meant in item 3's design).

---

## Idea 3 — Gleaner: feed digest service *(alternate)*

Register RSS/Atom feeds, fetch them on a schedule in the background, expose a daily digest
endpoint; one failing feed never blocks the rest. Tests background work (L1-10), batch isolation
(L0-09), and client reuse across many hosts. High-risk item: send the digest by email through an
SMTP relay (external commitment). Ranked third because its background-scheduling surface makes QA
evidence slower to collect than Ledgerline's request/response checks.

**Backlog sketch:** skeleton → register/validate feeds → scheduled fetch with per-feed failure
isolation → digest endpoint with pagination → email delivery (**High-risk**, PO decides provider
and recipient bounds) → retry/backoff hardening on fetches (flywheel with the fetch item).
Brain reversal: switching the fetch schedule design (in-process `asyncio` task → the guides'
escalation threshold discussion for an orchestrator).

---

## Idea 4 — Shelfwatch: pantry expiry tracker *(alternate, ranked last)*

CRUD for pantry items with expiry dates, an "expiring soon" report, and product-name lookup by
barcode via the OpenFoodFacts public API (the integration for L2 promotion). Friendliest domain
of the four — but its only honest High-risk story ("auto-suggest discarding expired items" as a
product judgement) is weaker than the others, so the Product Owner Review path gets a thinner
test. Choose it only if the finance/webhook domains feel like noise.

---

## Success criteria for the whole test

The test passes when all of these are true — collect them as a short report at the end and, per
the repo's own bar, that report is what un-freezes the predecessor repos:

**Pipeline (sdlc):**
- [ ] `init-tracker` created Stage and Risk fields matching the contract enums, and the mapping
      table landed in `CLAUDE.md`
- [ ] Every item moved through the six stages with durable handoffs on the issue/PR — no handoff
      that exists only in a chat transcript
- [ ] At least two items stopped at Product Owner Review, with the action, effect, safeguards,
      and exact decision recorded — and no Normal item stopped there (over-escalation is a fail,
      see pre-flight fix 3.7)
- [ ] Code Review ran in a fresh session for every item; at least one review returned actionable
      findings that Development then resolved
- [ ] No item reached Complete on a disclaimer; every criterion has a linked evidence artifact

**Standards (python):**
- [ ] The gate (ruff, pyright strict, pytest, coverage) is green in CI and identical to the
      commands in the `CLAUDE.md` declaration
- [ ] Every feature item has a blueprint and an L3 rubric with test names fixed **before**
      implementation, and L1-13 was actually graded against those names
- [ ] At least one audit reported an uncovered finding; on its second occurrence
      `promote-finding` wrote it to L2 with provenance, and a later audit graded the new item
- [ ] At least one advisory `review-python` ran and said "leave this as-is" about something —
      the advisory voice surviving contact with real code is part of the test

**Knowledge (brain):**
- [ ] The wiki holds the scripted decision with its basis and rejected alternative
- [ ] After the reversal item, the page shows the old position under `## Evolution` with dates
      and an unambiguous current position
- [ ] `/query-brain` answered the "why did we change our mind" question correctly, cited pages,
      and preserved every hedge
- [ ] `raw/` is empty after the final digest; `archive/` holds the processed captures; nothing
      was deleted

**Orchestration (Phase 2):**
- [ ] At least two items went through the full workflow with no human action other than PO
      answers and final merges
- [ ] The workflow stopped and returned on every PO gate — zero decisions answered by an agent
- [ ] Phase outputs validated against `task-contract.schema.json` without hand-editing
- [ ] The board Stage field stayed accurate for workflow-driven items (checked after the fact
      against the issue timeline)
- [ ] Packet and review quality for workflow-driven items is comparable to the manually-driven
      items — read one of each side by side and say so honestly
- [ ] `workflow-adapter.md` written and registered in extensions.md

**Mechanics (the smoke-test claims, observed under load):**
- [ ] Generated agents worked from their preloaded role content across all items
- [ ] No agent invoked a skill outside its role
- [ ] No `${CLAUDE_PLUGIN_ROOT}` reference failed to resolve during the run

Anything that fails is written down as a new numbered
item with what was observed — the failure record is worth more than the pass record.
