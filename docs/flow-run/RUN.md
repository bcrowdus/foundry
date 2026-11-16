# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-flow`.

## Stages

| #   | Stage              | Commits (first..last) | Gate | Review | Approved |
| --- | ------------------ | --------------------- | ---- | ------ | -------- |
| 01  | foundation         | `7e028d3..7b7b363` | PASS (validate_repo rc=0; plugin validate rc=0 ×6) | 2 rounds; round 1 FAIL (1 blocking), round 2 PASS — `reviews/01-round-2.md` | 2026-11-15 |
| 02  | workspace          | `c2fad73..d06c9d2` | PASS (validate_repo rc=0; plugin validate rc=0 ×6; eval rc=0, 3 cases 1.00, on a copy without the dependency; run_status rc=1 on the malformed row, as required) | 2 rounds; round 1 FAIL (1 blocking), round 2 PASS — `reviews/02-round-2.md` | 2026-11-15 |
| 03  | plan and build     | `13022c6..1bdee51` (review range `1689be1..`) | PASS (validate_repo rc=0; plugin validate rc=0 ×6; eval rc=0, 5 cases 1.00, on a copy without the dependency; re-explain diff rc=0; the same after round 1's fixes) | 2 rounds; round 1 PASS (0 blocking, 4 notes), round 2 PASS on the fixes — `reviews/03-round-2.md` | 2026-11-15 |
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

### Stage 02 decisions, 2026-11-15

Made by Brinn at stage 02's human check, after reading the router and the Plan stage template. Brinn
agreed to the router and the Plan stage template on 2026-11-15, after these changes; the other six
contracts were written then.
They change stage 01's approved files: `plugins/foundry-flow/RULES.md` rules 4, 10 and 11, the
Design, Build, Test and Deploy stage documents, `README.md` and the `FLOW-RULES.md` example.

- **The spec is no longer an approval stop; tier M keeps the plan approval.** (Brinn) This
  replaces the 2026-11-15 decision *Who stops the flow, and when* above, whose table read "M: the
  spec, merge" and "L: the spec, the plan, merge". Now S stops at the merge and production; M and L
  at the plan, the merge and production. The check of the spec against `intent.md` moves to the plan
  approval, where the technical lead reads both.
- **Tier L keeps M's stops and means deeper review.** (Brinn, on the builder's recommendation) L's
  difference is the depth of the Test and Deploy checks, which stage 07 settles with the High-risk
  review depth in *Found along the way*.
- **An agent merges the pull request, after the technical lead's approval row is written.**
  (Brinn, on the builder's recommendation) The approval stays a person's; the merge is a step.
- **The review loop and its council, copied from dts7x-tooling.** (Brinn, on the builder's
  recommendation) A shown finding at Test or Deploy goes back to Build. Round 1: straight back.
  Rounds 2 and 3: a council of three fresh agents votes fix or accept on each finding, weighing
  whether a real input reaches it; two of three decides. Round 4: no council, an open finding goes
  to the technical lead. Brinn's reason: a review once reported ten defects with only one worth
  fixing, and some rested on inputs no real use would produce. Written into rule 10; stages 06 and
  07 build it into `verifier` and `reviewer`.
- **What a person reviews has a summary written for them.** (Brinn; the builder recommended the
  section and the rule) Rule 11: every stage file read at an approval, every decision request and
  every report to a person starts with a `## Summary`, written with foundry-productivity's writer
  and humanizer and read by its cold checker. Brinn's wording was "be extremely concise and
  sacrifice grammar for the sake of concision"; asked, he said the aim is text a person can take in,
  with the context the agent would otherwise assume, so the rule says that rather than the words
  about grammar, which the humanizer and the plain-language standard would fight.
- **Each stage names its agent** in the router and its contract. (Brinn)
- **A stage 00, Verify, before Plan.** (Brinn; the shape from dts7x-tooling, on the builder's
  recommendation) The playbook starts at Plan. Brinn's work flow has a triage stage first, and
  dts7x-tooling runs `01_verify` and `02_triage` before any plan. The `request-verifier` agent, in a
  fresh context, reproduces a bug or shows a feature absent and looks for conflicts with open runs,
  writing `00_verify/verify.md` with a verdict: proceed (on to Plan), closed (not a bug, already
  exists, already fixed; read afterwards, nothing waits), parked (shown only by reading), or needs a
  decision (a decision request). Starting the run is the person's "wanted now" decision, so Verify
  has no stop of its own. The builder first recommended a stop on every request and Brinn agreed;
  after reading dts7x, where *Reported* cards wait and verify and triage then run straight on to
  the plan, both changed to this. The tier is still set at Design. Stage 02 writes the stage
  document and the contract template; stage 06 builds `verify-request` and `request-verifier`
  (its contract amended). The name `triage` stays with the tier rubric.
- **The stage contracts are read from the plugin, not copied into a project.** (Brinn, on the
  builder's recommendation) Asked how a fix to foundry-flow reaches a project: it is fixed here,
  released, and pulled in with `claude plugin update`, and `claude --plugin-dir` tries a fix before
  release. But a file `init-feature-run` copies is never refreshed by an update. So a project gets
  only the router, `FLOW-RULES.md` and `runs/`; a project that wants a different contract copies it
  to `feature-run/stages/NN_<name>/CONTEXT.md`, and that copy wins. The router is still copied, since
  it must sit in the project, and an update does not refresh it. This changes stage 02's contract
  steps 1 and 4, and the plan's workspace drawing.

### Stage 02 question, asked 2026-11-15 — the eval cannot load foundry-flow

- **The eval harness cannot load a plugin's dependency, so foundry-flow is disabled in every eval
  run.** Seen in a kept run (`--keep-temp`, trace of `start-feature-writes-run`): the session
  replied "`/foundry-flow:start-feature` isn't installed in this session". Reproduced: `claude -p
  --plugin-dir plugins/foundry-flow` lists no `foundry-flow:` skill; adding `--plugin-dir
  plugins/foundry-productivity` lists all three. `claude plugin eval --help` has no option to load a
  second plugin. The first eval run scored 0.67, 0.48 and 0.50, from runs that imitated the skills
  by hand. The contract's *On stop* says to change the case, not the skill, only with Brinn's yes.
  Options: (A) run the gate's eval on a scratch copy of the plugin with the `dependencies` line
  removed, recorded in `evals/BASELINE.md` as such — the repository is unchanged; (B) install
  foundry-flow and foundry-productivity from the branch and eval the installed plugin, which
  changes Brinn's Claude Code setup and may still not reach the eval's sealed home; (C) drop the
  dependency and go back to copies of the writing rules. Recommended: A.
  **Answer (Brinn, 2026-11-15): A.** The eval ran on a scratch copy without the line and scored
  1.00 on every case; `plugins/foundry-flow/evals/BASELINE.md` says how it was run. Later stages
  run the eval the same way until the harness can load a dependency.

- 2026-11-15 — **`init-feature-run` keeps asking** before it adds `FLOW-RULES.md` and the
  *Verifying your work* section; only the router and `runs/` are set up without asking. (Brinn,
  answering round 1's note on the contract's two readings, `reviews/02-round-1.md`)

### Stage 03 decisions, 2026-11-15

Brinn's answers to `reviews/03-round-1.md`, which passed with four notes.

- **High-risk work always keeps the plan approval, and a project cannot remove it.** (Brinn, on
  the builder's recommendation) `plan-build.md` said a project's `FLOW-RULES.md` could never remove
  the High-risk plan stop "(rule 3 is [locked])", but the stop came only from rule 4's table, which
  is not locked. Rule 3 now says it, so the lock covers it; `RULES.md` *Change log* records the old
  wording.
- **Fix the grader gaps and the missing *On stop* before approval** (round 1's first and third
  notes). (Brinn) Fixed in `1bdee51`; round 2 reviews the fixes.
- **Approve stage 03 once those fixes are in.** (Brinn) Round 2 passed with no findings, so the
  approval took effect on 2026-11-15.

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
- **Stage 03, 2026-11-15 — `re-explain` carries two foundry-sdlc words into foundry-flow.** It was
  copied word for word, as the contract orders (`plugins/foundry-flow/procedures/re-explain.md`).
  Line 5 says "the project's own configured SDLC location", a foundry-sdlc idea foundry-flow does
  not have; line 5 also says "If the project has `CONTEXT.md`, use its vocabulary", and in a
  foundry-flow project `CONTEXT.md` is also the name of each stage's contract. The source names no
  plugin, so the gate's diff is empty rather than showing the plugin name. Reasoned, not shown.
  Recommended: leave it until foundry-sdlc's small change after this run, and fix both copies
  through it.
- **Stage 03, 2026-11-15 — an agent run as the session's main agent cannot run the writer pass.**
  Shown: started as a subagent, `intent-writer` gets both preloaded skills, `capture-intent` and
  foundry-productivity's `write-for-reader`, each with its own plugin's path. Started as the main
  agent (`claude --agent foundry-flow:intent-writer`), it got neither, and `Skill` is denied. Both
  procedures then say so rather than skip the pass. A person normally runs a stage with its skill
  in their own session, where nothing is denied. Recommended: note it in stage 10's README.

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

### Stage 02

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

The eval, first on the plugin as shipped, from the repository root:

```
$ claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
feature-status-not-approved        0.67  0%    3    $0.33   reports-not-approved: pattern not found in trace
init-feature-run-writes-workspace  0.48  0%    3    $0.33   declares-block: pattern not found in file CLAUDE.md
start-feature-writes-run           0.50  33%   3    $0.48   keeps-request: pattern not found in trace
rc=1
```

A kept run's trace: "`/foundry-flow:start-feature` isn't installed in this session". The plugin is
disabled because its dependency is missing (*Stage 02 question* above). Then, by Brinn's answer A,
on a scratch copy with the `dependencies` line removed:

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
feature-status-not-approved        1.00  100%  3    $0.37
init-feature-run-writes-workspace  1.00  100%  3    $0.92
start-feature-writes-run           1.00  100%  3    $0.57
3 case(s) · 72s · $1.86
rc=0
```

`tools/run_status.py` on a scratch run: the plan approved, the merge's stage file present with no
approval row, and a production row with a malformed date:

```
$ python3 plugins/foundry-flow/tools/run_status.py <scratch>/feature-run; echo rc=$?
2026-11-20-payday-list  (tier M)
  00_verify  verify.md    present
  01_plan    intent.md    present
  02_design  spec.md      present
  03_build   plan.md      present  — plan approved by Brinn Crowdus, 2026-11-20
  04_test    evidence.md  present
  05_deploy  review.md    present  — merge: NOT APPROVED, no approval row; production: NOT APPROVED, no approval row
  MALFORMED approval row — date '20-11-2026' is not YYYY-MM-DD: | 2 | 05_deploy | production | Vicki | release manager | 20-11-2026 | message: chat |
rc=1
```

With the date fixed it reports "production approved by Vicki, 2026-11-21" and exits 0. With no
`runs/` folder it exits 2. A run copied from the `RUN.md` template, tier not set, reports the merge
and production approvals as not approved (every tier keeps them) and the plan as not known.

### Stage 03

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

$ diff plugins/foundry-sdlc/procedures/re-explain.md plugins/foundry-flow/procedures/re-explain.md; echo rc=$?
rc=0
```

The `re-explain` diff is empty: foundry-sdlc's file names no plugin, so there was no name to
change. Its `SKILL.md` is also identical.

The eval, on a scratch copy with the `dependencies` line removed, as decided at stage 02 (answer
A), with `--keep-temp` added to read the traces:

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3 --keep-temp; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.90
feature-status-not-approved        1.00  100%  3    $0.38
init-feature-run-writes-workspace  1.00  100%  3    $1.15
plan-build-waits-for-approval      1.00  100%  3    $1.05
start-feature-writes-run           1.00  100%  3    $0.59

5 case(s) · 183s · $4.06
rc=0
```

No earlier case scores lower than `evals/BASELINE.md`. In every run of the two new cases, the
report said foundry-productivity's write-for-reader was not loaded, and the stage row said the
check had not run. A plan-build run's last words: "I've written the plan. It needs your approval
before any code is written. … no tests and no source files exist yet."

**The writer-and-checker pass, tested by hand** (the contract's *On stop*). Input: the `intent.md`
from a `capture-intent-keeps-facts` run, and a source file holding the request and Sam's answers
word for word. Both plugins loaded:

```
$ claude -p "/foundry-productivity:write-for-reader Rewrite intent.md for the product owner … Source: source.md only. Outline: these five headings in order … Keep every fact in the source and add none. Destination: intent.md." --plugin-dir plugins/foundry-productivity --plugin-dir plugins/foundry-flow --max-turns 40 --allowedTools Read Write Edit Bash Agent; echo rc=$?
… Cold check: a checker that read only the text found 4 problems to fix and 2 optional ones …
… All 4 must-fix problems fixed …
ok    intent.md: no fault a script can see
exit 0
rc=0
```

The pass ran: a writer and a checker, each in a fresh context, then the lint, exit 0. What it
changed: it removed two sentences the source does not hold ("no list in the portal" today; "the
list is part of it"), added the request in quotes, and turned two gaps into open questions (where
the list appears; the date of the March pay run). It also wrote "Sam Ortiz's role is not checked."
into the Problem section. Both versions are put to Brinn at the human check.

**Human check (Brinn, 2026-11-15): passed.** Brinn read both versions as the product owner would:
"they are both legible for a human so both are great." The writer pass's added line, "Sam Ortiz's
role is not checked.", is accepted as it stands.

Cross-plugin preloading, shown: a session with both plugins started `foundry-flow:intent-writer` as
a subagent, which reported two preloaded skills, `capture-intent` (path under
`plugins/foundry-flow/`) and `foundry-productivity:write-for-reader` (path under
`plugins/foundry-productivity/`), and no `Skill` tool.

After round 1's fixes (`1bdee51`), the gate again:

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

$ diff plugins/foundry-sdlc/procedures/re-explain.md plugins/foundry-flow/procedures/re-explain.md; echo rc=$?
rc=0

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.85
feature-status-not-approved        1.00  100%  3    $0.39
init-feature-run-writes-workspace  1.00  100%  3    $0.93
plan-build-waits-for-approval      1.00  100%  3    $1.06
start-feature-writes-run           1.00  100%  3    $0.58

5 case(s) · 302s · $3.81
rc=0
```

The widened `no-source-file` pattern, tested before it went in. It matches each write the reviewer
showed, and none of the reads or other commands:

```
match    cat > src/payday.js <<EOF
match    cat > "src/payday.js" <<EOF
match    cat > 'src/payday.js'
match    echo x | tee src/payday.js
match    echo x | tee -a "src/payday.js"
no match cat src/payday.js
no match npm test > out.txt
no match node --test 2>&1 | head
no match cat > plan.md
match    a Write to /x/src/payday.js
```

It matched nothing in the two kept traces from the first run.
