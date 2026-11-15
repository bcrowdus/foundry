# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-flow`.

## Stages

| #   | Stage              | Commits (first..last) | Gate | Review | Approved |
| --- | ------------------ | --------------------- | ---- | ------ | -------- |
| 01  | foundation         | `7e028d3..7b7b363` | PASS (validate_repo rc=0; plugin validate rc=0 ×6) | 2 rounds; round 1 FAIL (1 blocking), round 2 PASS — `reviews/01-round-2.md` | 2026-11-15 |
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

### Stage 01 questions, asked 2026-11-15

- **Which of foundry-flow's rules are locked?** Recommended: rules 2 (no stage starts without its
  recorded approval), 3 (Normal and High-risk), 5 (release manager approves production, already
  decided as locked), 6 (an agent never certifies a product-judgement criterion), 8 (stage by
  explicit path) and 9 (review independence). Left open to a project: 1 (one file per stage), 4
  (the approvals each tier keeps, apart from production), 7 (decision requests) and 10 (finding
  marks). This copies foundry-sdlc, which locks its commit rule and its High-risk section, and adds
  the two rules that make an approval mean something. **Answer (Brinn, 2026-11-15): lock rules 3,
  5 and 8 only** — High-risk, the production approval, and staging by explicit path. Rules 2, 6 and
  9 stay open to a project.
- **The two rubrics.** Drafts: a five-row triage rubric (High-risk, an undecided choice, a live or
  guarded surface → L; visible new behaviour or several modules → M; small and mechanical → S;
  unsure → the higher tier), and the choice rubric with dts7x's six criteria made general (criterion
  2 becomes "matches what the project already does"), its 85-point and 20-point-lead bar, and a
  record line in `RUN.md`. Recommended: approve as drafted. **Answer (Brinn, 2026-11-15): approved
  as drafted.**
- **The declaration block's name** in a project's `CLAUDE.md`, for `PRECEDENCE.md`'s detection
  table. Recommended: `## Feature Flow`, naming the `feature-run/` folder and where `FLOW-RULES.md`
  is. **Answer (Brinn, 2026-11-15): `## Feature Flow`.**
- **The writing copies** (asked by Brinn during the stage). Contract step 7 copies
  `writing-rules.md` and `humanizer.md` into foundry-flow, so its writer-and-checker pass works when
  foundry-productivity is not declared (plan, *Composition with the other plugins*). Recommended:
  keep the copies. **Answer (Brinn, 2026-11-15): depend on foundry-productivity instead.** Asked
  whether an install could check for it: `plugin.json` takes a `dependencies` field, which
  `claude plugin install` fulfils by installing the dependency, and keeps the dependent plugin
  disabled while it is missing (Claude Code docs, *plugins/dependencies*; `claude plugin validate
  --strict` accepts the field, run here). Brinn chose to declare it, drop foundry-flow's copies of
  `writing-rules.md` and `humanizer.md`, keep `plain-language.md`, and amend `PRECEDENCE.md`, which
  said no plugin may depend on a sibling. This changes contract step 7 and the plan's
  *Composition* section; the plan carries a dated correction.

- 2026-11-15 — **Stage 01's approval withdrawn, in the same session it was given.** Commit `a4358c2`
  recorded Brinn's approval while `foundry-reviewer`'s round 1 was still outstanding. Brinn had not
  meant to approve ahead of the review, so the *Approved* cell is cleared again: stage 01 waits for
  the review, then for his yes, as `AGENTS.md` *One stage, start to finish* orders. (Brinn)

## Found along the way

Things outside a stage's job, for Brinn to decide on.

- **Stage 01, 2026-11-15 — the plan files were committed before the stage.** On Brinn's request the
  plan and this run's files went in as `7e028d3` and were pushed before any stage work, rather than
  with stage 01's first commit as `AGENTS.md` *Branch and pull request* says. Stage 01's review range
  starts after `7e028d3`.
- **Stage 01, 2026-11-15 — repository documents still count four plugins.** `README.md` (lines 3,
  35, 112, 118, 191), `FOUNDRY.md` (lines 3, 40, 147, 164) and `docs/getting-started.md` (line 21)
  describe four plugins and do not list foundry-flow. None is among stage 01's outputs. Recommended:
  update them at stage 10, when foundry-flow is released and has skills to describe. **Answer
  (Brinn, 2026-11-15): approved; stage 10 updates them.**
- **Stage 01, 2026-11-15 — foundry-sdlc could depend on foundry-productivity too** (asked by
  Brinn). Its `story-editor` reads foundry-sdlc's own copies of `writing-rules.md`, `humanizer.md`
  and `plain-language.md` (`plugins/foundry-sdlc/procedures/story-editor.md:4-6`), the case just
  settled for foundry-flow by a declared dependency. foundry-sdlc's links to foundry-brain and
  foundry-python are optional by design, detected from the project's `CLAUDE.md`
  (`plugins/foundry-sdlc/procedures/create-agent.md:69-80`), and should stay optional: a dependency
  would install them on projects that do not use them. foundry-brain and foundry-python name no
  sibling. Recommended: a small change to foundry-sdlc after this run, which must not change it;
  no separate plan needed. **Answer (Brinn, 2026-11-15): approved; a small foundry-sdlc change
  after this run.**
- **Stage 01 review, round 1 — a High-risk review is not yet stricter than a Normal one.**
  foundry-sdlc's locked High-risk section has the reviewer check High-risk work "explicitly
  against each condition that made it High-risk, with no benefit of the doubt extended to an
  unverified claim" (`plugins/foundry-sdlc/RULES.md:54-57`); foundry-flow's Deploy document has no
  such depth (`plugins/foundry-flow/docs/stages/05-deploy.md:8-11`). Reasoned by the reviewer, not
  shown. Recommended: settle it in stage 07, which writes the `reviewer` procedure.
- **Stage 01 review, round 1, for Brinn — the rule "foundry-sdlc is not changed" needs an
  exception.** Stage 01's contract step 8 re-copies `shared/PRECEDENCE.md` into every plugin, and
  `validate_repo.py` fails without it, but `docs/flow-run/AGENTS.md` (*Rules every stage obeys*)
  and `reviewer.md` check 1 read as forbidding any change under `plugins/foundry-sdlc/`.
  Recommended: add to both "except re-copying a shared document from `shared/`, which the
  validator requires". **Answer (Brinn, 2026-11-15): approved; the exception is in both files.**

## Gate evidence

Each stage's gate, pasted as run: the command, its output, its exit code.

### Stage 01

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
```

Each run printed only advice that does not change the verdict: an icon warning, and "This README
has no line that installs … from a marketplace", for every plugin alike.

The new checks catch a fault, each restored afterwards:

```
$ (plugins/foundry-flow/plain-language.md broken by one line) python3 scripts/validate_repo.py; echo rc=$?
✘ 1 problem(s):
  • plugins/foundry-flow/plain-language.md: differs from shared/plain-language.md — edit the source and re-copy, never the copy
rc=1

$ (the locked-rules table names rule 11, which does not exist) python3 scripts/validate_repo.py; echo rc=$?
✘ 1 problem(s):
  • plugins/foundry-flow/RULES.md: '## Locked rules' names '11', which is not a rule in this file
rc=1

$ (both restored) python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
```

The contract's *On stop* case did not arise: a plugin with no skills passes both validators.
