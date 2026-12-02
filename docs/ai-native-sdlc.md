# Plan — foundry-flow, the playbook as a plugin

**Status:** draft for review. Written 2026-11-14; decisions of 2026-11-15 folded in. Nothing here is
built.
**Scope:** a new plugin, `plugins/foundry-flow/`, that carries out Anthropic's *AI-Native SDLC
Playbook* (2026-08-21) and copies what `foundry-sdlc` does well. `foundry-sdlc` stays: a project
chooses one of the two.
**Corrected 2026-11-15:** the 2026-11-14 draft said `foundry-sdlc` "is frozen once this plugin is
proven on a real project, then retired — the same path `brain-kernel` took", and named the plugin
`foundry-ai-native-sdlc`. Brinn decided to keep `foundry-sdlc` as a second choice and to name the
new plugin `foundry-flow`.
**Built after:** [foundry-reorganization.md](foundry-reorganization.md), which sets the layout this
plugin starts in: procedures outside the skills, `<NAME>-RULES.md` extension files with locked
rules, shared copies, and `foundry-productivity` for the writing tools.
**Companion:** the build is the staged run in [flow-run/](flow-run/AGENTS.md), shaped like
[reorganization-run/](reorganization-run/AGENTS.md). This file is the argument.
**Changed 2026-11-15:** this line said the run would be "written once that run has merged". The
reorganization merged on 2026-11-15, and the run was drafted the same day.

**Sources.** The playbook PDF is at [AI-Native-SDLC-Playbook.pdf](AI-Native-SDLC-Playbook.pdf);
page numbers below refer to it. The web article carries the same six stages; the PDF adds the
templates, the hook and eval examples, the managed-settings example, the dependency graph between
plays, and a leading and lagging measure for every play. The web article mentions recurring
security scans in Maintain; the PDF does not. Where they differ, this plan follows the PDF.

---

## Why a new plugin rather than changing foundry-sdlc

`foundry-sdlc` and the playbook disagree on the shape of the flow, not on details:

| | foundry-sdlc | The playbook |
|---|---|---|
| Stages | Backlog → Architecture & Design → Development → Code Review → QA → Complete | 01 Plan → 02 Design → 03 Build → 04 Test → 05 Deploy → 06 Maintain, as a loop |
| What moves work | A role hands an issue packet to the next role | A stage commits a file; the commit starts the next stage (p.8) |
| Where review sits | Its own stage, before QA | Inside Deploy, on the pull request, after Test (p.36–39) |
| After completion | Nothing | Maintain watches production and writes the next `intent.md` (p.47–51) |
| Release | Not covered | Development deploys freely; production needs a named release authorization, enforced by a hook (p.45) |
| Guardrails | Stated in words in each role card | Hooks that block or allow in code: "The skill makes violations rare and the hook makes them close to impossible" (p.26) |

Rewriting `foundry-sdlc` to the playbook would change every stage name, every handoff, and the
task-contract schema at once. A new plugin keeps both shapes available: `foundry-sdlc` for a team
that hands work between roles, `foundry-flow` for one that moves work by committed stage files. A
project uses one, never both; `shared/PRECEDENCE.md` says so.

The REO Automations Tracker board in monday.com already uses the playbook's six stages (plus a
`0 - Triage`), so the consuming project that will prove this plugin already works this way.

---

## What the plugin is built from

### From the playbook — the structure

1. **One file per stage, committed, and read by the next stage.** `intent.md` → `spec.md` →
   `plan.md` → the diff and its tests → the pull request with its review findings → the incident
   record (p.7–8). The chain of commits is the audit trail: who asked for what, what the agent
   produced, and who approved it.
2. **A person approves between stages**, and the approval is recorded as a merge or a closing
   review, not said in chat (p.13).
3. **Guardrails as hooks, not as instructions.** Protected paths, formatter and linter after edits,
   credentials kept out of the diff, test files locked during a bug fix, `plan.md` kept in step with
   the change, and a production gate (p.20, 27, 32, 40–41).
4. **A checking subagent in a fresh context** before a session reports done — "the verdict is not
   colored by the assumptions that produced the code" (p.29, 31).
5. **A `REVIEW.md`** at the repository root that tells the pull-request reviewer which passes to
   run (bugs, security, compliance with `spec.md` and `plan.md`), what "Important" means, and how
   many minor findings to report (p.38–39).
6. **Evals for the agent's own configuration.** Twenty to fifty real tasks, run whenever
   `CLAUDE.md`, a skill or a hook changes, with a pass rate enforced as a merge check (p.34–35).
7. **Maintain closes the loop.** A deterministic monitor with 1σ / 2σ / 3σ bands: log, diagnose
   read-only, or propose a fix through the normal review gate — and every finding re-enters as an
   `intent.md` (p.48–51).
8. **An adoption order.** The playbook's dependency graph (p.9) says which plays need which:
   capture intent, `CLAUDE.md`, plan mode, the feedback loop and hooks have no prerequisites; skills
   need `CLAUDE.md`; design needs skills and intent; CI/CD needs hooks and pull-request review.
   The plugin's setup follows that order.

### From foundry-sdlc — what fills the playbook's gaps

The playbook leaves several things to "the organization". `foundry-sdlc` has already decided them:

| The playbook's gap | What foundry-sdlc supplies | foundry-sdlc source |
|---|---|---|
| No template for `spec.md`, only the prompt that writes it (p.16) | The Architect's packet: Story, one to four acceptance criteria each with how it will be verified, out of scope, technical plan, risk and decisions | `docs/sdlc/work-items.md` |
| "Higher risk" is never defined (p.16, 20) | The Normal / High-risk test: a live effect outside a recorded, bounded procedure; sensitive access; a trade-off with no recorded answer; no credible recovery path — and the three questions to ask in order | `docs/sdlc/agentic-flow.md` |
| No rule for when a criterion cannot be checked mechanically | A criterion is either **objective** (a repeatable check proves it) or **product judgement**, which the agent never certifies and routes to the product owner | `docs/sdlc/work-items.md` |
| No rule for an agent that hits an undecided question | A decision request: the proposed action, its effect, the safeguards, the exact decision needed — then stop. "A decision request is not a delivery item" | `RULES.md` section 3, `docs/sdlc/knowledge-capture.md` |
| `intent.md` is for a product owner who is not an engineer, but nothing says how to write for one | The plain-language standard and the Story Editor pass | `plain-language.md`, `story-editor` skill |
| No commit hygiene | Stage by explicit path, never `git add -A`; a human's unrelated work in the same folder is never swept into a commit | `RULES.md` section 2 |
| Independence of review stated once (p.39) | "Independence is a property of the context, not the skill" — a review run inside the building session is a self-check and must say so | `RULES.md` section 3 |
| Per-project agents | `create-agent` and its renderer: role templates filled with the project's stack, standards and context | `skills/create-agent/` |
| Lessons file (p.52) | Knowledge capture belongs to `foundry-brain` — capture, curate, query back | `RULES.md` section 4 |

### From reo's ICM workspaces — how a feature moves through the stages

`reo-claude-automations/BPO Reports/bpo-run/` runs one BPO through nine numbered stages. A router
`CLAUDE.md` names the run order and the rules that bind every stage; each
`stages/NN_name/CONTEXT.md` has **Inputs** (exactly what to read, and what not to load),
**Process**, **Outputs** (into `<run>/NN_name/output/`) and **Human check**; a run stops after each
stage and waits for its person; decisions go into the run's `RUN.md`, not chat; and a status
script finds where a run stands by which outputs exist. `manual-run/` does the same for manuals.

The playbook has the same shape: a stage reads one file, does one job, writes one file, and a
person approves before the next stage starts. So the plugin installs the playbook into a project
as an ICM workspace:

**Changed 2026-11-15, in the flow run's stage 02:** the `stages/` folder in the drawing below is not
copied into a project. The stage contracts are read from the plugin, so a plugin update fixes them;
a project that wants a different one puts its own copy there, and that copy wins. A `00_verify`
stage now comes before `01_plan`. See `flow-run/RUN.md`, *Stage 02 decisions*.

```
<project>/
    CLAUDE.md                 ← the project's; gains a "## Verifying your work" section (p.33)
    REVIEW.md                 ← review passes for the pull-request reviewer (p.38–39)
    .claude/
        settings.json         ← the team hooks (p.40–41)
        agents/               ← project copies of the role agents, when the project customizes them
    feature-run/
        CLAUDE.md             ← the router: run order, rules every stage obeys, how to resume
        stages/
            01_plan/CONTEXT.md
            02_design/CONTEXT.md
            03_build/CONTEXT.md
            04_test/CONTEXT.md
            05_deploy/CONTEXT.md
            06_maintain/CONTEXT.md
        runs/
            2026-11-20-payday-list/
                RUN.md        ← tracker link, risk, the people who approve, decisions made
                01_plan/intent.md
                02_design/spec.md
                03_build/plan.md
                04_test/evidence.md
                05_deploy/review.md
```

### From dts7x-tooling — what a staged pipeline learned in use

`dts7x-tooling` runs its issues through six numbered stages with gates, and has done so on real work
since 2026-10-23. Read on 2026-11-14; adopted 2026-11-15. Paths are in that repository.

| What it does | What foundry-flow takes | dts7x source |
|---|---|---|
| A fresh writer drafts anything the person reads; a lint script catches what a script can see; a cold checker that reads only the text lists Must fix and Could fix; one fix round | Every file a product owner approves goes through `foundry-productivity`'s writer and checker, a declared dependency, so it is always installed (corrected 2026-11-15, in stage 01: this said "or the plugin's own shared copy when that plugin is absent"). This replaces the Story Editor pass | `_shared/procedures/tooling-digest-summary.md` |
| The person approves a few named things; every other step runs on without asking | The stage table below lists every point where a person could approve; open question 7 decides which of them each tier keeps, so a small change does not stop between every pair of stages | `issues/CONTEXT.md`, *Tiers* |
| Each gate is a recorded fact a script checks, never an opinion | Approval is a recorded line in `RUN.md`; a script reads it. This settles open question 4 | `issues/CONTEXT.md`; `scripts/check_evidence.py` |
| Tiers S, M, L set how much process a piece of work gets, from an ordered rubric | Tiers beside Normal / High-risk: plan review and code review scale with the tier | `issues/references/triage-rubric.md` |
| Each finding says how it is known: observed, reproduced, or reasoned. Only a shown finding blocks | `verifier` and `reviewer` mark findings this way | `issues/stages/05_test/CONTEXT.md` |
| The test is committed alone, then the fix; the gate runs the test on both commits | `developer` builds test first; `lock-tests` follows dts7x's working hook, which asks rather than blocks | `issues/stages/04_build/CONTEXT.md`; `scripts/issue_test_guard_hook.py` |
| A table of the person's settled rulings, quoted word for word; a scored rubric decides a choice when its lead is clear, else asks | A project's `FLOW-RULES.md` holds its settled rulings; the choice rubric sits beside the decision request | `issues/references/standing-rulings.md`, `choice-rubric.md` |
| Stage contracts with *Gate* and *On stop* headings, checked by a test | Each stage `CONTEXT.md` has Inputs, Process, Outputs, Gate, Human check, On stop | `issues/stages/*/CONTEXT.md` |

Left out as specific to that project: its Kanbn board, the messages to ICM, parallel build waves,
worktrees, and its release-notes pin.

This answers the playbook's open question of where `intent.md` lives ("an intent/ folder in the
product repo" for a single product, p.12): one folder per feature, holding every stage's file, so
each stage can read everything earlier without searching. The stage contracts (`CONTEXT.md`) ship
in the plugin and are read from it; a project copies one only to replace it. The run folders belong
to the project. (Corrected 2026-11-15, in stage 02: this said the contracts "ship in the plugin as
templates and are copied in by the setup skill"; Brinn chose to read them from the plugin, so a
plugin update fixes them. See `flow-run/RUN.md`, *Stage 02 decisions*.)

---

## The stages, as the plugin runs them

**Changed 2026-11-15, in the flow run's stage 02:** a stage 00, Verify, now runs before Plan: an
agent reproduces a bug or shows a feature absent and checks for conflicts, and its verdict sends the
run on, closes it, parks it, or asks. The table below starts at Plan, as written. See
`flow-run/RUN.md`, *Stage 02 decisions*.

Each row is one stage. "Who approves" uses the playbook's roles; a small team maps several roles
to one person (in reo: Vicki is product owner and release manager; Brinn is engineer and code
owner).

| Stage | Agent | Reads | Writes | Who approves, and how it is recorded | Hooks active |
|---|---|---|---|---|---|
| **01 Plan** | `intent-writer` — asks the analyst's questions: scope, users, constraints, what success looks like (p.12) | The originator's words; a tracker item if there is one | `intent.md`: Problem, Proposed outcome, Affected users and systems, Constraints, Open questions (p.13) — in plain language | Product owner corrects and accepts; recorded as a merge, or the run closed | — |
| **02 Design** | `designer` — the playbook's design pass plus foundry-sdlc's Architect; applies the project's policy skills (p.15–16) | `intent.md`; project skills; the code | `spec.md`: Story, acceptance criteria with verification, out of scope, design, risk classification, areas of concern | Product owner decides it moves to Build; a technical lead also signs High-risk items (p.16) | — |
| **03 Build** | `developer` — plan mode first; nothing is implemented without an accepted plan (p.19–20) | `intent.md`, `spec.md` | `plan.md`: Files that change, Order of work, Risks, Proof (p.20); then the change and its tests | Engineer accepts the plan; High-risk plans go to a tech lead or architect (p.20) | Protected paths; formatter and linter after edits; credentials out of the diff; `plan.md` in step with the change |
| **04 Test** | `verifier` — fresh context, `Read`, `Grep`, `Glob`, `Bash`, `Write` and `Edit`, writing only `evidence.md` and its `RUN.md` row; reports and fixes nothing (p.29) | `spec.md` acceptance criteria, `plan.md` Proof, the change | `evidence.md`: each acceptance criterion with what was run and what was seen; anything that did not match | Build, tests and lint pass (p.33); a product-judgement criterion goes to the product owner | The run's committed test locked during every build (p.32) |
| **05 Deploy** | `reviewer` — fresh context, runs `REVIEW.md`'s passes plus conformance to `spec.md` and `plan.md`; then `releaser` prepares the release | The pull request, `spec.md`, `plan.md`, `REVIEW.md` | `review.md` and the pull-request findings; release notes | Code owner approves the pull request; a named release manager authorizes production (p.38, 41) | Production gate |
| **06 Maintain** | `monitor` — invoked by a deterministic check, never by a person (p.47) | `bands.yaml`, the metric, logs | At 2σ a diagnosis; at 3σ a proposed pull request or a pre-approved runbook; always an `intent.md` for the next loop (p.50) | Service owner triages: fix now, schedule, or dismiss (p.50) | Read-only tools at 2σ |

(Corrected 2026-12-02, at the stage 06 review: the Test row said the `verifier` has "`Bash` and
`Read` only", and that test files are "locked during a bug fix". Brinn chose Write and Edit, limited
to the run's own files, because with `Bash` no tools list stops a write; and a lock in every run,
because nothing in a run records bug or feature. See `flow-run/RUN.md`, *Stage 06 questions*.)

Two foundry-sdlc roles change place:

- **Story Editor** stops being a role and becomes a pass inside `intent-writer` and `designer`:
  every file a product owner reads goes through the writer and checker (dts7x section above)
  before it is offered for approval.
- **QA** merges into `verifier`. foundry-sdlc's QA checks acceptance criteria and collects
  evidence; the playbook's verifier runs the app and reports what it saw. One agent does both,
  in a fresh context, before the pull request is opened.

---

## What ships in the plugin

Following the repository's two tiers — portable documents with no `${CLAUDE_PLUGIN_ROOT}` paths,
and the Claude Code adapter layer that may use it.

**Portable** (`RULES.md`, `procedures/`, `docs/`, `templates/`):

- `RULES.md` — the rules no agent may break: one file per stage; no stage starts without the
  previous file approved; the Normal / High-risk test and the tiers; objective vs
  product-judgement criteria; decision requests; stage by explicit path; review independence. The
  safety rules are marked locked, so a project's `FLOW-RULES.md` can add to them but not replace
  them.
- `procedures/` and `PROCEDURES.md` — every skill's and agent's steps, readable by any agent tool.
- `docs/stages/` — one document per stage: purpose, who does what, the file it writes, the gate.
- `templates/feature-run/` — the router, the six stage `CONTEXT.md` files, `RUN.md`,
  `FLOW-RULES.md`.
- `templates/` — `intent.md`, `spec.md`, `plan.md`, `evidence.md`, `REVIEW.md`, the
  "Verifying your work" section for `CLAUDE.md`, `bands.yaml`, an eval case.
- A shared copy of `plain-language.md`, whose source is in `shared/` (corrected 2026-11-15: the
  earlier draft moved `plain-language.md` into this plugin; it now lives in `foundry-productivity`,
  with copies wherever it is used). **Corrected 2026-11-15, in stage 01:** this line also listed
  copies of `writing-rules.md` and `humanizer.md`. Brinn chose to declare `foundry-productivity` as
  a dependency instead, so those two are not copied.

**Adapter** (`skills/`, `agents/`, `hooks/`, `.claude-plugin/`):

| Kind | Name | Job |
|---|---|---|
| Skill | `init-feature-run` | Set up a project: the `feature-run/` workspace, `REVIEW.md`, the "Verifying your work" section, the team hooks — in the playbook's adoption order, offering each play rather than installing all of them |
| Skill | `start-feature` | Make a run folder from a one-line request or a tracker item, and write `RUN.md` |
| Skill | `feature-status` | Report where each run stands by which stage files exist and which are approved — never treating a file that exists as approved (the bpo-run lesson) |
| Skill | One per stage: `capture-intent`, `design-spec`, `plan-build`, `verify-change`, `review-change`, `prepare-release`, `close-loop` | The procedure for that stage. Each agent preloads its own skill |
| Skill | `create-agent` | **Not built in this run** (Brinn, 2026-11-15: agents are ready-made only; `flow-run/RUN.md`, *Decisions*). The row said: copied from foundry-sdlc, to write a project copy of a role agent with the project's stack, standards and context |
| Skill | `re-explain` | Copied from foundry-sdlc unchanged |
| Agent | `intent-writer`, `designer`, `developer`, `verifier`, `reviewer`, `releaser`, `monitor` | One per stage, each with its stage skill preloaded and `Skill` denied so it cannot do another stage's work (foundry-sdlc's rule). `verifier` and `reviewer` run in a fresh context by construction |
| Agent | `simplifier`, `researcher` | Optional helpers the playbook names (p.29) |
| Hooks | `protect-paths`, `lint-after-edit`, `no-secrets`, `lock-tests`, `plan-sync`, `production-gate` | Standard-library Python, not bash and `jq` — see "Mac and Windows" below |

### Composition with the other plugins

The rule that no plugin reads another stays: each composes through the consuming project's
`CLAUDE.md` declarations.

- **foundry-python declared** (`## Python Standards`): `designer` runs `architect-feature`, so
  `spec.md` gains the blueprint and a Layer 3 rubric whose test names are fixed before code
  exists; `developer` writes to guide 15 and the rubrics; `reviewer` runs `rubric-audit` and
  `review-python` as its compliance pass; `REVIEW.md`'s "do not report" list names what ruff and
  pyright already enforce (p.39: "anything CI already enforces").
- **foundry-brain declared** (`<brain-root>`): the playbook's lessons file (p.52) and the
  "when Claude makes a mistake twice, the correction goes into `CLAUDE.md`" rule (p.23) become
  `brain-dump` captures; `intent-writer` and `designer` read the brain with `query-brain` for
  context.
- **foundry-productivity is a declared dependency**: the writer and checker run from that plugin,
  with the project's `WRITING-RULES.md`, and installing `foundry-flow` installs it.
  (Corrected 2026-11-15, in stage 01: this said "Undeclared, `foundry-flow` uses its own shared
  copies of the same rules, so nothing depends on the sibling being installed". Brinn chose the
  dependency in `plugin.json` over the copies; `PRECEDENCE.md` now allows a dependency declared
  there.)
- **A tracker** is linked, never mirrored, by default — the playbook's "linkage as the minimum
  bar" (p.22): `RUN.md` holds the tracker item's link, and the tracker item gets the pull
  request and each approved stage file. Moving the tracker's stage column is optional and lives
  in the project, because trackers differ.

### Mac and Windows

A consuming team may mix machines (reo does). The playbook's hook example is bash with `jq`
(p.41), which does not run on a stock Windows machine. Hooks ship as standard-library Python
scripts invoked through the interpreter, which the repository's rules already require for any
shipped script, and every path a hook or skill names is built with `pathlib`. Each hook script has
a thin entry point for each place it runs — a Claude Code hook, a git hook, a CI step — so the
guardrail still holds under another agent tool.

---

## What the playbook covers that this plan leaves to later

- **Managed settings** (p.42–43) — an organization-wide policy deployed by an IT admin. Out of
  scope for a plugin; the setup skill can point to it.
- **Claude Tag, managed Code Review, Claude Design** — products the plugin does not install. The
  `reviewer` agent works without managed Code Review; a project that has it can name it in
  `REVIEW.md`.
- **Auto mode** (p.21) — a permission setting the project chooses once its guardrails exist.

---

## Build order

Follows the playbook's dependency graph (p.9), so each phase uses only what earlier phases built.
It starts after [foundry-reorganization.md](foundry-reorganization.md) has merged.

1. **The entry points.** `RULES.md`, the stage documents, the `feature-run/` templates,
   `init-feature-run`, `start-feature`, `feature-status`; `capture-intent` and `intent-writer`;
   `plan-build` and `developer` in plan mode; the "Verifying your work" section; the
   `protect-paths`, `lint-after-edit` and `no-secrets` hooks. **Proven by:** one reo CLI command
   carried from `intent.md` to a merged pull request by hand-run stages. **Changed 2026-12-01
   (Brinn):** the reo proof stopped after Design, with no pull request; its faults were fixed, and
   the full proof moved to the last build stage, in a test project (`flow-run/RUN.md`, *Stage 05
   closed early*).
2. **Design and checking.** `design-spec` and `designer` with the foundry-sdlc packet and the
   foundry-python composition; `verify-change` and `verifier`; `lock-tests` and `plan-sync`.
3. **Review and release.** `REVIEW.md`, `review-change` and `reviewer`; `prepare-release`,
   `releaser`, `production-gate`. In reo the production gate is "writes to the PROD boards",
   matching the existing safety rule that every command writes to DEV until Vicki approves it.
4. **Evals.** An `evals/` folder and a CI workflow that runs whenever `CLAUDE.md`, a skill or a
   hook changes. Foundry itself is the first user: its plugins are exactly the configuration the
   playbook says to evaluate.
5. **Maintain.** `close-loop`, `monitor`, `bands.yaml`, and the scheduled check.

(Corrected 2026-11-15: a sixth phase, "Retire foundry-sdlc", froze and then removed it. It is
dropped, since `foundry-sdlc` stays.)

---

## Open questions

Settled 2026-11-15: questions 2, 3, 5, 6 and 7, with Brinn, in
[flow-run/RUN.md](flow-run/RUN.md), *Decisions*. In short: agents are ready-made only, so
`create-agent` is not copied; one folder per feature; no JSON state file yet; the monday.com column
stays outside the plugin; and Vicki stops the flow only before production, with Brinn approving the
plan (tiers M and up) and the merge. The wording below is kept as it was asked. (Corrected
2026-11-15, in stage 02: this said Brinn approves "the spec (tiers M and up), the plan (L and
High-risk) and the merge". Brinn removed the spec approval; see `flow-run/RUN.md`, *Stage 02
decisions*.)

1. **The plugin's name.** Settled 2026-11-15: `foundry-flow` (Brinn). It is every command's prefix,
   so a short plain word beat the longer `foundry-ai-native-sdlc`.
2. **Static agents or generated ones.** Ship the seven agents ready to use in the plugin's
   `agents/` folder (like `python-auditor`), with `create-agent` for project copies — or generate
   them only, as `foundry-sdlc` does. Recommended: both, the `python-auditor` pattern.
3. **Where a run folder lives.** `feature-run/runs/` keeps everything for a feature in one place
   (ICM). The playbook's alternative is a flat `intent/` folder. Recommended: run folders.
4. **How strict the stage gate is.** Settled 2026-11-15 by adopting dts7x's practice: approval is a
   recorded line in `RUN.md` that a script reads, so a hook can enforce it from phase 1.
5. **Machine-readable state.** `task-contract.schema.json` stays with `foundry-sdlc`, which keeps
   its stage names. Either `foundry-flow` gets its own schema for the six stages, or it has no
   machine-readable state until an orchestrator needs one.
6. **The monday.com stage column.** Whether the reo project's own skill moves "SDLC Stage" as a
   run advances, or it stays a manual update.
7. **Which approvals each tier keeps.** dts7x stops for its owner at four named points and runs
   every other step on without asking. The stage table lists six approval points. Settle which
   ones a tier S, M and L change keeps before phase 1 is built.
