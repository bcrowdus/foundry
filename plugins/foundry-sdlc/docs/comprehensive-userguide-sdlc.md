# Comprehensive SDLC User Guide

This guide explains how to adopt and operate Foundry's SDLC pillar in a software project. It
covers every SDLC document, role, skill, generated-agent template, and executable tool, then shows
how the pillar composes with Foundry's Python standards and brain without making either one a
dependency.

The SDLC is a lean delivery system for one Product Owner directing specialized agents. Its core
idea is simple: every item becomes a bounded, verifiable packet before implementation; each stage
has one owner; each handoff is durable; and an agent stops when it reaches a decision or action
outside its recorded authority.

## 1. The system at a glance

```text
Backlog → Architecture & Design → Development → Code Review → QA → Complete
                         ↘ Product Owner Review ↗
```

The normal path has six stages. **Product Owner Review** is a temporary exception stage for a
specific High-risk decision, sensitive or live action, missing recovery evidence, or subjective
product judgement. It is not a routine approval queue.

The five agent roles are deliberately narrower than the board:

| Role | Owns | Durable handoff |
|---|---|---|
| Story Editor | The Story's plain language only | Polished Story, or a question for the Architect |
| Architect | Investigation and the buildable issue packet | Complete packet, or a Product Owner decision request |
| Developer | Implementation and objective self-checks | Feature-branch change, evidence, and pull request |
| Code Reviewer | Independent conformance review | Approval for QA, or actionable findings for Development |
| QA | Acceptance-criterion verification | Complete with evidence, reproducible failure, or decision request |

There is no role that owns everything. The separation is the control mechanism: the Architect does
not implement, the Developer does not invent scope, the Reviewer does not edit, and QA does not
turn product taste into an automated pass.

## 2. Authority, portability, and Foundry boundaries

### 2.1 Precedence

When instructions disagree, use this order:

1. The consuming project's `CLAUDE.md`.
2. The applicable component rules, including [the SDLC rules](../RULES.md).
3. [Foundry's arbitration rules between the three plugins](../PRECEDENCE.md).
4. Defaults inside an individual skill.

The root rules arbitrate between pillars; they do not replace the numbered component rules. A
project can deliberately override Foundry, but it should record both the override and why it
exists.

### 2.2 The portable core and the Claude adapter

The pillar has two layers:

| Layer | Location | Purpose |
|---|---|---|
| Portable process | [`docs/sdlc/`](sdlc/), [`RULES.md`](../RULES.md), [`procedures/`](../procedures/) and [`PROCEDURES.md`](../PROCEDURES.md) | Runtime-neutral stages, packets, risk rules, role cards, tracker mapping, machine contract, and each skill's steps |
| Claude Code adapter | [`skills/`](../skills/) | Pointers to the procedures, generated-agent templates, and deterministic rendering |

Portable documents use repository-relative links. Claude skills may refer to component files
through the runtime's resolved plugin root because skills execute with the consuming project as
their working directory. A generated `.claude/agents/*.md` file must not contain a Foundry install
path: Claude's skill loader expands `CLAUDE_PLUGIN_ROOT`, but the agent-definition loader does not.

That distinction explains the generated-agent design. Each role card is inlined into its template,
while detailed procedures arrive through preloaded skills. Each skill's `SKILL.md` holds only its
settings and one line pointing at its procedure in `procedures/`, with the path filled in by the
skill loader, so a preloaded role skill tells the agent which procedure to read.

> **Changed 2026-11-15.** This table listed only `docs/sdlc/` and `RULES.md` as portable and
> called `skills/` "invocable procedures". Since Foundry's reorganization each skill's steps live
> in `procedures/`, listed in `PROCEDURES.md`, and a skill holds only a pointer.

### 2.3 What each Foundry pillar owns

| Concern | Owner | SDLC interaction |
|---|---|---|
| Work stages, issue packet, handoffs, risk gates | SDLC | This guide's subject |
| Durable knowledge capture and curation | brain | SDLC defines the trust and escalation boundary; `brain-dump`, `query-brain`, and `digest-brain` store and retrieve knowledge |
| Python design and code-quality standards | python | SDLC supplies the packet and delivery stages; Python supplies blueprints, guides, and L0-L3 rubrics |

The critical cross-pillar sequences are:

```text
SDLC architect packet → Python architect-feature blueprint and L3 rubric → Development

SDLC packet-conformance review ─┬→ Python review-python advisory suggestions
                                └→ Python rubric-audit Pass/Fail verdict

SDLC role work ↔ query-brain / brain-dump → digest-brain curation
```

These operations do not substitute for one another:

- `architect` decides what bounded work should be built. `architect-feature` derives the Python
  blueprint and feature rubric after that packet is approved.
- `code-reviewer` asks whether the change delivers its packet. `review-python` suggests Python
  improvements. `rubric-audit` grades agreed Python rules as Pass or Fail.
- `knowledge-capture.md` says how knowledge remains trustworthy. The brain pillar owns the actual
  storage, query, capture, and digest workflow.

All three components version together, but each can be used independently. A missing brain or
Python component causes its optional generated-agent section to be skipped with a warning; the
SDLC role still works.

## 3. Adoption paths

### 3.1 Ordinary plugin adoption

Install Foundry once through Claude Code's plugin commands:

```text
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-sdlc

# Optional, and independent — install either, both, or neither:
#   /plugin install foundry-python
#   /plugin install foundry-brain
/plugin list
```

The plugin list should show the single `foundry` plugin and its 26 skills. Uninstall the retired
standalone `brain-kernel` or `python-pattern-practices` plugins if they are still present; otherwise
the same skill names appear twice under different namespaces.

Then run this from the consuming project:

```text
/init-foundry
```

The initializer inspects the project and asks for:

- roles: `architect`, `developer`, `code-reviewer`, `qa`, and optionally `story-editor`;
- stack: `python` or `generic`;
- whether to initialize a brain;
- project context such as domain, constraints, and test approach; and
- a default agent model, or a per-agent choice.

For a generic SDLC-only project, choose the five roles you need, select `generic`, and decline the
brain. For a Python project using all three pillars, select `python` and enable the brain.

The ordinary four-role setup creates:

```text
.claude/agents/architect.md
.claude/agents/developer.md
.claude/agents/code-reviewer.md
.claude/agents/qa.md
CLAUDE.md                         # merged Foundry Configuration block
```

Python setup is delegated to `init-standards`; brain setup is delegated to `init-brain`. The SDLC
documents remain in the plugin, avoiding a copied process that silently drifts.

### 3.2 Pinned or non-Claude adoption

Copy or mount [`docs/sdlc/`](sdlc/) when a project needs an audited local copy, must pin the
process independently, or uses another runtime. Follow [the mount contract](sdlc/mount-contract.md):

- record the mount location and deliberate overrides in the consuming project's instruction file;
- use a submodule to pin, or copy only when maintaining a fork is intentional;
- keep shared-repository references within that repository; and
- copy runtime assets into the consuming project's discoverable runtime directory when required.

The maintenance cost is explicit: a copied process does not receive Foundry updates automatically.

### 3.3 Tracker choices

The SDLC does not require GitHub Projects. Use any Kanban tracker, issues plus pull requests, or one
JSON file per work item under `.sdlc/tasks/`. The issue remains the rich working record; the board
is only a view of ownership and state.

For GitHub Projects, explicitly invoke:

```text
/init-tracker 12
```

or pass the project URL. This is user-only because it writes to a live board. It creates or
reconciles Stage and optional Risk fields only after showing the differences and receiving
approval.

## 4. End-to-end example: adding saved report filters

This example applies the SDLC to a small web application that displays team expense reports. The
requested feature lets a signed-in user save a report filter and use it again later.

### 4.1 Backlog intake

The intake is intentionally incomplete:

```md
Title: Save report filters

People rebuild the same date and category filters each time they open the expense report. Let them
save a filter and select it again later.
```

A title and sentence are enough for Backlog. The submitter is not expected to invent acceptance
criteria or a technical plan.

### 4.2 Architecture & Design

Invoke the skill directly or assign the generated Architect agent:

```text
/architect EXP-142 investigate the saved-report-filter request
```

The Architect treats the request as a hypothesis, inspects the current report UI, API, persistence
model, and project instructions, then writes the smallest buildable packet:

```md
## Story

A signed-in user can save the date range and category choices on an expense report. The user can
select a saved filter later instead of choosing the same options again.

## Acceptance criteria

- Saving the current date range and category choices adds a named filter to that user's saved
  filter list. QA verifies this with
  `test_save_report_filter_persists_for_current_user` and an objective browser check.
- Selecting a saved filter applies its date range and categories to the report. QA verifies this
  with `test_apply_saved_report_filter_updates_report_query`.
- One user cannot view or apply another user's saved filters. QA verifies this with
  `test_saved_report_filters_are_isolated_by_user`.

## Out of scope

- Sharing filters between users.
- Reordering saved filters.
- Migrating filters from another reporting product.

## Technical plan

Add a user-owned saved-filter record through the existing data-access boundary. Add create and list
operations to the report API, then add save and select controls to the existing report page. Reuse
the current report-query validation. Run unit, API integration, and objective browser checks named
above.

## Risk and decisions

Normal. This stores preferences through the application's existing authenticated data path, uses
synthetic test accounts, changes no production access, and has the existing record-deletion path as
its recovery procedure. No Product Owner decision is open.
```

If this is a Python project, run `architect-feature` only after approving this packet. It creates a
blueprint and an L3 rubric with fixed test names; it does not replace the packet.

The Story Editor then reads the whole packet but edits only `## Story`:

```text
/story-editor EXP-142 polish only the Story
```

If “filter” is unfamiliar project vocabulary, the editor might produce:

```md
## Story

A signed-in user can save a set of expense-report choices, including the date range and categories.
The user can select those saved choices later instead of rebuilding the same report.
```

It must leave criteria, scope, plan, and risk unchanged. If plain wording reveals ambiguous product
intent, it returns a question to the Architect instead of deciding.

### 4.3 Development

Move the item to Development only when the packet is approved and no decision is open:

```text
/developer EXP-142 implement the approved packet
```

The Developer:

1. reads the complete packet and project rules;
2. creates a feature branch from the default branch;
3. implements only the saved-filter behavior and promised tests;
4. runs the declared gate and relevant checks;
5. performs a packet self-check;
6. inspects `git status`, stages only owned paths by name, and rereads the staged diff;
7. commits on the feature branch; and
8. opens a pull request referencing `EXP-142` with a durable handoff.

An example staging sequence is deliberately explicit:

```bash
git status --short
git add src/reports/saved_filters.py src/reports/routes.py tests/reports/test_saved_filters.py
git diff --cached
git commit -m "Add user-owned saved report filters"
```

Never replace the explicit `git add` with `git add -A`, `git add .`, or `git commit -a`. If an owned
file already contains edits from someone else, stop and ask rather than attributing them to this
item. The Developer never commits to the default branch and never merges.

Example pull-request handoff:

```md
## Development handoff

- Added user-owned saved-filter persistence, API operations, and report-page controls.
- Added the three tests named in EXP-142; all pass.
- Gate: ruff passed, pyright passed, 184 tests passed, coverage 87%.
- Browser evidence: artifact `ui-exp-142-save-and-apply.webm`.
- Verification gaps: none.
```

If implementation discovers that filters must be shareable, that changes product scope and returns
to Architecture & Design. If it requires a new vendor, unbounded production access, or another
unsettled material trade-off, it routes to Product Owner Review.

### 4.4 Code Review

Run Code Review in a context outside the one that built the change:

```text
/code-reviewer EXP-142 review PR 317 against its packet
```

The Reviewer reads the packet, project rules, pull request, diff, and objective output. A compliant
handoff could be:

```md
## Code Review

Stage result: approved for QA. This review ran in a fresh context from Development.

- Story and all three acceptance criteria are implemented.
- The change remains within the recorded scope.
- The user ownership predicate is applied to create, list, and load operations.
- The technical plan and project conventions are followed.
- Blocking findings: none.
- Suggestion: consider extracting the label formatter if a second caller appears; no change is
  needed for this item.
```

A concrete failure blocks; a valid alternative does not. For example, “another user can load a
filter by guessing its ID because the lookup omits the owner predicate” is blocking. “I prefer a
repository class here” is not blocking unless the packet or project rules require one.

Invoking `code-reviewer` in the same building session remains useful, but it is a self-check and
must say that it did **not** clear the Code Review stage.

On a Python project, the generated reviewer also receives:

- `rubric-audit` for the blocking L0-L3 Pass/Fail verdict; and
- `review-python` for non-blocking improvement suggestions.

The packet-conformance verdict stays separate from both.

### 4.5 QA and completion

After Code Review passes, invoke QA:

```text
/qa EXP-142 verify every criterion from PR 317
```

QA runs the promised checks and records evidence criterion by criterion:

```md
## QA evidence

1. PASS — `test_save_report_filter_persists_for_current_user`; browser artifact
   `ui-exp-142-save-and-apply.webm#save`.
2. PASS — `test_apply_saved_report_filter_updates_report_query`; browser artifact
   `ui-exp-142-save-and-apply.webm#apply`.
3. PASS — `test_saved_report_filters_are_isolated_by_user`; CI run 8841.

Code Review: passed in an independent context. Documentation remains accurate. No Product Owner
decision is open. EXP-142 may move to Complete.
```

An item does not complete with “not verified” beside a criterion. It returns to the stage that can
fix the gap. A reproducible behavior failure returns to Development; a missing or contradictory
design returns to Architecture & Design; a subjective criterion routes to Product Owner Review.

### 4.6 High-risk variation

Suppose the request also says, “Automatically share every saved filter with all users and email
them.” The Architect cannot decide the visibility policy or authorize live outbound messages. The
item or that distinct step becomes High-risk:

```md
## Risk and decisions

High-risk. The proposal exposes user-created report choices to other accounts and sends an external
message. Existing project rules define neither the visibility policy nor an approved bounded email
procedure. The Product Owner must decide which users may see a filter and whether this item may send
live email. Until then, Development may not implement or exercise those actions.
```

The decision request records the proposed action, potential effect, known safeguards, recovery
limits, recommendation, and exact decision needed. Once recorded, the item returns to the stage it
was blocked from leaving. Later work within a once-approved, bounded procedure can be Normal.

## 5. Work-item and risk contracts

### 5.1 The required packet

Development requires all five sections from [work-items.md](sdlc/work-items.md):

| Section | Contract |
|---|---|
| Story | Two to four plain-English sentences explaining behavior and reason to a non-code reader |
| Acceptance criteria | One to four distinct observable outcomes, each with an objective check or an explicit Product Owner judgement |
| Out of scope | At least one clear boundary stating what the item deliberately does not include |
| Technical plan | Small implementation approach, affected areas, and verification approach |
| Risk and decisions | Normal or High-risk, why, safeguards/recovery, and any exact decision required |

One criterion is valid if there is only one distinct outcome. More than four usually signals that
the item should be split. Evidence is linked after verification; it is not itself a criterion.

### 5.2 Normal versus High-risk

Risk classifies the proposed agent action or decision, not the application's subject matter. Work
in a banking or health application can be Normal when it uses synthetic data and stays inside a
recorded, bounded procedure.

Ask these questions in order:

1. Does the next action affect a live person, system, account, or external commitment?
2. If so, is it fully bounded by recorded authority and a credible recovery procedure?
3. Must the agent choose product behavior or a policy, security, dependency, or material-cost
   trade-off with no recorded answer?

Treat the step as High-risk when the live effect is not fully bounded, recovery is not credible, or
the third answer is yes or unknown. Recoverability includes the affected data, access, or service;
being able to revert code after sending a message or moving money is not recovery.

### 5.3 Completion conditions

An item reaches Complete only when:

- every acceptance criterion has its promised evidence;
- Code Review findings are resolved or explicitly handled;
- QA passes;
- affected documentation remains true; and
- no required Product Owner decision is open.

## 6. Machine-readable task contract

[task-contract.schema.json](sdlc/task-contract.schema.json) is an optional JSON Schema 2020-12
representation for orchestrators and dashboards. It is not required for issue-and-pull-request
workflows and does not replace the prose policy.

### 6.1 Top-level fields

| Field | Required | Values and meaning |
|---|---:|---|
| `id` | Yes | Non-empty work-item identifier |
| `title` | No | Non-empty display title when present |
| `risk` | Yes | `normal` or `high_risk` |
| `risk_reason` | Conditional | Non-empty explanation; required for `high_risk` |
| `state` | Yes | `backlog`, `architecture`, `development`, `code_review`, `qa`, `product_owner_decision`, or `complete` |
| `story` | Yes | Non-empty plain-language Story |
| `out_of_scope` | Yes | Array with at least one non-empty boundary |
| `technical_plan` | Yes | Non-empty plan |
| `acceptance_criteria` | Yes | One to four criterion objects |
| `review` | Conditional | Reviewer and status; required at Complete |
| `evidence` | Conditional | Criterion-to-location entries; required at Complete |
| `product_owner_decision` | Conditional | Question, status, and recorded decision details |

Unknown top-level or nested fields are rejected. This catches silent typos such as `statte`.

### 6.2 Nested objects

Each acceptance criterion has:

| Field | Values |
|---|---|
| `description` | Non-empty outcome |
| `verification` | `objective` or `product_judgement` |
| `status` | `unverified`, `passing`, `failing`, or `awaiting_product_owner` |

An objective criterion cannot use `awaiting_product_owner`. Any product-judgement criterion forces
the item's risk to `high_risk`.

The review object contains `reviewer` and one of `pending`, `passed`, or `findings`. At Complete,
the review must exist and have `status: passed`.

Each evidence object contains a 1-based `criterion` index and a non-empty `location`. The schema
checks the types; the semantic validator checks that the index actually exists and that every
objective criterion has evidence at Complete.

The Product Owner decision object contains:

- `question`: required, non-empty;
- `status`: `open` or `recorded`;
- `decision`: required when recorded; and
- `decided_by`: required when recorded.

The `product_owner_decision` state requires this object and forces `risk: high_risk`. A High-risk
item at Complete must carry a recorded decision.

### 6.3 Legal transitions

The semantic tool treats the board as a directed graph:

| Destination | Allowed previous states |
|---|---|
| `backlog` | None for a new transition |
| `architecture` | `backlog`, `development`, `code_review`, `qa`, `product_owner_decision` |
| `development` | `architecture`, `code_review`, `qa`, `product_owner_decision` |
| `code_review` | `development`, `product_owner_decision` |
| `qa` | `code_review`, `product_owner_decision` |
| `product_owner_decision` | `backlog`, `architecture`, `development`, `code_review`, `qa` |
| `complete` | `qa` only |

Remaining in the same state is accepted. The previous state is command-line context, not a JSON
field, because the schema rejects unknown properties and the caller already knows where the item
came from.

### 6.4 Complete JSON example

```json
{
  "id": "EXP-142",
  "title": "Save report filters",
  "risk": "normal",
  "risk_reason": "Uses existing authenticated persistence and synthetic test accounts; no live or unbounded action is required.",
  "state": "complete",
  "story": "A signed-in user can save report choices and select them again later.",
  "out_of_scope": [
    "Sharing filters between users is not part of this work."
  ],
  "technical_plan": "Add user-owned persistence and API operations, update the report page, and run the three named objective checks.",
  "acceptance_criteria": [
    {
      "description": "Saving current choices adds a named filter for the current user.",
      "verification": "objective",
      "status": "passing"
    },
    {
      "description": "Selecting a saved filter applies its choices to the report.",
      "verification": "objective",
      "status": "passing"
    },
    {
      "description": "Users cannot access another user's saved filters.",
      "verification": "objective",
      "status": "passing"
    }
  ],
  "review": {
    "reviewer": "independent-review-context-317",
    "status": "passed"
  },
  "evidence": [
    {
      "criterion": 1,
      "location": "tests/reports/test_saved_filters.py::test_save_report_filter_persists_for_current_user"
    },
    {
      "criterion": 2,
      "location": "tests/reports/test_saved_filters.py::test_apply_saved_report_filter_updates_report_query"
    },
    {
      "criterion": 3,
      "location": "ci/runs/8841"
    }
  ]
}
```

Run shape validation first with a JSON Schema 2020-12 implementation, then the bundled semantic
validator. Neither can prove that evidence is genuine, that the reviewer was independent, or that
the named Product Owner is human.

## 7. Every SDLC skill

Each skill below runs the procedure of the same name in [`procedures/`](../procedures/).
Skills take one free-form argument string. Slash examples below are not command-line interfaces;
there are no skill `--flags`.

### 7.1 `architect`

**Use it for:** investigating a backlog item and creating or revising the Architect packet before
development.

**Input:** an issue identifier, summary, URL, or any free-form planning context.

**Procedure and output:** inspect the current code or product, propose the smallest useful change,
define explicit scope, write one to four verifiable criteria, record the verification approach,
and classify risk. It returns a buildable packet or a concise Product Owner decision request.

**Stops when:** implementation would begin, product behavior must be invented, or a High-risk
decision is missing.

```text
/architect EXP-142 inspect the report UI and prepare a buildable packet
/architect revise EXP-142 after QA found that empty results were unspecified
```

### 7.2 `story-editor`

**Use it for:** polishing the Story after the Architect has written the full packet.

**Input:** the item or packet to edit, plus optional wording concerns.

**Procedure and output:** read the entire packet; rewrite only the Story using short sentences,
named actors, consistent terms, and defined domain vocabulary. Return the polished Story or a
question for the Architect.

**Stops when:** clarity would require changing scope, criteria, risk, plan, or product intent.

```text
/story-editor EXP-142 replace internal API terms in the Story with user-facing language
```

### 7.3 `developer`

**Use it for:** implementing an approved packet and preparing the durable Code Review handoff.

**Input:** a work-item identifier, packet, or pull-request context.

**Procedure and output:** implement only the packet, add practical objective checks, run project
checks, self-review, stage explicit owned paths, commit on a feature branch, and open a pull request
where the tracker uses one. Record changes, evidence, and every verification gap.

**Stops when:** scope expands, an unplanned design/product choice appears, an unapproved dependency
or High-risk action is needed, an owned file contains unrelated edits, or the next action would
commit to the default branch or merge.

```text
/developer EXP-142 implement the approved packet and open its review handoff
```

### 7.4 `code-reviewer`

**Use it for:** advisory packet-conformance review during development, or as the preloaded procedure
inside an independently launched Code Reviewer agent.

**Input:** issue packet plus the diff, branch, or pull request to review.

**Procedure and output:** read the packet, change, and project rules; use read/search and existing
checks only; report approval or actionable findings. Blocking findings name a concrete failure or
violated rule. Design questions return to Architecture & Design; missing Product Owner decisions go
to Product Owner Review.

**Important independence rule:** direct invocation in the builder's context is a self-check and
does not clear the stage. Launch the generated reviewer in a separate context for the stage gate.

```text
/code-reviewer EXP-142 check the current diff against its packet
```

For High-risk work, the same reviewer checks every risk condition explicitly, accepts no
unverified claim on trust, and records whether a different model/provider was available. A
different provider is useful where possible; a separate context is mandatory.

### 7.5 `qa`

**Use it for:** verifying a reviewed item against its acceptance criteria and deciding whether it
can complete.

**Input:** issue, pull request, review result, and change under test.

**Procedure and output:** run every promised objective check, inspect actual results, use browser
automation for objective UI behavior when available, and store durable evidence per criterion.
Return Complete, a reproducible failure to Development, a design gap to Architecture & Design, or
an exact judgement request to the Product Owner.

**Stops when:** any criterion lacks evidence, review findings remain unresolved, or subjective
judgement is required.

```text
/qa EXP-142 verify PR 317 and link evidence for each criterion
```

### 7.6 `re-explain`

**Use it for:** explicitly requesting a plain-language rewrite of the immediately previous
response. It is user-only and cannot be selected by the model on its own.

**Input:** optional detail level `low`, `medium`, or `high`; any remaining text says what did not
land. Default is `medium`.

| Level | Output |
|---|---|
| `low` | One to three sentences |
| `medium` | Short paragraph or a few bullets |
| `high` | Fuller walkthrough, with an example or sequence where useful |

```text
/re-explain low what makes a step High-risk
/re-explain high the difference between QA evidence and an acceptance criterion
```

The skill actually rephrases. It does not apologize, announce simplification, or repeat the same
jargon more slowly.

### 7.7 `create-agent`

**Use it for:** creating or regenerating one Claude Code role agent in `.claude/agents/`.

**Free-form inputs:**

| Input | Values | Default |
|---|---|---|
| role | `architect`, `developer`, `code-reviewer`, `qa`, `story-editor` | Required; do not guess |
| stack | `python`, `generic` | `generic` |
| brain | yes/no | no |
| project context | Domain, constraints, test approach | Empty |
| model | `inherit`, `opus`, `sonnet`, `haiku`, full model ID, or none | Project's recorded default, otherwise ask |

```text
/create-agent architect
/create-agent code-reviewer python brain yes model opus
/create-agent qa python "FastAPI service; PostgreSQL; p95 under 200 ms" model inherit
```

The arguments remain positional and loose; they are not flags. The skill rejects unknown roles.
`high-risk-reviewer` is intentionally invalid because High-risk work uses `code-reviewer` at
greater depth.

The skill checks whether the optional Python and brain components exist, reads the matching
template, resolves the model, calls the deterministic renderer, and writes exactly one agent.
Existing agents are diffed and require confirmation before overwrite. In a headless session that
cannot write `.claude/`, it renders elsewhere and tells the user to move the file.

`model: inherit` explicitly matches the parent conversation. Omitting the `model:` line delegates
to Claude's subagent-model setting; these are not equivalent.

### 7.8 `init-foundry`

**Use it for:** one-time, interactive adoption of Foundry in a consuming project.

**Input:** optional free-form project notes. It otherwise infers what it can from `CLAUDE.md`,
`pyproject.toml`, dependency files, existing agents, and an existing brain.

**Procedure:** detect installed components, ask only relevant questions, invoke `init-standards`
for Python, invoke `init-brain` when requested, invoke `create-agent` once per role, and merge a
single `## Foundry Configuration` block into `CLAUDE.md`. It mentions `init-tracker` but never runs
it automatically because tracker setup mutates a live board.

```text
/init-foundry FastAPI expense service; PostgreSQL; browser checks use Playwright
```

Rerunning is safe in the sense that it re-asks and does not silently overwrite an agent. The final
report must distinguish every action that ran from every skipped or unavailable component.

### 7.9 `init-tracker`

**Use it for:** explicitly creating or reconciling a GitHub Projects board against the SDLC mapping.
It is user-only because it writes external state.

**Input:** GitHub project number or URL. If omitted, it lists the current user's projects and asks
when more than one is available.

**Prerequisite:** authenticated `gh` with project scope.

**Procedure:** read the board, show a classified diff, request approval, create missing fields one
at a time, install the work-item issue form if absent, and merge the board-to-contract mapping into
the project's `CLAUDE.md`.

```text
/init-tracker 12
/init-tracker https://github.com/users/example/projects/12
```

Target fields:

- `Stage`: Backlog, Architecture & Design, Development, Code Review, QA, Product Owner Review,
  Complete;
- optional `Risk`: Normal, High-risk.

The skill uses these `gh` operations:

```bash
gh auth status
gh project list --owner @me
gh project create --owner @me --title "Expense application delivery"
gh project field-list 12 --owner @me --format json
gh project field-create 12 --owner @me --name "Stage" --data-type SINGLE_SELECT \
  --single-select-options "Backlog,Architecture & Design,Development,Code Review,QA,Product Owner Review,Complete"
gh project field-create 12 --owner @me --name "Risk" --data-type SINGLE_SELECT \
  --single-select-options "Normal,High-risk"
```

Here `12` is the GitHub Project number, `--owner @me` selects the authenticated user's projects,
`--format json` supplies a machine-readable field inventory, `--data-type SINGLE_SELECT` creates a
single-choice field, and `--single-select-options` supplies its comma-separated values. The skill
confirms each field before running its create command.

The skill does not move items, configure automation, or delete populated fields. The `gh` CLI
cannot edit an existing single-select field's options, so that repair may require the web UI or a
deliberate GraphQL operation. Extra board columns are informational, not automatically errors, as
long as the mapping is recorded.

### 7.10 `foundry-doctor`

**Use it for:** read-only diagnosis after adoption, troubleshooting, or an upgrade.

**Input:** optional area: `declarations`, `agents`, `gate`, `brain`, `tracker`, or `scopes`.
With no area it checks all six.

```text
/foundry-doctor
/foundry-doctor agents
/foundry-doctor tracker
```

| Area | Checks |
|---|---|
| declarations | Duplicate/missing Foundry, Python, or brain blocks; named paths; brain schema |
| agents | Frontmatter, role restriction, valid preloads, model visibility, unresolved markers, dead paths |
| gate | Command availability, strict pyright, tracked lockfile check, coverage-floor agreement |
| brain | Declared directories, local ignore rule, proposal configuration |
| tracker | Exact contract vocabulary and the two-valued Risk field |
| scopes | Multi-stack audit boundaries, reasons, existing paths, and uncovered source paths |

The doctor never repairs or runs the test suite. It reports Error, Warning, or Note findings with a
recommended owning skill. A clean result proves only that these checks passed.

## 8. Generated role-agent templates

[`create-agent`](../skills/create-agent/SKILL.md) fills one of five templates. Every rendered agent
has a `name`, `description`, declared tools, `disallowedTools: Skill`, and a `skills:` preload list.
The role skill is injected at startup; denying the Skill tool prevents the agent from invoking
another role ad hoc.

| Template | Tools | Always preloaded | Python addition | Brain additions |
|---|---|---|---|---|
| [`architect-agent.md.jinja2`](../skills/create-agent/templates/architect-agent.md.jinja2) | Read, Bash, Write, AskUserQuestion | `foundry-sdlc:architect` | `foundry-python:architect-feature` | `foundry-brain:query-brain`, `foundry-brain:brain-dump` |
| [`developer-agent.md.jinja2`](../skills/create-agent/templates/developer-agent.md.jinja2) | Read, Bash, Edit, Write, AskUserQuestion | `foundry-sdlc:developer` | `foundry-python:review-python` | `foundry-brain:query-brain`, `foundry-brain:brain-dump` |
| [`code-reviewer-agent.md.jinja2`](../skills/create-agent/templates/code-reviewer-agent.md.jinja2) | Read, Bash | `foundry-sdlc:code-reviewer` | `foundry-python:rubric-audit`, `foundry-python:review-python` | `foundry-brain:query-brain`, `foundry-brain:brain-dump` |
| [`qa-agent.md.jinja2`](../skills/create-agent/templates/qa-agent.md.jinja2) | Read, Bash | `foundry-sdlc:qa` | Python testing guidance is rendered; no extra Python skill | `foundry-brain:query-brain`, `foundry-brain:brain-dump` |
| [`story-editor-agent.md.jinja2`](../skills/create-agent/templates/story-editor-agent.md.jinja2) | Read, Bash, Edit | `foundry-sdlc:story-editor` | Python vocabulary guidance is rendered; no extra Python skill | `foundry-brain:query-brain`, `foundry-brain:brain-dump` |

The templates conditionally add:

- an explicit `model:` line;
- Python standards or testing guidance;
- brain query/capture guidance;
- project context; and
- adjusted workflow numbering for the enabled sections.

All five inline their portable role card, explain how preloaded instructions reach the agent, state
their stop/escalation boundary, and contain no plugin-root path. `Grep` and `Glob` are absent because
Claude Code 2.1.x does not expose them as tools; agents search through Bash commands.

## 9. Executable tools and scripts

Both SDLC scripts are standard-library Python. This is deliberate: deterministic rendering and
semantic checking must work without installing a Python package or depending on an agent runtime.

### 9.1 Agent renderer

Path: [`skills/create-agent/scripts/render_agent.py`](../skills/create-agent/scripts/render_agent.py)

Purpose: deterministically render one role-agent template. It is a deliberately small template
engine, not Jinja2.

```text
python3 sdlc/skills/create-agent/scripts/render_agent.py [options] TEMPLATE
```

| Parameter | Required | Meaning |
|---|---:|---|
| `TEMPLATE` | Yes | Input `.md.jinja2` path |
| `--var NAME=VALUE` | No, repeatable | Add/override one variable; case-insensitive `true` and `false` become booleans, other values remain strings |
| `--json JSON_OBJECT` | No | Load variables from one JSON object |
| `--out PATH` | No | Write rendered text to a file instead of standard output |
| `-h`, `--help` | No | Print usage |

When both `--json` and `--var` define the same name, the later `--var` processing overrides the JSON
value. The six template variables are:

| Variable | Type and example | Effect |
|---|---|---|
| `role_name` | string, `code-reviewer` | Agent slug and skill-specific identity |
| `role_display_name` | string, `Code Reviewer` | Human-readable title and description |
| `has_python_standards` | boolean | Includes Python guidance and role-appropriate preloads |
| `has_brain_integration` | boolean | Includes `query-brain` and `brain-dump` integration |
| `project_context` | string | Includes a project-context section when non-empty |
| `model` | string | Adds `model:` when non-empty; omit with `""` |

The renderer supports only:

```text
{{ variable }}
{% if variable %}...{% endif %}
{% if variable %}...{% else %}...{% endif %}
```

Conditions may use one variable, `not`, or two variables joined by one `and` or `or`. Blocks may
nest. Undefined variables, unknown directives, duplicate `else`, unsupported expressions, and
unbalanced blocks fail loudly. Runs of three or more newlines are normalized to two.

Example to standard output:

```bash
python3 sdlc/skills/create-agent/scripts/render_agent.py \
  sdlc/skills/create-agent/templates/qa-agent.md.jinja2 \
  --json '{"role_name":"qa","role_display_name":"QA","has_python_standards":true,"has_brain_integration":false,"project_context":"FastAPI and PostgreSQL","model":"inherit"}'
```

Example writing a file:

```bash
python3 sdlc/skills/create-agent/scripts/render_agent.py \
  sdlc/skills/create-agent/templates/architect-agent.md.jinja2 \
  --var role_name=architect \
  --var 'role_display_name=Architect' \
  --var has_python_standards=true \
  --var has_brain_integration=true \
  --var 'project_context=Expense reporting service' \
  --var model=opus \
  --out /tmp/architect.md
```

Exit status is `0` on success, `1` for a template defect, and `2` for an input/output file error.
Argument-parser errors also stop without rendering. `create-agent` is the normal interface; direct
renderer use is mainly for development, verification, or another runtime's adapter.

### 9.2 Semantic task-contract validator

Path: [`tools/validate_task_contract.py`](../tools/validate_task_contract.py)

Purpose: check cross-field policy and state transitions that JSON Schema does not express cleanly.
Run schema/shape validation first.

```text
python3 sdlc/tools/validate_task_contract.py [--previous-state STATE] CONTRACT [CONTRACT ...]
```

| Parameter | Required | Meaning |
|---|---:|---|
| `CONTRACT` | Yes, repeatable | One or more JSON file paths; use `-` to read one contract from standard input |
| `--previous-state STATE` | No | Check whether each contract's current state may follow this state |
| `-h`, `--help` | No | Print usage |

The validator reports:

1. evidence indexes outside the 1-based acceptance-criteria range;
2. objective criteria at Complete with no evidence;
3. a product-judgement criterion still awaiting the Product Owner at Complete;
4. a High-risk or product-judgement item at Complete without a recorded decision;
5. an open decision while the item has moved beyond its decision gate; and
6. an illegal transition when `--previous-state` is supplied.

Examples:

```bash
python3 sdlc/tools/validate_task_contract.py .sdlc/tasks/EXP-142.json
python3 sdlc/tools/validate_task_contract.py .sdlc/tasks/EXP-142.json --previous-state qa
python3 sdlc/tools/validate_task_contract.py .sdlc/tasks/EXP-142.json .sdlc/tasks/EXP-143.json
printf '%s\n' '{"state":"complete"}' | python3 sdlc/tools/validate_task_contract.py -
```

The last example is intentionally insufficient as a full contract: this script checks semantics,
not shape, so the schema must run first.

Exit codes:

| Code | Meaning |
|---:|---|
| `0` | Every supplied contract passed semantic checks |
| `1` | At least one semantic violation |
| `2` | Usage, file-read, or JSON parse error |

### 9.3 Schema and repository-level validation

The schema itself is an executable contract for any JSON Schema 2020-12 validator. Foundry's root
The Foundry repository's `scripts/validate_repo.py` compiles it with `jsonschema`, validates
the example in `task-contract.md`, then runs the semantic checker on that example. It also renders
all five templates across Python/generic, brain/no-brain, and model/no-model combinations; rejects
surviving template markers and dead plugin paths; checks links, manifests, frontmatter, commit
scope, and other cross-pillar invariants.

For repository development, run:

```bash
python3 scripts/validate_repo.py
claude plugin validate . --strict
```

The first is Foundry's deterministic structural gate. The second is the Claude plugin platform's
strict manifest validation.

## 10. Every SDLC document and artifact

### 10.1 Pillar entry and governance

| File | Definition and when to use it |
|---|---|
| [`README.md`](../README.md) | Entry point and shortest adoption guide. Defines the flow, recommended reading order, small-board principle, ordinary versus pinned setup, and when extensions matter. |
| [`RULES.md`](../RULES.md) | Authoritative numbered SDLC constraints: role ownership, packet requirements, explicit-path commit discipline, High-risk handling, knowledge ownership, skill invocation, consolidation history, and precedence. Skills and agents must not violate it. |
| [`CONTEXT.md.example`](../CONTEXT.md.example) | Optional project vocabulary template. Copy it to the adopting project only when domain terms are not obvious. Keep definitions short and current; durable decisions belong in the brain when enabled. |

### 10.2 Core process documents

| File | Definition and key contract |
|---|---|
| [`agentic-flow.md`](sdlc/agentic-flow.md) | Owns the seven visible board states, stage owners and exits, Normal/High-risk classification, recoverability, Product Owner routing, durable handoffs, and role boundaries. Start here. |
| [`work-items.md`](sdlc/work-items.md) | Owns the Architect packet: Story, one-to-four criteria, out-of-scope boundary, technical plan/verification, and risk/decisions. Explains why intake stays short and why Story editing cannot alter scope. |
| [`plain-language.md`](../plain-language.md) | Owns wording of the Story only. Requires named actors, one idea per sentence, consistent terms, common words, and behavior before implementation detail. It does not simplify technical engineering material. |
| [`quality-and-risk.md`](sdlc/quality-and-risk.md) | Owns Development self-check, fresh-context Code Review, deeper High-risk review, QA evidence, completion conditions, and Product Owner gates. It explicitly rejects completing on a disclaimer or certifying subjective outcomes. |

### 10.3 Optional extensions and adapters

| File | Definition and key contract |
|---|---|
| [`extensions.md`](sdlc/extensions.md) | Index of optional tracker, machine-contract, knowledge, mount, and runtime extensions. An extension may add implementation detail but not a core board stage or routine Product Owner gate. |
| [`tracker-adapter.md`](sdlc/tracker-adapter.md) | Maps the core stages to Kanban and GitHub Projects. Keeps the issue as the rich record, defines Stage and the two-valued Risk field, supports local JSON tracking, and warns against completing on PR merge alone. |
| [`task-contract.md`](sdlc/task-contract.md) | Human reference for the optional machine contract: field-to-policy mapping, state movement, two-phase validation, semantic tool use, and a valid example. |
| [`task-contract.schema.json`](sdlc/task-contract.schema.json) | JSON Schema 2020-12 shape contract. Defines fields, enums, nested objects, one-to-four criteria, conditional High-risk/decision/completion requirements, and rejects unknown properties. |
| [`knowledge-capture.md`](sdlc/knowledge-capture.md) | Trust boundary for optional durable knowledge. Raw material is untrusted; claims retain basis and current/history status; consequential conflicts become decision requests. Storage belongs to the brain pillar. |
| [`mount-contract.md`](sdlc/mount-contract.md) | Rules for composing or pinning shared repositories: record mount locations and overrides, choose submodule versus intentional fork, avoid fixed paths, and copy runtime assets across discovery boundaries when needed. |

### 10.4 Portable role cards

The cards are intentionally small and tool-agnostic. They are the source of truth for each role's
inlined template section.

| File | Definition |
|---|---|
| [`agent-roles/architect.md`](sdlc/agent-roles/architect.md) | Inspect first; produce the smallest buildable packet; escalate missing product, live-effect, sensitive-access, cost, security, or recovery decisions. |
| [`agent-roles/story-editor.md`](sdlc/agent-roles/story-editor.md) | Make the Story readable while preserving scope, criteria, decisions, and plan; flag meaning-changing ambiguity. |
| [`agent-roles/developer.md`](sdlc/agent-roles/developer.md) | Implement the approved packet and objective checks; never expand scope, weaken tests, or make Product Owner decisions. |
| [`agent-roles/code-reviewer.md`](sdlc/agent-roles/code-reviewer.md) | Independently compare the change to packet and project rules; block concrete failures, not preferences; never certify subjective judgement. |
| [`agent-roles/qa.md`](sdlc/agent-roles/qa.md) | Execute and inspect objective checks, store evidence durably, return reproducible failures, and route subjective criteria to the Product Owner. |

### 10.5 Skills, templates, scripts, and intake artifact

| Artifact | Definition |
|---|---|
| [`skills/*/SKILL.md`](../skills/) | Ten Claude Code adapter files, one per procedure documented in section 7. Each holds frontmatter (discovery name and description; `init-tracker` and `re-explain` are user-only) and one line pointing at its procedure. |
| [`procedures/`](../procedures/) and [`PROCEDURES.md`](../PROCEDURES.md) | The ten procedures, the steps each skill follows, and the index that lists them for a runtime with no skill loader. |
| [`skills/create-agent/templates/`](../skills/create-agent/templates/) | Five conditional role-agent sources documented in section 8. They inline role cards and conditionally compose Python, brain, context, and model sections. |
| [`render_agent.py`](../skills/create-agent/scripts/render_agent.py) | Deterministic, standard-library template renderer documented in section 9.1. |
| [`validate_task_contract.py`](../tools/validate_task_contract.py) | Portable semantic and transition validator documented in section 9.2. |
| [Work item Issue Form](../templates/work-item.yml) | Short intake form asking only what should change and optional evidence/context. The Architect, not the submitter, creates the delivery packet. |

Compiled `__pycache__/*.pyc` files may appear after running the scripts locally. They are runtime
cache output, not SDLC source, documentation, or an interface to call.

## 11. Tracker operation and durable handoffs

Use these exact conceptual mappings even when a board chooses different display names:

| Board label | Contract value | Exit evidence |
|---|---|---|
| Backlog | `backlog` | Item worth exploring |
| Architecture & Design | `architecture` | Full packet; no unresolved blocking decision |
| Development | `development` | Change, checks, self-check, durable handoff |
| Code Review | `code_review` | Independent approval or findings returned |
| QA | `qa` | Evidence for every criterion |
| Product Owner Review | `product_owner_decision` | Specific decision and authority recorded |
| Complete | `complete` | All completion conditions met |

Do not create a Story Editor column; it is part of Architecture & Design. Do not create a field for
every packet line. Record the packet in the issue, code review in the pull request, CI in its native
system, and criterion evidence where later readers can open it.

A chat transcript alone is never the handoff. Good durable locations include:

- issue body or issue comments for the packet and Product Owner decision;
- pull-request description or review for Development and Code Review;
- CI run, named test, screenshot, video, query result, or browser artifact for QA; and
- one `.sdlc/tasks/<id>.json` file when an orchestrator needs machine state.

## 12. Routing failures without role confusion

| Discovery | Route | Reason |
|---|---|---|
| Story wording is ambiguous but scope is settled | Architect | Story Editor flags; it does not decide meaning |
| Packet lacks scope, verification, or a technical choice | Architecture & Design | Development requires a buildable packet |
| Implementation fails an objective criterion | Development | Developer can correct code/tests |
| Change adds behavior outside the packet | Architecture & Design | Scope must be revised explicitly |
| Reviewer finds a concrete packet or project-rule violation | Development | Actionable implementation finding |
| Reviewer prefers another valid design | Suggestion only | Preference is not blocking |
| QA finds a reproducible failure | Development | Failure is objective, not a Product Owner escalation |
| QA finds the verification approach cannot prove the criterion | Architecture & Design | Packet/test strategy gap |
| Criterion asks whether wording is clear or a flow feels trustworthy | Product Owner Review | Subjective product judgement is High-risk |
| Agent needs an unapproved dependency or material security/cost trade-off | Product Owner Review | Missing product authority |
| Agent needs unbounded production access or an irreversible live action | Product Owner Review | Missing bound, recovery, or explicit approval |

## 13. Operating checklist

### Before the first item

- Read `agentic-flow.md`, `work-items.md`, and `quality-and-risk.md`.
- Run `init-foundry` or record the portable mount and project overrides.
- Generate only the roles the project needs.
- Record stack, project context, integrations, and agent-model decisions in `CLAUDE.md`.
- Configure a small board or choose local task-contract files.
- Run `foundry-doctor` after setup.

### For every item

- Start with a short intake.
- Have the Architect inspect reality and write the full packet.
- Let the Story Editor polish only after the packet exists.
- Resolve Product Owner decisions before the blocked action.
- Keep Development on a feature branch and stage explicit owned paths.
- Run Code Review in a fresh context.
- Store QA evidence per criterion.
- Complete only when every condition is met.

### When evolving the SDLC pillar

- Put this plugin's rules in its own `RULES.md`, not in the shared `PRECEDENCE.md` that arbitrates
  between plugins.
- Prefer clarifying an existing rule over adding a parallel one.
- Keep role card and template role text synchronized in the same change.
- Preserve the pinned `qa` stage name.
- Update task-contract prose, schema, examples, and semantic checks together when their shared rule
  changes.
- Keep portable documents free of runtime-specific install paths.
- Keep executable scripts standard-library only.
- Validate repository structure and the plugin manifest before pushing.

## 14. Recommended reading order

For a new operator:

1. [Agentic flow](sdlc/agentic-flow.md)
2. [Work items](sdlc/work-items.md)
3. [Quality and risk](sdlc/quality-and-risk.md)
4. The card for the role being performed under [`agent-roles/`](sdlc/agent-roles/)
5. [Plain language](../plain-language.md) when editing a Story
6. [Tracker adapter](sdlc/tracker-adapter.md) when configuring a board
7. [Task contract](sdlc/task-contract.md) only when software needs to consume state
8. [Ownership boundaries between the three plugins](../PRECEDENCE.md) when composing them; the Foundry repository's `FOUNDRY.md` holds the wider integration record, which does not ship

The practical default is intentionally small: one Normal item, one packet, one feature branch, one
independent review, and evidence for every criterion. Add extensions only after a real project need
appears.
