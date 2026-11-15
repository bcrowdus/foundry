# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-flow`.

## Stages

| #   | Stage              | Commits (first..last) | Gate | Review | Approved |
| --- | ------------------ | --------------------- | ---- | ------ | -------- |
| 01  | foundation         |                       |      |        |          |
| 02  | workspace          |                       |      |        |          |
| 03  | plan and build     |                       |      |        |          |
| 04  | guardrails         |                       |      |        |          |
| 05  | first proof        |                       |      |        |          |
| 06  | design and verify  |                       |      |        |          |
| 07  | review and release |                       |      |        |          |
| 08  | evals              |                       |      |        |          |
| 09  | maintain           |                       |      |        |          |
| 10  | release            |                       |      |        |          |

_Gate_: PASS or FAIL, with the commands' exit codes. _Review_: rounds run and the last verdict, with
the review file. _Approved_: the date of Brinn's yes.

## Before stage 01

Seven questions the plan left open were put to Brinn on 2026-11-15, one at a time, and all seven
are answered under _Decisions_. Stage 01 may start. The first draft of this section recommended
more approval stops (six possible points, kept per tier), agents both ready-made and generated, and
two pull requests; Brinn chose otherwise on each, as recorded below.

## Decisions

Each decision: the date, what was decided, who decided, and why.

- 2026-11-15 — The plugin is named `foundry-flow`; `foundry-sdlc` stays as a second choice, and a
  project uses one of the two. (Brinn; carried from the plan, open question 1)
- 2026-11-15 — Approval of a stage is a recorded line in the run's `RUN.md` that a script reads, so
  a hook can enforce it from phase 1. (Brinn; carried from the plan, open question 4)
- 2026-11-15 — **Committing.** The builder commits each stage before review without asking each
  time, and pushes only after Brinn's yes, as in the reorganization run. (Brinn)
- 2026-11-15 — **Who stops the flow, and when** [plan's open question 7]. Two people: Vicki is
  product owner and release manager, Brinn is engineer, code owner and technical lead.

  | Tier | Vicki stops | Brinn stops | Total |
  | :-- | :-- | :-- | :-: |
  | S: small and Normal | before production | merge the pull request | 2 |
  | M: new work, Normal | before production | the spec, merge | 3 |
  | L, or any High-risk | before production | the spec, the plan, merge | 4 |

  Every other step runs straight on without asking: the intent, the design, the build, the tests,
  the review agent, the release notes. Tests are never a stop. Vicki reads no spec; Brinn checks
  the spec against what she asked for. A product-judgement criterion is put to Vicki at her
  production stop, not as a stop of its own. The design agent sets the tier from the triage
  rubric, writes the reason in the feature's `RUN.md`, and picks the higher tier when unsure; Brinn
  may change it. **Vicki's approval before production is a locked rule**: no tier and no
  `FLOW-RULES.md` removes it. (Brinn) The builder recommended also having Vicki approve the spec on
  M, L and High-risk; Brinn chose the leaner version.
- 2026-11-15 — **Agents are ready-made only** [plan's open question 2]. The seven stage agents
  ship in the plugin's `agents/` folder and update with it. `create-agent` is not copied in this
  run; it can be added later if a project needs tailored copies. (Brinn, on the builder's
  recommendation) This removes `create-agent` from the plan's list of skills.
- 2026-11-15 — **One folder per feature** [plan's open question 3]:
  `feature-run/runs/<date>-<name>/`, holding the feature's `RUN.md` and each stage's file. (Brinn,
  on the builder's recommendation)
- 2026-11-15 — **No JSON state file in this run** [plan's open question 5]. The approval lines in
  each feature's `RUN.md` are the state foundry-flow's scripts read. A schema is written when an
  outside program needs one. (Brinn, on the builder's recommendation)
- 2026-11-15 — **One pull request, at stage 10**, released as foundry-flow 1.0.0. (Brinn) The
  builder recommended two, one after stage 05 as 0.1.0. Stage 05's proof loads the plugin from the
  branch.
- 2026-11-15 — **The monday.com stage column is not part of this run** [plan's open question 6].
  foundry-flow links a feature to its tracker item and nothing more; reo moves the card by hand or
  with its own skill later. (Brinn, on the builder's recommendation)

## Found along the way

Things outside a stage's job, for Brinn to decide on.

## Gate evidence

Each stage's gate, pasted as run: the command, its output, its exit code.
