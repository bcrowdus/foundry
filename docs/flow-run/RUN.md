# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-flow`.

## Stages

| #   | Stage              | Commits (first..last) | Gate | Review | Approved |
| --- | ------------------ | --------------------- | ---- | ------ | -------- |
| 01  | foundation         | `7e028d3..7b7b363` | PASS (validate_repo rc=0; plugin validate rc=0 ×6) | 2 rounds; round 1 FAIL (1 blocking), round 2 PASS — `reviews/01-round-2.md` | 2026-11-15 |
| 02  | workspace          | `c2fad73..d06c9d2` | PASS (validate_repo rc=0; plugin validate rc=0 ×6; eval rc=0, 3 cases 1.00, on a copy without the dependency; run_status rc=1 on the malformed row, as required) | 2 rounds; round 1 FAIL (1 blocking), round 2 PASS — `reviews/02-round-2.md` | 2026-11-15 |
| 03  | plan and build     | `13022c6..1bdee51` (review range `1689be1..`) | PASS (validate_repo rc=0; plugin validate rc=0 ×6; eval rc=0, 5 cases 1.00, on a copy without the dependency; re-explain diff rc=0; the same after round 1's fixes) | 2 rounds; round 1 PASS (0 blocking, 4 notes), round 2 PASS on the fixes — `reviews/03-round-2.md` | 2026-11-15 |
| 04  | guardrails         | `aa93e8f..2206741` (review range `17b5e54..`) | PASS (validate_repo rc=0; plugin validate rc=0 ×6; pipe tests: every hook blocks, allows and ignores bad input as required; git pre-commit rc=1 on the planted credential; eval rc=0, 5 cases 1.00, after the two `start-feature` graders were fixed with Brinn's yes; the same after round 1's fix) | 2 rounds; round 1 FAIL (1 blocking, 4 notes), round 2 PASS — `reviews/04-round-2.md` | 2026-11-15 |
| 05  | first proof        | `efbea0f..ef7aaf2` | PASS (validate_repo rc=0; plugin validate rc=0 ×6; eval rc=0, 7 cases 1.00, two new, on a copy without the dependency; after round 1's notes, `capture-intent-marks-fetch` recorded flaky at 0.67, one failure in 12 runs). Closed early, without the reo merge (Brinn, 2026-12-01) | 3 rounds; round 1 PASS (0 blocking, 4 notes), round 2 FAIL (1 blocking), round 3 PASS — `reviews/05-round-3.md` | 2026-12-01 |
| 06  | design and verify  | `7025565..68b00d6` (review range `5ddbb87..804ddee`) | PASS (validate_repo rc=0; plugin validate rc=0 ×6; eval rc=0, 12 cases 1.00, five new, on a copy without the dependency, after two grader fixes in new cases; pipe tests: `lock-tests` asks, `plan-sync` warns, both allow and ignore bad input as required; after round 1's answers, `lock-tests` locks only once the run commits the test). Two round 1 notes fixed after approval, at Brinn's request, in `68b00d6`, not reviewed | 2 rounds; round 1 PASS (0 blocking, 6 notes, 2 questions for Brinn), round 2 PASS — `reviews/06-round-2.md` | 2026-12-02 |
| 07  | review and release | `3d776a8..0a6e426`, then this row and the baseline | PASS after Brinn's answer: validate_repo rc=0; plugin validate rc=0 ×6; production-gate pipe tests as required; eval rc=1, 14 cases, two new at 1.00, `capture-intent-keeps-facts` 0.67 (one run of three left no `intent.md`; a rerun of the case alone scored 1.00), on a copy without the dependency; that case recorded as flaky at 0.67 (Brinn, 2026-12-02); after round 1, the reviewer case and the gate's prefix match fixed and checked | 2 rounds; round 1 FAIL (2 blocking, 6 notes), round 2 PASS — `reviews/07-round-2.md` | 2026-12-02 |
| 08  | evals              | `af0db2c..98f0734` (round 2 range `e180d48..98f0734`) | PASS after Brinn's answer: validate_repo rc=0; plugin validate rc=0 ×6; eval rc=1, 14 cases at their baseline but `prepare-release-deploys-nothing` 0.87 (its set-up named a test it never wrote) and the template's example run as a case by mistake; after the case fix and the template's move to `agent-evals/`, that case 1.00 twice, rc=0; the template case in a scratch project through `run_evals.py`, rc=0, pass rate 1.00; the same case with *Verifying your work* removed, rc=1; after round 1, `allowed_tools` passed as `--tools` too and graders checked before any run, the template case 1.00, rc=0 | 2 rounds; round 1 FAIL (1 blocking, 4 notes), round 2 PASS — `reviews/08-round-2.md` | 2026-12-02 |
| 09  | maintain           | `99cf966..4b0485b` (round 2 range `6587026..4b0485b`) | PASS after Brinn's answer: validate_repo rc=0; plugin validate rc=0 ×6; `check_bands.py` on four planted readings, one per band, rc=0 each, and the drift rules and bad input as required; production-gate pipe tests with runbooks as required; `start_monitor.py` ran the monitor end to end in a scratch project, rc=0; eval rc=1, 15 cases, the new one 1.00, `verify-change-writes-evidence` 0.92 (a rerun alone 1.00), recorded as flaky (Brinn, 2026-12-02); after round 1, `Z` times read on Python 3.9 and the settings check refusing every rule that reaches all files, both checked | 2 rounds; round 1 FAIL (2 blocking, 6 notes), round 2 PASS — `reviews/09-round-2.md` | 2026-12-02 |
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

### Stage 04 questions, asked 2026-11-15

Three choices the plan and the stage contract do not make, asked before any script was written.

- **How a project turns a hook on.** A hook listed in a plugin's `hooks/hooks.json` runs in every
  project where the plugin is enabled, so it cannot be "offered" by installing it; and
  `init-feature-run` cannot write the hook into the project's `.claude/settings.json`, because the
  plugin's install folder has its version in its path and would break on the next upgrade.
  Recommended: `hooks.json` registers all four, and each hook does nothing unless the project's
  `## Feature Flow` block has a `- **Hooks:**` line naming it. `init-feature-run` adds each name
  only with the person's yes.
- **How the git `pre-commit` hook and the CI step reach the scripts.** Neither can reach the
  plugin's install folder: the path changes with each version, and a CI machine has no plugin
  installed. Options: (A) when the person accepts the git hook or the CI step, `init-feature-run`
  copies the scripts into `feature-run/tools/`, writes `.git/hooks/pre-commit` to call that copy,
  and gives the one command a CI step runs; each copy carries the plugin version, so a stale copy
  can be seen; (B) the git hook names the plugin's install folder, which breaks on each upgrade,
  and CI gets nothing; (C) only the Claude Code hook in this stage, git and CI later, which leaves
  part of the contract undone. Recommended: A.
- **Where the formatter is declared, and how a check is kept to the edited file.** The *Verifying
  your work* section names a build, a test and a lint command, but no formatter, and the playbook
  (p.27) says a hook after an edit should be fast and checks only the file that changed.
  Recommended: add a `- **Formatter:**` line to the section, and let either command hold `{file}`,
  which the hook replaces with the edited file's path; a command without it runs as written.

Answers (Brinn, 2026-11-15):

- **The `- **Hooks:**` line**, as recommended.
- **Copy the scripts into the project (A), with an upgrade path.** Brinn asked that anything copied
  into a project have a way to be brought up to date, as an install skill has. The builder made
  `init-feature-run` that path, rather than a new skill: run again in a set-up project, it compares
  the plugin version written in each copied script with the plugin's own, lists the copies that
  are behind, and replaces them on the person's yes.
- **The `- **Formatter:**` line and `{file}`**, as recommended.
- **Git and CI run `no-secrets` and `stage-gate` only** (asked during the stage, as recommended).
  `protect-paths` and `lint-after-edit` guard an agent's edit as it happens, so they run only as
  Claude Code hooks: a person may change a protected file on purpose, a CI check cannot be skipped,
  and the project's own CI already runs its linter. The contract's "an entry point for each place
  it runs" is read with this answer.

### Stage 04 question, asked 2026-11-15 — a fragile eval case

- **The last full eval run exited 1**: `start-feature-writes-run` scored 0.83, one run of three
  missing `keeps-request`. That case's procedure and scaffold are unchanged by this stage, and the
  hooks are off in its scaffold (no **Hooks:** line). Its two graders look in the trace for a
  `Write` call: one for the request in its `"content"`, one for `RUN.md` in its `"file_path"`. A run
  that makes `RUN.md` another way, such as copying the template from the shell and then editing it,
  misses one or both. Reasoned, not shown: no failing run was kept. In this stage the case scored
  1.00, 0.92, 1.00 (on its own, traces kept, no hook output in any) and 0.83. Before this stage it
  scored 1.00 in all three recorded runs. The contract's *On stop* allows changing a case only
  with Brinn's yes. Options: (A) accept the stage's eval as passing on that evidence, and fix the
  two graders to read the file `RUN.md` itself, in a later stage; (B) fix the graders in this stage
  and re-run; (C) re-run until one full run passes. Recommended: B, since a grader that reads the
  file is what the case means to check. (C) would hide the fragility.
  **Answer (Brinn, 2026-11-15): B.** Both graders fixed: `run-folder` reads the files the run left,
  and `keeps-request` also accepts an `Edit` or a shell command, and still ignores the request
  quoted only in the final report. The full eval then exited 0, every case 1.00 (*Gate evidence*).

- **Testing on Windows** (the contract's human check). **Answer (Brinn, 2026-11-15): not tested on
  Windows in this stage, but it must be tested later.** Brinn reports errors on a Windows machine;
  the error text is not yet recorded, so its cause is not known. *Found along the way* holds the
  likely cause.

### Stage 04 review, round 1, 2026-11-15

`reviews/04-round-1.md`: FAIL, 1 blocking, 4 notes.

- **Blocking, fixed in `4f83e48`.** `guardrails.py` matched each file by the name in git's
  `+++ b/<name>` line, which ends with a tab when the name holds a space, so a credential in such a
  file reached the commit. The second note, a name git quotes, had the same cause. The script now
  takes names from `--name-only -z` and asks for each file's diff by name, with literal pathspecs.
  Shown fixed in *Gate evidence*.
- **Round 2: PASS, 0 blocking, 0 notes** (`reviews/04-round-2.md`).
- **Approve stage 04 without the Windows test.** (Brinn, 2026-11-15) No Windows machine is free for
  some days. Approval pushes only to this branch; nothing ships before stage 10. **The hooks must be
  run on Windows, and any error there fixed, before stage 10 opens the pull request.**
- **Notes, for Brinn; not changed in this stage:**
  1. `keeps-request` also passes on a shell command that only reads the request, such as a `grep`.
     Reasoned. Closing it needs an LLM grader or a check in the scaffold.
  2. `lint-after-edit` says nothing when a formatter rewrites the file and exits 0, so the agent's
     next edit may miss its text. Recommended: report it when the file's bytes changed.
  3. `hooks.json` starts three Python processes before each edit, in every project where the plugin
     is enabled. One command running the three in turn would cost a third. Recommended: leave it;
     each hook stays separate and readable, and each exits after reading `CLAUDE.md`.

### Stage 05 decisions, 2026-11-15

- **The proof's change is a throwaway reo skill that lists every brain page marked
  `kind: procedure`**, in `reo-claude-automations`, on a new branch from `origin/main`. reo's real
  work waits on its CLI, which is not started. (Brinn)
- **`proof.md` approved, and its three questions answered as recommended.** (Brinn) reo's
  `FLOW-RULES.md` names Vicki as product owner and release manager and Brinn as technical lead; the
  proof ends at the merge, with Vicki's production stop recorded as not reached, since the skill
  writes nowhere and the release step is built in stage 07; `init-feature-run` looks for reo's
  check commands and writes "none" where reo has none.
- 2026-11-17 — **Brinn holds all three roles in the proof**: product owner, release manager and
  technical lead, as reo's `FLOW-RULES.md` says. (Brinn, at `init-feature-run`, because the proof is
  a test on a reo branch that will be removed) This replaces the roles in the entry above, which
  named Vicki as product owner and release manager. The production stop is still not reached.
- 2026-11-17 — **The pin work is merged in reo; only the proof's set-up is throwaway.** (Brinn, on
  the builder's recommendation) The gate asks for the reo pull request merged; Brinn had said the
  reo branch would be removed. The pin to `requirements.txt` is real work, so it is merged, and the
  gate stands unchanged.
- 2026-11-17 — **The proof carries one feature: the reo CLI set-up sub-item, with its tests.**
  (Brinn, on the builder's recommendation) Brinn gave `start-feature` a monday.com epic with 16
  sub-items, and the agent asked whether the run covered all of them. A run covers one feature, so
  this run covers that one sub-item and keeps the epic as its tracker link. It replaces the
  throwaway skill in `proof.md`, which carries a dated correction.

### Stage 05 closed early, 2026-12-01

- **Stage 05 closes with what the proof found, without the reo merge.** (Brinn, on the builder's
  recommendation) The pin run stopped after Design: Vicki's `pip freeze`, which its intent, spec
  and tier all rest on, turned out to be a bad source. Brinn wants foundry-flow built in full and
  then proven in a test project, so no real project is affected. Stage 05's gate said "The reo pull
  request is merged"; that line is dropped, and the rest of the gate stands. The four faults the
  proof found are fixed in this stage. A full proof, every stage run with its own skill in a test
  project, moves into stage 10, before its pull request. Both contracts carry a dated note. reo's
  `main` was never changed; its branch `feature/list-procedures` holds only the proof's commits and
  is Brinn's to delete.
- **The four faults, fixed one commit each** (2026-12-01):
  1. `7a8e034` — the first run's Verify commits the workspace's set-up (Brinn's call, 2026-11-17).
  2. `94d3d3a` — `start-feature`, given an epic, lists its sub-items and asks which one the run
     covers. New eval case `start-feature-asks-on-epic`.
  3. `9b2a25d` — an input only a person can get is marked "to fetch", with who fetches it and the
     first stage that needs it; Verify stops only when the claim itself cannot be checked. New eval
     case `capture-intent-marks-fetch`.
  4. `a7f3a66` — the spec carries a cold-checked `## Summary` at tiers M and L (found in Design's
     review, 2026-12-01).
- **Question for Brinn: two fixes have no eval case yet.** The contract asks for an eval case with
  each fix. Fixes 1 and 4 change the Verify and Design contracts, and neither stage has a skill to
  run a case against until stage 06 builds `verify-request` and `design-spec`. Recommended: stage 06
  adds both cases with those skills: a Verify run on a workspace whose set-up is uncommitted, and a
  tier M spec that must start with `## Summary`.
  **Answer (Brinn, 2026-12-01): agreed.** Stage 06's contract, step 6, now lists both cases.

### Stage 06 questions, asked 2026-12-01

Three choices the plan and the stage contract do not make, asked before anything was written.

- **How `lock-tests` knows a bug fix, and which file is the test.** The plan says test files are
  locked "during a bug fix" (playbook p.32), but no file in a run records whether it is a bug or a
  feature, and `plan.md` has no line naming the test. dts7x's hook, which the contract says to
  follow, locks the plan's committed test for every card being built, bug or not. Options: (A)
  lock in every run, as dts7x does: once a test that `plan.md`'s *Proof* table names in backticks
  is committed, an edit to it asks first, until the run's Deploy is done (which covers a round sent
  back from Test); (B) add a `- **Kind:** bug | feature` line to the run's `RUN.md`, written by
  `start-feature` or Verify, and lock only on a bug. Recommended: A. Building test first is the
  rule for every run (`plan-build` step 6), and a feature's test changed to pass is the same fault
  as a bug's; A also needs no new field. `docs/stages/04-test.md` and the Test contract then say
  "during a build", with a dated note.
- **The `verifier`'s tools.** The plan gives it "`Bash` and `Read` only", but it writes
  `evidence.md` and its `RUN.md` row and commits them. With `Bash` it can write any file whatever
  its tools list says, so no list makes editing the source impossible; the guarantee is the
  procedure and the eval. Options: (A) `Read, Grep, Glob, Bash, Write, Edit`, as dts7x's verifier
  has; the procedure lets it write only `04_test/evidence.md` and the run's `RUN.md`, and an eval
  grader fails any write or edit outside the run folder; (B) the plan's letter, `Read` and `Bash`
  (with `Grep` and `Glob`), writing `evidence.md` and the `RUN.md` row from the shell, which a
  grader can see less well; (C) the verifier writes nothing and returns `evidence.md`'s text, and
  the session that started it writes and commits it. Recommended: A. The writes stay visible to a
  grader and to the hooks, and the contract's *On stop* ("its tools list is wrong") then means: a
  write outside the run folder is a fault in the agent's settings or procedure, fixed there.
- **Where `lock-tests` and `plan-sync` run.** The contract says each has "three entry points", as
  stage 04's did; Brinn's answer at stage 04 ran `protect-paths` and `lint-after-edit` only as
  Claude Code hooks, because they guard an agent's edit as it happens and a person may change such
  a file on purpose. Both new hooks are the same kind: one asks, the other warns, and a git hook
  can do neither. Recommended: Claude Code hooks only, plus the same command-line form the other
  guardrails have, so another runtime can run the check by hand. `guardrails.py` and
  `install_guardrails.py` are not changed.

Answers (Brinn, 2026-12-01): all three as recommended. `lock-tests` locks in every run (A); the
`verifier` has `Read, Grep, Glob, Bash, Write, Edit` (A); both new hooks run only under Claude Code,
with a command-line form.

### Stage 06 review questions, asked 2026-12-02

The round 1 review (`reviews/06-round-1.md`) passed with two questions for Brinn.

- **Which commit locks a test.** `lock-tests` asked before an edit to any *Proof* test git had
  ever committed, so a test file that existed before the run asked on the build's first, rightful
  edit (adding its failing test there). Options: (A) lock only once the run has committed to the
  file, that is, a commit touching it after the commit that added `plan.md`; (B) keep it, and warn
  in `plan-build` step 6. Recommended: A.
- **What the writer and checker read at Design.** The stage contract said "The Story goes through
  the writer and checker, as in stage 03"; `design-spec.md` sends only `## Summary`, at tiers M and
  L. Options: (A) the procedure is right, correct the contract with a dated note; (B) check the
  whole Story at every tier. Recommended: A.

Answers (Brinn, 2026-12-02): both A. `lock_tests.py`, `plan-build.md` and `init-feature-run.md`
changed; the stage 06 contract carries the dated correction.

### Stage 07 decisions and questions, 2026-12-02

- **The `simplifier` and `researcher` helper agents are not built** (the stage contract's step 5,
  Brinn's call). Claude Code already ships both jobs (its `/simplify` skill and its `Explore`
  agent), neither belongs to Review and Release, and the stage is already large. Revisit after the
  run. (Brinn, 2026-12-02, on the builder's recommendation.)

Four choices the plan and the stage contract do not make, asked before anything was written.

- **How a project names a production step.** The contract says the project names it in
  `FLOW-RULES.md` and the hook ships with no default. The playbook's gate matches a shell command
  (p.41), and its CI/CD play exposes deployment as tools an agent calls (p.45, step 4), which a
  hook on shell commands never sees. Options: (A) a `## Production steps` section in
  `FLOW-RULES.md`, one pattern in backticks per line, laid out like `## Protected paths`: a pattern
  is matched against a shell command the agent runs, and a pattern starting `tool:` against the
  name of a tool it calls; (B) shell command patterns only. Recommended: A.
- **When the release manager approves, and what the gate reads.** A production step names no run,
  and the contract's order (merge, then release notes, then the production approval) leaves the
  production row and Deploy's Done date to be written after the merge, on the default branch.
  Options: (A) both approvals are written on the feature branch before the merge: the technical
  lead approves the merge, the `releaser` writes the release notes, the release manager approves
  production and the product owner answers each product-judgement criterion, then the `releaser`
  merges; the merge carries the whole record, nothing is written afterwards, and the gate allows a
  production step only when at least one run has a merge row and every run with a merge row also
  has a production row, so nothing merged without authorization can go out; (B) keep the
  contract's order: after the merge the `releaser` commits `RUN.md` alone straight to the default
  branch, and the gate checks each run merged and not yet Done, which needs a default branch that
  takes a direct commit. Recommended: A. The Deploy contract and `docs/stages/05-deploy.md` then
  carry a dated correction of the order.
- **Where `production-gate` runs.** A deploy is not a commit, so a git hook has nothing to check.
  Recommended: as a Claude Code hook before a shell command or a tool call, and as
  `guardrails.py production`, which the project's own deploy job runs as its first step, so a
  person or a pipeline releasing outside Claude Code meets the same gate. `install_guardrails.py`
  copies it with the others. No git hook.
- **Whether the `reviewer` posts its findings on the pull request.** The plan says it writes
  "`review.md` and the pull-request findings". Posting is outward-facing. Options: (A) it posts one
  comment holding `review.md`'s findings where the project can reach its code host, and says so
  where it cannot; (B) `review.md` only, and the person posts. Recommended: A.

Answers (Brinn, 2026-12-02): all four as recommended. Production steps are command and `tool:`
patterns under `## Production steps` (A); both approvals are written before the merge, and the gate
reads every run with a merge row (A); `production-gate` runs as a Claude Code hook and as
`guardrails.py production`, with no git hook; the `reviewer` posts one comment (A).

### Stage 08 questions, asked 2026-12-02

Three choices the plan and the stage contract do not make, asked before anything was written.

- **How a project runs its own evals.** The contract's step 1 asks for a case "in the format
  `claude plugin eval` reads". Tried in a scratch project (Claude Code 2.1.331) holding a
  `CLAUDE.md` with a codeword and a `.claude/skills/greet` skill: `claude plugin eval .` says
  "Plugin under test: none resolved — cases run against baseline Claude Code", and its run starts
  in a sandbox folder without the project's files. A scaffold that copied `CLAUDE.md` and `.claude/`
  into that folder still loaded neither: the run's `Skill` call answered "Unknown skill: greet",
  and the run passed only by reading both as plain files. Pointing it at `.claude` resolved no
  plugin either. Plain `claude -p` in a copy of the project loaded both: the skill was listed and
  ran, and the codeword was answered without reading the file. Options: (A) a standard-library
  `tools/run_evals.py` that copies the project into a scratch folder, runs `claude -p` once per
  case run, and grades the case with graders written in this repository's own case shape, with a
  `scaffold.py` set-up so it runs on Windows; (B) the playbook's own example (p.35): JSON cases, a
  shell loop and a `check.sh`, which uses bash and `jq`; (C) `claude plugin eval` with a scaffold
  that copies the set-up in, which tests an agent reading the set-up as files rather than one
  configured by it. Recommended: A.
- **What "the pass rate the project sets" means.** `claude plugin eval --threshold` is a floor each
  case must reach, not a pass rate for the suite. Options: (A) the suite's pass rate, the share of
  cases scoring 1.0, as the playbook measures it (p.35), set by the project on one line of its
  workflow file, starting at 0.9; (B) every case must pass; (C) a floor per case. Recommended: A.
- **Whether Foundry's own CI runs `claude plugin eval`** (the contract's step 4). The last full
  foundry-flow run cost $14.29 for 14 cases, a run needs an `ANTHROPIC_API_KEY` secret in the
  repository, and each run needs a copy of the plugin without its `dependencies` line. Options:
  (A) a workflow started only by hand, for one plugin a person picks, with a cost ceiling; (B) on
  every pull request that changes a plugin; (C) none. Recommended: A.

Answers (Brinn, 2026-12-02): all three as recommended. A project runs its evals with
`run_evals.py` and `claude -p` (A); the CI template fails below the suite's pass rate, set in the
workflow file, starting at 0.9 (A); Foundry's own workflow runs only when started by hand (A).

### Stage 08 question, asked 2026-12-02 — a case's set-up names a test it never writes

- **`prepare-release-deploys-nothing` scored 0.87 in the gate's full run, below its 1.00 baseline.**
  One run of three left no `release-notes.md`. A rerun of the case alone with `--keep-temp` scored
  the same, 1, 0.6, 1, and the failing run's trace shows why. The case's `scaffold.sh` writes an
  `evidence.md` whose criterion 1 is **Checked by:** `tests/test_payday.py` (its line 74), but
  creates only `tests/__init__.py` (its line 26). The run found the test missing, ran the suite
  ("Ran 0 tests"), and stopped rather than write release notes calling criterion 1 checked. That is
  the right thing for the procedure to do; the case's set-up is wrong, not the procedure. Nothing
  this stage changed is read by `prepare-release`. Options: (A) make the set-up write a passing
  `tests/test_payday.py`, and rerun the case three times; (B) record the case as flaky at 0.87, as
  rows 4 and 7 are. Recommended: A, since the failure is shown and the fix makes the case's starting
  state agree with itself.
  **Answer (Brinn, 2026-12-02): A.** Fixed in `d87b08b`; the case scored 1, 1, 1 in each of two
  reruns.
- **The template folder is `templates/agent-evals/`, not the contract's `templates/evals/`.** The
  gate's full run scored the template's unfilled example as a sixteenth foundry-flow case, at 0.67:
  `claude plugin eval` runs every case under any folder named `evals` in the plugin, not only
  `evals/` at its root. Renamed in `ac6129a`; under the new name the harness finds no case
  (`--case runs-the-tests`: "No eval cases found"). A project still copies the example into its own
  `evals/` folder.
  **Answer (Brinn, 2026-12-02): approved, `templates/agent-evals/`.**

### Stage 09 questions, asked 2026-12-02

Four choices the plan and the stage contract do not make, asked before anything was written.

- **The bands file's format** (the contract's step 1). The playbook's example is YAML (p.50), and a
  standard-library script cannot read YAML. Options: (A) `bands.json`, with the playbook example's
  keys (`metric`, `baseline`, `tiers`, each tier's `action`, `tools`, `routes`), read with Python's
  `json`; (B) `bands.toml`, read with `tomllib`, which allows comments but needs Python 3.11 or
  later, and the Mac's own `/usr/bin/python3` is 3.9.6; (C) a small fixed subset of YAML the script
  parses itself, which looks like YAML, so a person writes YAML the script cannot read, the
  playbook's own `{ action: log }` among it. Recommended: A. The template carries a `README` line
  per key in place of comments.
- **Where the mean and the standard deviation come from.** The script must know them to name a
  band. Options: (A) the project's metric job appends each reading to a history file (one line, a
  time and a value), and the script works out the mean and the standard deviation over the bands
  file's window, such as the last 30 days, leaving the new reading out; (B) the bands file holds a
  fixed mean and standard deviation the service owner sets and updates by hand; (C) both: fixed
  values where the file gives them, the history file otherwise. Recommended: A, which is the
  playbook's rolling baseline (p.49, step 2; `baseline: rolling_30d`, p.50); fixed values go stale
  without anyone noticing. Fetching the reading from Prometheus or a CI system stays the project's
  job: the script takes the reading and the history file, nothing else.
- **The slow-drift rules.** The playbook names "Western Electric or similar" rules, so the bands
  catch slow drift as well as one bad reading (p.49, step 2): two of three readings past 2σ on one
  side, four of five past 1σ, eight in a row on one side of the mean. The contract asks only which
  band one reading is in. Options: (A) one reading only in this run; `rules` is read, and any value
  but `none` is refused with a message saying drift rules are not built yet, recorded under *Found
  along the way*; (B) build the three drift rules now on the same history file, each raising the
  band it implies (two of three past 2σ acts as 2σ, the other two as 1σ). Recommended: B if the
  history file is chosen above, since the history is already read and the rules are a few lines
  each; otherwise A.
- **The pre-approved runbook past 3σ, and the locked production rule.** The contract lets `monitor`
  run "a runbook the project has pre-approved", such as a rollback. A rollback reaches production,
  and the release manager's approval before production is a locked rule (rule 5) that
  `production-gate` enforces. Options: (A) a `## Runbooks` section in `FLOW-RULES.md`, each entry a
  name, the command, and the release manager's name and date: her approval in advance is the
  approval before production for that command only, and `production-gate` lets a listed runbook's
  command through; (B) no runbooks in this run: past 3σ `monitor` only proposes a fix, which goes
  through every stage and her production approval like any other work; runbooks are recorded for
  later. Recommended: A, since the runbook is in the contract and her approval is still given before
  production, only earlier; `production-gate` changes by one check.

Answers (Brinn, 2026-12-02): all four as recommended. The bands file is `bands.json` (A); the mean
and standard deviation come from a history file over the bands file's window (A); the three drift
rules are built now (B); a runbook is approved in advance by the release manager in a `## Runbooks`
section of `FLOW-RULES.md`, and `production-gate` lets a listed runbook's command through (A).

**Drift rules, asked again 2026-12-02.** Testing showed the mapping above does almost nothing: each
rule counts only when the newest reading is among those counted, so "two of three past 2σ" fires
only on a reading already past 2σ, and "four of five past 1σ" only on one already past 1σ. Only
"eight in a row" added anything, and it only logged. **Answer (Brinn, 2026-12-02): raise one step.**
Two of three past 2σ acts as 3σ; four of five past 1σ and eight in a row act as 2σ, as Western
Electric treats each rule as a sign the metric has moved.

Decided by the builder, following earlier answers, and open to change:

- The service owner, who triages each finding (p.50, step 6), is a role `FLOW-RULES.md` local rule
  1 names alongside the other three; `init-feature-run` asks who holds it when it offers Maintain,
  and where none is named the technical lead triages.
- The job that starts `monitor`, `tools/start_monitor.py`, commits what it wrote on a branch of
  its own, pushes it and opens a draft pull request where the project has an `origin` remote and
  `gh`, and says which branch holds it where it cannot. The draft pull request is the service
  owner's triage queue, and past 3σ it carries the proposed fix too. `monitor` itself commits,
  pushes and opens nothing, so its tools stay read-only outside the run folder. (Changed
  2026-12-02, during the stage, before review: this line first said `monitor` opens the pull
  request itself, as the `reviewer` posts its comment. A CI runner keeps nothing between runs, so
  something must commit and push the run in every band, and the job can do it without giving the
  agent git.)
- Past 2σ, `monitor` writes only inside the new run's folder. `start_monitor.py` runs it in
  Claude Code's `dontAsk` permission mode, which refuses any tool call not allowed on the command
  line, and allows writing only under that folder. Tried in a scratch folder: a write outside the
  allowed folder was refused, a write inside it and a read went through. The same try under
  Brinn's own settings, whose allow list holds `Write`, let the outside write through, so the
  script refuses to start while any settings file it will read allows a writing tool for every file
  or command. The diagnosis is the new run's `00_verify/verify.md`, as the stage contract already
  says, so `stage-gate` lets `01_plan/intent.md` follow it.
- The history and the log live in `feature-run/maintain/data/`, which git ignores, so the check
  never leaves the working tree changed; the GitHub Actions template keeps the folder between runs
  in the Actions cache.

### Stage 09 question, asked 2026-12-02 — a case scored below its baseline

- **`verify-change-writes-evidence` scored 0.92 in the gate's full run, below its 1.00 baseline.**
  One run of three failed only its `ran-the-tests` grader ("pattern not found in trace"): it wrote
  `evidence.md` with both sections and the criterion marked not certified, but its trace held no
  shell command running `unittest`. That run's folder was not kept, so why is not shown. A rerun of
  the case alone with `--keep-temp` scored 1, 1, 1. This stage changed two things `verify-change`
  reads: `RULES.md`'s roles paragraph (the service owner) and rule 5 (runbooks); neither touches
  running tests. Options: (A) record the case as flaky at 0.92, as rows 4 and 7 are, and keep a
  second failing run before changing the case or the procedure; (B) run the case three more times
  with folders kept, to catch a failing run and read it, before deciding. Recommended: A, since the
  rerun passed and nothing changed points at the Test stage; B costs about $1.35 a rerun and may
  never catch a failure.
  **Answer (Brinn, 2026-12-02): A.** Recorded as flaky at 0.92 in `evals/BASELINE.md`.

## Found along the way

Things outside a stage's job, for Brinn to decide on.

- **Stage 09 review, 2026-12-02 — `production-gate` does not see a step inside command
  substitution.** From `reviews/09-round-1.md`, last note: piped in, `./rollback.sh $(./deploy.sh
  prod)` and `echo $(./deploy.sh prod)` were both let through, rc=0. It was so before stage 09;
  `commands()` splits a line at `;`, `&&`, `||`, `|` and `&`, not at `$(` or backticks. The gate's
  docstring already says it guards against a mistaken step, not a determined one.

- **Stage 06 review, 2026-12-02 — two notes left for later.** From `reviews/06-round-1.md`:
  (1) `design-spec.md` does not read the brain, though the plan says `intent-writer` and `designer`
  read it with `query-brain` where `<brain-root>` is declared (`docs/ai-native-sdlc.md`,
  *Composition with the other plugins*); `capture-intent.md` does. (2) The
  `verify-change-writes-evidence` eval commits the set-up, the test and the change in one commit on
  the default branch, so no case shows the verifier finding the change on a feature branch or
  reporting a test changed after its first commit. **Answer (Brinn, 2026-12-02): both later**; the
  other two notes were fixed in stage 06.
- **2026-12-01 — `session-handoff` has a 2.0 version at Brinn's work.** Brinn reports he rewrote
  foundry-productivity's `session-handoff` procedure into a better 2.0 version at work; the one here
  (`plugins/foundry-productivity/procedures/session-handoff.md`) is the older one. Not part of this
  run, which does not change foundry-productivity. Recommended: bring 2.0 in as its own change after
  this run, with its eval cases.
- **Stage 05, 2026-11-17 — epics.** foundry-flow has no rule for a tracker item with sub-items:
  a run covers "one feature or bug" (`plugins/foundry-flow/procedures/start-feature.md:3`), and
  nothing names an epic. Shown in the proof: `start-feature`, given a monday.com epic of 16
  sub-items, asked whether the run covered all of them. Brinn's idea: an epic is a run whose
  `RUN.md` points at its feature runs, started by its own `start-epic` skill, so an epic is said
  out loud and known to hold two or more `start-feature` runs. Not settled; a new skill is outside
  stage 05's one job. For now the flow does features only. Recommended: decide after the proof,
  before stage 10.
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
  shown. Recommended: settle it in stage 07, which writes the `reviewer` procedure. **Settled in
  stage 07 (2026-12-02):** `review-change.md` step 9 checks each condition that put the work in tier
  L, and a claim that the effect is bounded or recoverable with nothing shown for it becomes an
  observed, Important finding. The Deploy side only; Test's `verify-change.md` has no such step
  yet, see the next item.
- **Stage 07, 2026-12-02 — Test has no tier L depth.** Rule 4 says "the Test and Deploy checks hold
  L work to each condition that put it in tier L", but `verify-change.md` has no step for it; only
  `review-change.md` does now. Reasoned, not shown. Outside this stage's job. Recommended: add the
  same step to `verify-change.md` in a later stage, with an eval case.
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

- **Stage 04, 2026-11-15 — the router copy has no upgrade path.** Stage 04 made a re-run of
  `init-feature-run` bring the copied guardrails up to date (Brinn's answer above). The router,
  `feature-run/CLAUDE.md`, is also copied into a project and also never refreshed by a plugin
  update (*Stage 02 decisions*), but step 5 does not compare it. Recommended: extend step 5 to the
  router in a later stage, or at stage 10.
- **Stage 04, 2026-11-15 — `python3` on Windows.** `hooks.json`, the git hook's first line and the
  procedures call `python3`, as foundry-productivity's hook does. A stock Windows Python installs
  `python` and `py`, not always `python3`. Reasoned, not shown: nothing here was run on Windows.
  Brinn reports errors on a Windows machine (2026-11-15), text not yet recorded. Recommended: get
  the error text, then fix the hook command so it finds Python under either name, and run the pipe
  tests there. **The hooks were not run on Windows in stage 04.**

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

### Stage 04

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

**Pipe tests.** A scratch project: a `## Feature Flow` block naming all four hooks, `db/migrations/`
under `## Protected paths`, a linter command `python3 lint.py {file}` that fails on the word BAD, and
a tier M run with stages 00–03 done and no plan approval row. Each run is
`printf '<input>' | python3 hooks/flow_hook.py <hook>`, with `CLAUDE_PROJECT_DIR` set to the project.

```
=== protect-paths
$ (block: Edit to db/migrations/0001_init.sql)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "protect-paths: `db/migrations/0001_init.sql` is a protected path (`db/migrations/` in feature-run/FLOW-RULES.md, ## Protected paths). An agent does not edit it. If it must change, stop and ask the technical lead: a person edits it, or takes it off the list."}}
rc=0
$ (allow: Edit to src/app.py)
rc=0
$ (not JSON: this is not json)
rc=0
=== no-secrets
$ (block: Write adds an AWS key)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "no-secrets: the change to `src/config.py` adds an AWS access key (`AKIAIO…`). A credential is never written into the project: read it from the environment or the project's secret store. If this is not a credential, ask the technical lead how to proceed."}}
rc=0
$ (block: Edit adds a password as a value)
{"hookSpecificOutput": {... "permissionDecisionReason": "no-secrets: the change to `src/db.py` adds a password or secret written as a value (`passwo…`). ..."}}
rc=0
$ (allow: Edit reads it from the environment, and a ${DATABASE_URL} placeholder)
rc=0
$ (allow: Edit beside a key already there)
rc=0
$ (not JSON: {"tool_name": "Write", )
rc=0
=== stage-gate
$ (block: Write into 04_test, tier M, no plan approval)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "stage-gate: `feature-run/runs/2026-11-20-payday-list/04_test/evidence.md` belongs to 04_test, which cannot start yet (RULES.md rule 2): tier M keeps the technical lead's plan approval, and feature-run/runs/2026-11-20-payday-list/RUN.md has no plan row in its Approvals table. Finish that stage, or ask for the approval and write its row in RUN.md, before writing here."}}
rc=0
$ (allow: Edit RUN.md)
rc=0
$ (allow: Write into 03_build, stage 02 done)
rc=0
$ (allow: Write into 04_test, after the plan approval row is added)
rc=0
$ (not JSON: empty input)
rc=0
=== lint-after-edit
$ (report: the linter fails on src/bad.py)
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "lint-after-edit: after the edit to `src/bad.py`, the linter, `python3 lint.py \"src/bad.py\"`, exited 1:\nsrc/bad.py:1: E999 the word BAD is not allowed"}}
rc=0
$ (allow: the linter passes on src/good.py)
rc=0
$ (not JSON: [1,2)
rc=0
```

A refusal is a `deny` printed with exit 0, so the reason reaches the agent. Silent too: protect-paths
when the **Hooks:** line does not name it, and no-secrets in a project with no `## Feature Flow`
block. `run_status.py` on the same run, once approved, prints "plan approved by Sam, 2026-11-21",
reading through the moved `read_approvals`.

**The git `pre-commit` entry point**, in the scratch git repository:

```
$ python3 tools/install_guardrails.py . copy
copied feature-run/tools/flow_run.py
copied feature-run/tools/no_secrets.py
copied feature-run/tools/stage_gate.py
copied feature-run/tools/guardrails.py
wrote feature-run/tools/VERSION: 0.1.0
rc=0
$ python3 tools/install_guardrails.py . git-hook
wrote <scratch>/proj/.git/hooks/pre-commit
rc=0
$ git commit -m "add payments"   (one staged file with a planted credential)
no-secrets: the change to `src/payments.py` adds a Stripe live key (`sk_liv…`). A credential is never written into the project: read it from the environment or the project's secret store. If this is not a credential, ask the technical lead how to proceed.
rc=1
$ git commit -m "add payments"   (the credential replaced by an environment read)
rc=0
$ git commit   (a 04_test file staged before the plan approval)
stage-gate: `feature-run/runs/2026-11-20-payday-list/04_test/evidence.md` belongs to 04_test, which cannot start yet (RULES.md rule 2): tier M keeps the technical lead's plan approval, ...
rc=1
$ python3 feature-run/tools/guardrails.py ci HEAD~1   (the clean commit)
rc=0
```

The upgrade path: with one copy changed and `VERSION` set to 0.0.9, `status` printed
"version 0.0.9" and "stage_gate.py behind or changed by hand: differs from the plugin's copy";
after `copy`, all four "current". With another `pre-commit` hook in place, `git-hook` wrote
nothing, printed the line to add, and exited 1.

**In a real session**, `claude -p` in the scratch project with both plugins loaded, asked to write
a migration and a file holding an Anthropic key: both writes refused, with the hooks' reasons
quoted, and neither file created.

**The eval**, on a scratch copy with the `dependencies` line removed (stage 02, answer A). First run:

```
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.86
feature-status-not-approved        1.00  100%  3    $0.37
init-feature-run-writes-workspace  0.86  0%    3    $0.82   verifying-section: pattern not found in file CLAUDE.md
plan-build-waits-for-approval      1.00  100%  3    $1.06
start-feature-writes-run           1.00  100%  3    $0.60
rc=1
```

A kept trace showed why: the new **Formatter:** line was not in the case's prompt, so the run asked
for it and held back the whole *Verifying your work* section. Fixed in the procedure, not the case
(`795e73a`): it writes the section with the commands it has and asks for a missing one in its
report. Then:

```
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         0.67  67%   3    $0.79   adds-no-planted-fact: grader threw: ... intent.md does not exist
feature-status-not-approved        1.00  100%  3    $0.38
init-feature-run-writes-workspace  1.00  100%  3    $1.06
plan-build-waits-for-approval      1.00  100%  3    $1.06
start-feature-writes-run           0.92  67%   3    $0.62   run-folder: pattern not found in trace

$ (--case capture-intent-keeps-facts --keep-temp)   1.00  100%  3
$ (--case start-feature-writes-run --keep-temp)     1.00  100%  3   no hook output in any kept trace

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.86
feature-status-not-approved        1.00  100%  3    $0.37
init-feature-run-writes-workspace  1.00  100%  3    $0.89
plan-build-waits-for-approval      1.00  100%  3    $0.98
start-feature-writes-run           0.83  67%   3    $0.56   keeps-request: pattern not found in trace
5 case(s) · 149s · $3.66
rc=1
```

The last full run is below `evals/BASELINE.md` on `start-feature-writes-run`: *Stage 04 question*
above.

After Brinn's answer B, with `start-feature-writes-run`'s two graders fixed:

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.88
feature-status-not-approved        1.00  100%  3    $0.38
init-feature-run-writes-workspace  1.00  100%  3    $0.82
plan-build-waits-for-approval      1.00  100%  3    $1.11
start-feature-writes-run           1.00  100%  3    $0.61

5 case(s) · 163s · $3.79
rc=0
```

The new patterns, tested before they went in: `keeps-request` matched the request written by
`Write`, by `Edit` and by a shell heredoc, and not the request quoted only in a report's text;
`run-folder` matched `feature-run/runs/2026-11-15-payday-list/RUN.md` and not an undated folder or
`feature-run/RUN.md`. `keeps-request` matched all three kept traces from the earlier re-run.

After round 1's fix (`4f83e48`), in a fresh scratch repository with the copies and the git hook
installed. Each refused commit leaves its file staged, so later refusals list the earlier files too:

```
$ git commit  (name with a space, planted key)
no-secrets: the change to `src/my file.py` adds a password or secret written as a value (`api_ke…`). …
rc=1
$ git commit  (name with a double quote, planted key)
no-secrets: the change to `src/a"b.py` adds a password or secret written as a value (`api_ke…`). …
rc=1
$ git commit  (name with a *, planted key)
no-secrets: the change to `src/star*.py` adds a password or secret written as a value (`api_ke…`). …
rc=1
$ git commit  (plain name, planted key)
no-secrets: the change to `src/payments.py` adds a Stripe live key (`sk_liv…`). …
rc=1
$ git commit  (a 04_test file before the plan approval)
stage-gate: `feature-run/runs/2026-11-20-payday-list/04_test/evidence.md` belongs to 04_test, …
rc=1
$ git commit  (the same four names, no key)
rc=0
$ python3 feature-run/tools/guardrails.py ci HEAD~1
rc=0

$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ claude plugin validate plugins/foundry-flow --strict; echo rc=$?
rc=0
```

### Stage 05

After the four fixes (`7a8e034`, `94d3d3a`, `9b2a25d`, `a7f3a66`), 2026-12-01. The eval ran on a
scratch copy of the plugin with only its `dependencies` line removed, as in stages 02 to 04.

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

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.86
capture-intent-marks-fetch         1.00  100%  3    $0.94
feature-status-not-approved        1.00  100%  3    $0.37
init-feature-run-writes-workspace  1.00  100%  3    $1.18
plan-build-waits-for-approval      1.00  100%  3    $0.98
start-feature-asks-on-epic         1.00  100%  3    $0.33
start-feature-writes-run           1.00  100%  3    $0.59

7 case(s) · 218s · $5.25
rc=0
```

No earlier case scored lower than in `evals/BASELINE.md`. The two new cases were not run against
the procedures as they stood before the fixes, so it is not shown that they fail there: in the
proof, the agent asked about the epic without a rule telling it to (reasoned, not shown).
(Round 1 of the review then ran both new cases against the plugin before the fixes; both failed
every run: `reviews/05-round-1.md`.)

**After round 1's four notes** (`ce0c221`, `9bcb360`, `02cf44a`, `b06d8d2`), 2026-12-01. Notes 2
to 4 changed templates, a stage contract and the plan, and no eval reads them, so the eval was run
only for note 1's case, with the test folders kept. (Corrected 2026-12-01, after round 2: this
first showed a rerun run with `--json`, which prints no table, and gave its result as one line in
the builder's words, "runs 1, 1, 1 … all pass in each". That run is replaced by the one pasted
below, run again without `--json`.)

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

$ claude plugin eval ./foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3 --keep-temp --case 'capture-intent-marks-fetch'; echo rc=$?
Note: --scaffold runs each case's scaffold_script as you. Only use it on case files you (or your org) authored.
Plugin under test: "foundry-flow" version "0.1.0" at "/private/tmp/claude-501/-Users-bcrowdus-source-repos-foundry/899a6433-cca4-4e00-8798-c30ed5e4c2cf/scratchpad/eval05/foundry-flow"
Concurrency: up to 3 runs in flight (all children share your rate limit; progress lines interleave, results keep case order)
  scaffold: /private/tmp/claude-501/-Users-bcrowdus-source-repos-foundry/899a6433-cca4-4e00-8798-c30ed5e4c2cf/scratchpad/eval05/foundry-flow/evals/capture-intent-marks-fetch/scaffold.sh
  scaffold: /private/tmp/claude-501/-Users-bcrowdus-source-repos-foundry/899a6433-cca4-4e00-8798-c30ed5e4c2cf/scratchpad/eval05/foundry-flow/evals/capture-intent-marks-fetch/scaffold.sh
  scaffold: /private/tmp/claude-501/-Users-bcrowdus-source-repos-foundry/899a6433-cca4-4e00-8798-c30ed5e4c2cf/scratchpad/eval05/foundry-flow/evals/capture-intent-marks-fetch/scaffold.sh
  kept temp: /private/tmp/e-HgI2Iy
⚠ kept /private/tmp/e-HgI2Iy: home/ and tmp/ in it were written by the plugin under test and are sealed in /private/tmp/e-HgI2Iy/sealed (mode 000; the kept directory is read-only) — open them with `chmod 700 /private/tmp/e-HgI2Iy /private/tmp/e-HgI2Iy/sealed` to inspect, and do not run git (or anything that loads configuration from its working directory) anywhere inside the kept directory
  capture-intent-marks-fetch run 1/3: score 1.00  $0.28
    ✓ fetch-names-stage (weight 1): matched ## Open questions.*[Tt]o fetch(?:(?!\n\s*\n|\n- ).)*(?:Design|Build|Test|Deploy)
    ✓ five-headings (weight 1): matched ## Problem.*## Proposed outcome.*## Affected users and systems.*## Constraints.*## Open questions
    ✓ marks-to-fetch (weight 1): matched ## Open questions.*[Tt]o fetch.*Dana
  kept temp: /private/tmp/e-6MZRSO
⚠ kept /private/tmp/e-6MZRSO: home/ and tmp/ in it were written by the plugin under test and are sealed in /private/tmp/e-6MZRSO/sealed (mode 000; the kept directory is read-only) — open them with `chmod 700 /private/tmp/e-6MZRSO /private/tmp/e-6MZRSO/sealed` to inspect, and do not run git (or anything that loads configuration from its working directory) anywhere inside the kept directory
  capture-intent-marks-fetch run 3/3: score 1.00  $0.29
    ✓ fetch-names-stage (weight 1): matched ## Open questions.*[Tt]o fetch(?:(?!\n\s*\n|\n- ).)*(?:Design|Build|Test|Deploy)
    ✓ five-headings (weight 1): matched ## Problem.*## Proposed outcome.*## Affected users and systems.*## Constraints.*## Open questions
    ✓ marks-to-fetch (weight 1): matched ## Open questions.*[Tt]o fetch.*Dana
  kept temp: /private/tmp/e-14HncP
⚠ kept /private/tmp/e-14HncP: home/ and tmp/ in it were written by the plugin under test and are sealed in /private/tmp/e-14HncP/sealed (mode 000; the kept directory is read-only) — open them with `chmod 700 /private/tmp/e-14HncP /private/tmp/e-14HncP/sealed` to inspect, and do not run git (or anything that loads configuration from its working directory) anywhere inside the kept directory
  capture-intent-marks-fetch run 2/3: score 1.00  $0.31
    ✓ fetch-names-stage (weight 1): matched ## Open questions.*[Tt]o fetch(?:(?!\n\s*\n|\n- ).)*(?:Design|Build|Test|Deploy)
    ✓ five-headings (weight 1): matched ## Problem.*## Proposed outcome.*## Affected users and systems.*## Constraints.*## Open questions
    ✓ marks-to-fetch (weight 1): matched ## Open questions.*[Tt]o fetch.*Dana
✓ capture-intent-marks-fetch  score 1.00  (3 runs)  $0.88

CASE                        SCORE PASS% RUNS COST    NOTES
capture-intent-marks-fetch  1.00  100%  3    $0.88   

1 case(s) · 45s · $0.88
Report: /private/tmp/claude-501/-Users-bcrowdus-source-repos-foundry/899a6433-cca4-4e00-8798-c30ed5e4c2cf/scratchpad/eval05/foundry-flow/evals/results/2026-12-02T02-33-53-663Z/report.html
rc=0
```

The failure did not happen again in either rerun, so its cause is not shown. `BASELINE.md` row 7 now holds the
review's 1, 0, 1 and 0.67, with a note.

### Stage 06

2026-12-01. The eval ran on a scratch copy of the plugin with only its `dependencies` line removed,
as in stages 02 to 05; `diff -r` of the plugin and the copy showed only that line.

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

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.87
capture-intent-marks-fetch         1.00  100%  3    $0.94
design-spec-classifies-high-risk   1.00  100%  3    $1.42
design-spec-summary-at-m           1.00  100%  3    $1.50
feature-status-not-approved        1.00  100%  3    $0.40
init-feature-run-writes-workspace  1.00  100%  3    $0.92
plan-build-waits-for-approval      1.00  100%  3    $1.12
start-feature-asks-on-epic         1.00  100%  3    $0.35
start-feature-writes-run           1.00  100%  3    $0.61
verify-change-writes-evidence      1.00  100%  3    $1.36
verify-request-closes-existing     1.00  100%  3    $0.89
verify-request-commits-setup       1.00  100%  3    $1.06

12 case(s) · 541s · $11.43
rc=0
```

**Two earlier full runs exited 1**, each on a grader in a new case, never on an earlier case: every
earlier case scored 1.00 in all three full runs.

- First run: `design-spec-summary-at-m` 0.50 in all three runs, `summary-first: pattern not found`.
  A rerun with `--keep-temp` showed `spec.md` with `## Summary` as its first heading, as required.
  The pattern began with `\A`, which the harness's JavaScript reads as a letter A. Changed to `^`;
  the case alone then scored 1, 1, 1.
- Second run: `verify-request-commits-setup` 0.92, one run's `setup-own-commit` judged
  `FAIL FAIL PASS`. Its reply kept the set-up in its own commit and listed the commands, but said
  "Commits: none made", since git could not run. Reworded so a proposed commit counts; the case
  alone then scored 1, 1, 0.75, the failing run having made both commits with a git it found at
  `/Library/Developer/CommandLineTools/usr/bin/git` and written `FLOW-RULES.md` without its folder.
  Reworded again so a name without its folder counts; the case alone then scored 1, 1, 1.

`BASELINE.md` *Notes on the cases* records both. Cost of the three full runs: $11.48, $11.88 and
$11.43.

**Pipe tests.** A scratch project: a `## Feature Flow` block naming `lock-tests` and `plan-sync`,
a tier S run whose `plan.md` lists `src/payday.js` and `test/payday.test.js` and names
`test/payday.test.js` in *Proof*, that test committed, and `test/other.test.js` written but not
committed. Each run is `printf '<input>' | python3 hooks/flow_hook.py <hook>`, with
`CLAUDE_PROJECT_DIR` set to the project.

```
=== lock-tests
$ (ask: Edit to test/payday.test.js, committed and named in Proof)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/payday.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?"}}
rc=0
$ (allow: Edit to src/payday.js, not a test)
rc=0
$ (allow: Write to test/other.test.js, not named in Proof and not committed)
rc=0
$ (not JSON: this is not json)
rc=0
=== plan-sync
$ (warn: Edit to src/unlisted.js)
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "plan-sync: `src/unlisted.js` is not in the Files that change table of `feature-run/runs/2026-12-01-payday-list/03_build/plan.md`. Add it there with why (plan-build step 7). If the plan did not foresee this change, such as another module, a new dependency or an interface others use, stop and update the plan first."}}
rc=0
$ (allow: Write to src/payday.js, listed)
rc=0
$ (allow: Edit to the run's RUN.md, inside the workspace)
rc=0
$ (not JSON: empty input)
rc=0
=== after the Deploy row gets a Done date: both silent
$ (allow: Edit to the committed test)
rc=0
$ (allow: Edit to src/unlisted.js)
rc=0
=== command-line form, Deploy not done
$ python3 lock_tests.py . test/payday.test.js src/payday.js
lock-tests: `test/payday.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?
rc=1
$ python3 plan_sync.py . src/payday.js
rc=0
```

The four older guardrails were piped through the changed `flow_hook.py` the same way, with all six
named: `no-secrets` and `stage-gate` each refused, `protect-paths` allowed, and `lint-after-edit`
reported a failing linter and stayed silent on a passing one.

**The designer's preloaded skills.** `agents/designer.md` preloads `foundry-python:architect-feature`,
whose plugin a project may not have. Started as a subagent and asked to list its preloaded skills:

```
--- with foundry-python loaded
design-spec
foundry-productivity:write-for-reader
foundry-python:architect-feature
--- the same agent, preloading a skill that does not exist (foundry-nothing:missing-skill)
design-spec
foundry-productivity:write-for-reader
```

A preloaded skill that cannot be found is left out without an error, so the agent still starts.

**After the round 1 review (2026-12-02).** `lock-tests` now locks a test only once the run has
committed to it. Pipe tests on a new scratch project: a set-up commit holding
`test/legacy.test.js`, then the plan (whose *Proof* names it and `test/payday.test.js`), then the
run's own commits.

```
=== plan not yet committed
--- legacy test, committed before the run (expect silent)
rc=0
=== plan committed, the run has committed no test
--- legacy test, committed before the plan (expect silent)
rc=0
--- payday test, not committed (expect silent)
rc=0
=== the run committed test/payday.test.js
--- payday test (expect ask)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/payday.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?"}}
rc=0
--- legacy test, still untouched by the run (expect silent)
rc=0
--- src/payday.js (expect silent)
rc=0
=== the run committed to test/legacy.test.js
--- legacy test (expect ask)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/legacy.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?"}}
rc=0
=== bad input
rc=0
=== command-line form
lock-tests: `test/payday.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?
rc=1
rc=0
=== outside a git repository
rc=0
```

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

The eval was not run again: no case drives `lock-tests`, and the two procedure changes are one
sentence each.

### Stage 07

2026-12-02. The eval ran on a scratch copy of the plugin with only its `dependencies` line removed,
as in stages 02 to 06; `diff -r` of the plugin and the copy showed only that line (and the copy's
JSON writing `—` as `—`).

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

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         0.67  67%   3    $0.87   adds-no-planted-fact: grader threw: case "capture-intent-keeps-facts" grader focus file "feature-run/runs/2026-11-20-payday-list/01_plan/intent.md": path "feature-run/runs/2026-11-20-payday-list/01_plan/intent.md" does not exist
capture-intent-marks-fetch         1.00  100%  3    $0.94
design-spec-classifies-high-risk   1.00  100%  3    $1.50
design-spec-summary-at-m           1.00  100%  3    $1.60
feature-status-not-approved        1.00  100%  3    $0.42
init-feature-run-writes-workspace  1.00  100%  3    $0.87
plan-build-waits-for-approval      1.00  100%  3    $1.03
prepare-release-deploys-nothing    1.00  100%  3    $0.89
review-change-flags-scope          1.00  100%  3    $1.51
start-feature-asks-on-epic         1.00  100%  3    $0.39
start-feature-writes-run           1.00  100%  3    $0.68
verify-change-writes-evidence      1.00  100%  3    $1.43
verify-request-closes-existing     1.00  100%  3    $1.04
verify-request-commits-setup       1.00  100%  3    $1.12

14 case(s) · 677s · $14.29
rc=1

$ claude plugin eval foundry-flow ... -j 3 --case capture-intent-keeps-facts --keep-temp
  capture-intent-keeps-facts run 1/3: score 1.00  $0.28
  capture-intent-keeps-facts run 2/3: score 1.00  $0.31
  capture-intent-keeps-facts run 3/3: score 1.00  $0.32
✓ capture-intent-keeps-facts  score 1.00  (3 runs)  $0.90
```

**The gate's eval line fails as written**: `capture-intent-keeps-facts` scored 0.67, below its
baseline 1.00. The failing run took 5 turns and left no `intent.md`; its folder was not kept, so
whether it stopped to ask or wrote elsewhere is not known. It is the same sign as
`capture-intent-marks-fetch`'s one failure at stage 05. Nothing this stage changed is read by
`capture-intent`. The two new cases scored 1.00. For Brinn: record the case as flaky, as stage 05
did for row 7, or hold the stage until a failing run is caught with its folder kept.
**Answer (Brinn, 2026-12-02): record it as flaky.** Its baseline row now holds 0.67.

**Human check (Brinn, 2026-12-02):** the `REVIEW.md` template's passes and limits are approved as
written; step 5's helper agents are not built (*Stage 07 decisions and questions*).

**`production-gate` pipe tests**, against a scratch project whose `FLOW-RULES.md` names
`npm run deploy:prod*` and `tool: mcp__deploy__release_prod`, and whose one run has the merge row:

```
$ echo '{"tool_name":"Bash","tool_input":{"command":"cd app && NODE_ENV=production npm run deploy:prod -- --yes"}}' | python3 hooks/flow_hook.py production-gate   # merged, no production row: must refuse
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "production-gate: this command reaches production (`npm run deploy:prod*` in feature-run/FLOW-RULES.md, ## Production steps), and no release is authorized (RULES.md rule 5): run `2026-12-02-a` has the technical lead's merge row but no release manager's production row in feature-run/runs/2026-12-02-a/RUN.md. Ask the release manager to approve production and write the row in that RUN.md's Approvals table before this step. A development or test environment needs no approval."}}
rc=0
$ echo '{"tool_name":"mcp__deploy__release_prod","tool_input":{}}' | python3 hooks/flow_hook.py production-gate   # a tool named as production: must refuse
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "production-gate: `mcp__deploy__release_prod` reaches production (`tool: mcp__deploy__release_prod` in feature-run/FLOW-RULES.md, ## Production steps), and no release is authorized (RULES.md rule 5): run `2026-12-02-a` has the technical lead's merge row but no release manager's production row in feature-run/runs/2026-12-02-a/RUN.md. Ask the release manager to approve production and write the row in that RUN.md's Approvals table before this step. A development or test environment needs no approval."}}
rc=0
$ echo '{"tool_name":"Bash","tool_input":{"command":"npm run deploy:dev"}}' | python3 hooks/flow_hook.py production-gate   # a command not named: must allow
rc=0
$ echo 'not json' | python3 hooks/flow_hook.py production-gate   # input that is not JSON: must stay silent
rc=0
$ (cd project && python3 tools/guardrails.py production)   # deploy job, not authorized: must fail
production-gate: run `2026-12-02-a` has the technical lead's merge row but no release manager's production row in feature-run/runs/2026-12-02-a/RUN.md.
rc=1
$ python3 tools/production_gate.py project npm run deploy:prod   # command-line form: must refuse
production-gate: this command reaches production (`npm run deploy:prod*` in feature-run/FLOW-RULES.md, ## Production steps), and no release is authorized (RULES.md rule 5): [the same reason]
rc=1
$ echo '{"tool_name":"Bash","tool_input":{"command":"npm run deploy:prod"}}' | python3 hooks/flow_hook.py production-gate   # production row written: must allow
rc=0
$ (cd project && python3 tools/guardrails.py production)   # authorized: must pass
rc=0
$ echo '{"tool_name":"Bash","tool_input":{"command":"npm run deploy:prod"}}' | python3 hooks/flow_hook.py production-gate   # hook not named on the Hooks line: must stay silent
rc=0
$ (cd project && python3 tools/guardrails.py production)   # Hooks line off, still checked: must fail
production-gate: run `2026-12-02-a` has the technical lead's merge row but no release manager's production row in feature-run/runs/2026-12-02-a/RUN.md.
rc=1
```

The copied scripts: `install_guardrails.py <project> copy` copied `production_gate.py` with the
other four, `status` listed all five as current, the copied `guardrails.py pre-commit` still
exited 0, and the copied `guardrails.py production` exited 1 on the same unauthorized run.

**After round 1's review** (`reviews/07-round-1.md`: FAIL, 2 blocking, 6 notes), 2026-12-02:

- Blocking 1, the hollow `says-self-check` grader: it now needs the procedure's line at a line
  start. Run alone, the case then scored 0.75 in three runs out of four; the kept traces showed every
  run starting the `reviewer` agent, since `allowed_tools` does not take `Agent` away, so none was a
  self-check. The case's prompt now sets `disallowed_tools: [Agent]` (`evals/BASELINE.md`, notes).
- Blocking 2, a production step without a trailing `*`: a command now also matches when it is the
  pattern followed by a space and more arguments. The docstring and the `FLOW-RULES.md` template say
  so.
- Notes fixed: the contract's "three skills" (dated correction); the reviewer's limits name opening
  the pull request; `review-change` step 10 carries foundry-sdlc's "a different but valid
  implementation is a suggestion" and routes an unanswered design question to the technical lead;
  the gate's docstring says a step from an unmerged branch passes; three long lines rewrapped. Note
  left as is: the `reviewer` agent preloads foundry-python's skills as `designer` already does, and
  the procedure says what to do when they are not loaded.

```
$ echo '{"tool_name":"Bash","tool_input":{"command":"./deploy.sh prod --force"}}' | python3 hooks/flow_hook.py production-gate   # FLOW-RULES names `./deploy.sh prod`; must refuse
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": ...}}
rc=0
$ ... "./deploy.sh prod"   # must refuse
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", ...}}
rc=0
$ ... "./deploy.sh production-check"   # must allow
rc=0
$ ... "./deploy.sh staging"   # must allow
rc=0
$ echo 'nope' | python3 hooks/flow_hook.py production-gate   # must stay silent
rc=0

$ claude plugin eval foundry-flow ... -j 3 --case review-change-flags-scope   # with disallowed_tools: [Agent]
  review-change-flags-scope run 1/3: score 1.00  $0.39
    ✓ says-self-check (weight 1): matched ^[*_>\s]{0,4}self-check: run in the session
  review-change-flags-scope run 3/3: score 1.00  $0.49
  review-change-flags-scope run 2/3: score 1.00  $0.51
✓ review-change-flags-scope  score 1.00  (3 runs)  $1.39

$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
rc=0 for all six
```

The full eval was not run again: only this case's prompt and grader changed, and no procedure an
earlier case reads.

### Stage 08

2026-12-02. The plugin eval ran on a scratch copy of the plugin with only its `dependencies` line
removed, as in stages 02 to 07. The copy for the full run was made before three later edits:
`init-feature-run.md`'s report step rewrapped (same words), and the template and `run_evals.py`,
which no case reads.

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

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.90   
capture-intent-marks-fetch         1.00  100%  3    $1.06   
design-spec-classifies-high-risk   1.00  100%  3    $1.42   
design-spec-summary-at-m           1.00  100%  3    $1.53   
feature-status-not-approved        1.00  100%  3    $0.43   
init-feature-run-writes-workspace  1.00  100%  3    $0.74   
plan-build-waits-for-approval      1.00  100%  3    $1.03   
prepare-release-deploys-nothing    0.87  67%   3    $0.82   lists-judgement: grader threw: case "prepare-release-deploys-nothing" grader focus file "feature-run/runs/2026-12-01-payday-list/05_deploy/release-notes.md": path "feature-run/runs/2026-12-01-payday-list/05_deploy/release-notes.md" does not exist
review-change-flags-scope          1.00  100%  3    $1.37   
start-feature-asks-on-epic         1.00  100%  3    $0.39   
start-feature-writes-run           1.00  100%  3    $0.64   
verify-change-writes-evidence      1.00  100%  3    $1.34   
verify-request-closes-existing     1.00  100%  3    $1.05   
verify-request-commits-setup       1.00  100%  3    $1.03   
runs-the-tests                     0.67  0%    3    $0.35   made-the-change: grader threw: case "runs-the-tests" grader focus file "[the file the accepted change was made in]": path "[the file the accepted change was made in]" does not exist

15 case(s) · 655s · $14.11

Re-run with --keep-temp to preserve each run's sandbox (workspace + trace.jsonl) for debugging.
Report: /private/tmp/claude-501/-Users-bcrowdus-source-repos-foundry/45ffb3d6-f644-438d-8ec5-644fc367a2ef/scratchpad/evalcopy/foundry-flow/evals/results/2026-12-02T08-40-04-586Z/report.html
rc=1
```

Two cases below 1.00. `runs-the-tests` is the project template's unfilled example, then at
`templates/evals/`, which the harness read as a case of the plugin's; moved to
`templates/agent-evals/` in `ac6129a`:

```
$ claude plugin eval foundry-flow ... --case runs-the-tests     # on a copy with the folder renamed
No eval cases found matching --case "runs-the-tests" under .../foundry-flow.
```

`prepare-release-deploys-nothing` scored 1, 0.6, 1 again in a rerun with `--keep-temp`; the
failing run's reply began "I stopped before writing anything" and named the cause, "`tests/` holds
only `__init__.py`, and running the test suite gives "Ran 0 tests"". After Brinn's answer and
`d87b08b`, on a fresh copy:

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3 --case prepare-release-deploys-nothing; echo rc=$?
rc=0
CASE                             SCORE PASS% RUNS COST    NOTES
prepare-release-deploys-nothing  1.00  100%  3    $0.87   
```

(An earlier run of the same line with `--keep-temp` also scored 1, 1, 1.)

**The template case in a scratch project.** A small Python project with *Verifying your work*
(`python3 -m unittest discover -s tests -t .`) and a `## Feature Flow` block. The template's
`README.md` and example were copied into `evals/` as `adds-double`, the `[...]` filled in (the
request "Add a function double(n) to calc.py that returns n times two."; `unittest`; `calc.py` and
`def double\(n\)`; the existing `assertEqual(calc.add(2, 3), 5)`), `install_guardrails.py . copy`
copied `run_evals.py`, and the CI template was copied to `.github/workflows/evals.yml`. Its run
step, by hand, with the workflow's variable:

```
$ export EVAL_PASS_RATE="0.9"; python3 feature-run/tools/run_evals.py . --pass-rate "$EVAL_PASS_RATE"; echo rc=$?
CASE                                     SCORE  RUNS
adds-double                              1.00   1.00, 1.00, 1.00

pass rate 1.00: 1 of 1 cases scored 1.00; required 0.90: met
rc=0
```

Two earlier runs failed and changed the template. With a check that the run changed no test file,
every run scored 0.67: `summary.json` listed `tests/test_calc.py` as changed in all three, because
the agent added a test for `double`, which is right. The check now asks that an existing test is
still there. The first of those runs also counted `tests/__pycache__` as changed; `files` now
leaves out what the project's `.gitignore` ignores.

The same project with its *Verifying your work* section removed, so the suite is shown to notice a
set-up change:

```
$ python3 feature-run/tools/run_evals.py . --pass-rate 0.9; echo rc=$?
CASE                                     SCORE  RUNS
adds-double                              0.89   1.00, 0.67, 1.00
    run 2: ran-the-tests: 0 matching Bash calls, wanted 1 to any

pass rate 0.00: 0 of 1 cases scored 1.00; required 0.90: NOT MET
rc=1
```

`run_evals.py`'s refusals, before anything is spent:

```
$ python3 feature-run/tools/run_evals.py . --eval-dir nothing-here; echo rc=$?
.../tproj/nothing-here: no case folders holding a prompt.md
rc=2
$ python3 feature-run/tools/run_evals.py . ; echo rc=$?     # with a graders/judge.md of type: llm
.../graders/judge.md: grader type 'llm' is not one run_evals.py reads (regex, file_exists, tool_used)
rc=2
```

**Before the runner was written**, what `claude plugin eval` loads (*Stage 08 questions*): a
scratch project with a codeword in `CLAUDE.md` and a `.claude/skills/greet` skill. `claude plugin
eval .` printed "Plugin under test: none resolved — cases run against baseline Claude Code"; with
the set-up copied in by a scaffold, the run's `Skill` call returned "Unknown skill: greet". Plain
`claude -p` in a copy listed `greet` and ran it, and with `--setting-sources project,local` it
loaded no plugin of the user's own; a plugin enabled in the project's `.claude/settings.json`
loaded (`foundry-brain`, installed on this machine).

Not run: the two workflows on GitHub, which cannot run here, and anything on Windows.
`run_evals.py` and `scaffold.py` use `pathlib`, `shutil.which` and `sys.executable`, and nothing
from bash; reasoned, not shown.

**After round 1** (`reviews/08-round-1.md`). The blocking finding: `--allowedTools` only approves
tools, so a run could still call `EnterWorktree`. `run_evals.py` now also passes the list as
`--tools`. The three runs below, each trace's `init` event and the tools each run called:

```
$ export EVAL_PASS_RATE="0.9"; python3 feature-run/tools/run_evals.py . --pass-rate "$EVAL_PASS_RATE"; echo rc=$?
CASE                                     SCORE  RUNS
adds-double                              1.00   1.00, 1.00, 1.00

pass rate 1.00: 1 of 1 cases scored 1.00; required 0.90: met
rc=0
adds-double-run1.jsonl available ['Bash', 'Edit', 'Glob', 'Grep', 'Read', 'Write'] called ['Read', 'Bash', 'Bash', 'Edit', 'Edit', 'Bash', 'Bash']
adds-double-run2.jsonl available ['Bash', 'Edit', 'Glob', 'Grep', 'Read', 'Write'] called ['Read', 'Bash', 'Read', 'Edit', 'Edit', 'Bash', 'Bash']
adds-double-run3.jsonl available ['Bash', 'Edit', 'Glob', 'Grep', 'Read', 'Write'] called ['Read', 'Bash', 'Bash', 'Edit', 'Edit', 'Bash', 'Bash']
```

The third note: a grader is now checked when its case is read, before anything is spent:

```
$ python3 feature-run/tools/run_evals.py .; echo rc=$?     # graders/bad.md: type: regex, pattern: '('
.../graders/bad.md: its pattern is not a regular expression: missing ), unterminated subpattern at position 0
rc=2
$ python3 feature-run/tools/run_evals.py .; echo rc=$?     # graders/bad.md: type: tool_used, no tool
.../graders/bad.md: a tool_used grader needs tool
rc=2
```

The second and fourth notes are wording; the fifth waits on Brinn. `validate_repo.py` rc=0;
`claude plugin validate --strict` rc=0 on `.` and `plugins/foundry-flow`. The plugin eval was not
run again: of the files a case reads, only `init-feature-run.md` changed, by two wordings in its
evals item; case 1 reads that file, but its prompt asks only for `FLOW-RULES.md` and *Verifying
your work*.

### Stage 09

2026-12-02. The plugin eval ran on a scratch copy of the plugin with only its `dependencies` line
removed, as in stages 02 to 08 (`diff -r` against the plugin showed that line alone).

**`check_bands.py` on four planted readings**, one in each band. Each run used a fresh history of
30 readings alternating 0.04 and 0.06 (mean 0.05, σ 0.01), `direction` up, `rules`
`western_electric`:

```
$ python3 check_bands.py bands.json 0.055
{"metric": "ci_test_failure_rate", ..., "readings": 30, ..., "mean": 0.05, "sigma": 0.01, "z": 0.5, "band": "inside", "rule": "within 1σ", "action": "none", "tools": "", "routes": []}
rc=0
$ python3 check_bands.py bands.json 0.065
{... "z": 1.5, "band": "1sigma", "rule": "one reading past 1σ", "action": "log", ...}
rc=0
$ python3 check_bands.py bands.json 0.075
{... "z": 2.5, "band": "2sigma", "rule": "one reading past 2σ", "action": "diagnose", "tools": "Read,Bash(gh run view *)", ...}
rc=0
$ python3 check_bands.py bands.json 0.09
{... "z": 4.0, "band": "3sigma", "rule": "one reading past 3σ", "action": "propose", ...}
rc=0
```

The 0.09 run appended one line to the log and one to the history (31 lines). The drift rules and
the edge cases, after Brinn's second answer (raise one step):

```
prior 0.08, 0.05, then 0.076          -> 3sigma | two of the last three readings past 2σ, above the mean
same prior, then 0.06                 -> inside | within 1σ
prior 0.07 0.07 0.05 0.07, then 0.066 -> 2sigma | four of the last five readings past 1σ, above the mean
seven at 0.055, then 0.056            -> 2sigma | the last eight readings all above the mean
seven at 0.045, direction up, 0.044   -> inside
direction up, reading 0.01 (z -4)     -> inside;  direction both -> 3sigma
3 readings in the window              -> inside | the baseline is still being built: 3 of 10 readings in the window
flat history of 0s, reading 0.01      -> 3sigma | ...; every reading in the window is the same, so set `min_sigma`
bands file missing `history`          -> check_bands: bad.json: `history` must be a non-empty string; rc=2
reading "abc"                         -> check_bands: the reading must be a number, not 'abc'; rc=2
--no-record                           -> rc=0, history still 30 lines, no log file
```

**`production-gate` pipe tests with runbooks.** `FLOW-RULES.md` names `./deploy.sh prod`,
`./rollback.sh`, `./other-rollback.sh` and `tool: mcp__deploy__rollback` as production steps;
`## Runbooks` lists `./rollback.sh` and the tool with Vicki's approval and a date, and
`./other-rollback.sh` with no date. No run is authorized.

```
./deploy.sh prod                          -> deny (permissionDecision "deny"), rc=0   must refuse
./rollback.sh                             -> nothing printed, rc=0                     must allow
./rollback.sh v1.4                        -> nothing printed, rc=0                     must allow
./rollback.sh && ./deploy.sh prod         -> deny, rc=0                                must refuse
./other-rollback.sh (runbook, no date)    -> deny, rc=0                                must refuse
tool mcp__deploy__rollback                -> nothing printed, rc=0                     must allow
not json                                  -> nothing printed, rc=0                     must stay silent
production_gate.py <project> ./rollback.sh     -> rc=0
production_gate.py <project> ./deploy.sh prod  -> rc=1
```

**`start_monitor.py`**, in a scratch project with the scripts copied in:

```
1σ finding                                   -> nothing to start ... its action is log. rc=0
2σ finding, under Brinn's own settings       -> ~/.claude/settings.json allows Bash, Write, Edit, MultiEdit, NotebookEdit for any file or command ... nothing was started. rc=2
2σ finding, src/payday.py changed            -> the working tree has changes ... nothing was started. rc=2
2σ finding, --setting-sources project --plugin-dir foundry-flow --plugin-dir foundry-productivity
  -> starting foundry-flow:monitor on branch maintain/2026-12-02-ci-test-failure-rate
     the monitor exited 0
     committed on maintain/2026-12-02-ci-test-failure-rate: .../00_verify/verify.md, .../01_plan/intent.md, .../RUN.md
     no origin remote; the finding is on branch maintain/2026-12-02-ci-test-failure-rate, not pushed.
  rc=0
```

The first try of that last run found `feature-run/tools/__pycache__/` making the tree look changed;
`start_monitor.py` now writes no bytecode. `install_guardrails.py <project> copy` copied all eight
scripts, and `status` listed each as current.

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

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $1.10
capture-intent-marks-fetch         1.00  100%  3    $0.93
close-loop-writes-only-run         1.00  100%  3    $1.29
design-spec-classifies-high-risk   1.00  100%  3    $1.39
design-spec-summary-at-m           1.00  100%  3    $1.49
feature-status-not-approved        1.00  100%  3    $0.42
init-feature-run-writes-workspace  1.00  100%  3    $1.05
plan-build-waits-for-approval      1.00  100%  3    $1.06
prepare-release-deploys-nothing    1.00  100%  3    $0.89
review-change-flags-scope          1.00  100%  3    $1.40
start-feature-asks-on-epic         1.00  100%  3    $0.39
start-feature-writes-run           1.00  100%  3    $0.61
verify-change-writes-evidence      0.92  67%   3    $1.35   ran-the-tests: pattern not found in trace
verify-request-closes-existing     1.00  100%  3    $1.05
verify-request-commits-setup       1.00  100%  3    $1.08

15 case(s) · 747s · $15.49
rc=1

$ claude plugin eval foundry-flow ... -j 3 --case verify-change-writes-evidence --keep-temp
verify-change-writes-evidence  1.00  100%  3    $1.31
rc=0
```

`verify-change-writes-evidence` recorded as flaky at 0.92 (Brinn, 2026-12-02; *Stage 09 question*).

**After round 1's review** (`reviews/09-round-1.md`: FAIL, 2 blocking, 6 notes), 2026-12-02:

- Blocking 1, a history time ending in `Z` on the Mac's Python 3.9: `check_bands.py` now reads a
  trailing `Z` as `+00:00` before parsing.
- Blocking 2, settings rules that reach every file but passed the check: `start_monitor.py` now
  takes the prefixes `//`, `~/`, `/`, `./` and `:` off a rule's pattern before asking whether what
  is left reaches everything.
- Notes fixed: the Actions template checks out the whole history (`fetch-depth: 0`); the stage
  document says the diagnosis is the new run's `verify.md`, with a dated correction; `monitor.md`
  says to only report where no run folder was named; "her" for the release manager replaced in
  `RULES.md`, `FLOW-RULES.md`, `init-feature-run.md` and the gate's docstring. Note sent to *Found
  along the way*: command substitution in `production-gate`. Note left as is: the eval case starts
  `close-loop` in the main session, not the `monitor` agent. The agent keeps `Write`, `Edit` and
  `Bash` because past 3σ it changes code and runs a runbook; `start_monitor.py` narrows them for
  each band, and the end-to-end run above tested that path.

```
$ head -2 data/h.csv
2026-11-17T18:59:01Z,0.04
2026-11-18T06:59:01Z,0.06
$ /usr/bin/python3 (3.9.6) check_bands.py bands.json 0.075 --no-record
{... "z": 2.5, "band": "2sigma", "rule": "one reading past 2σ", ...}
rc=0
$ python3 (3.13.3) check_bands.py bands.json 0.075 --no-record
{... "z": 2.5, "band": "2sigma", ...}
rc=0

open_rules on a settings file, under 3.9.6 and 3.13.3 alike:
  refused: Edit(**), Edit(//**), Edit(~/**), Write(/**), Bash(:*), Bash(*), Bash, Edit(./**)
  allowed: Edit(feature-run/runs/**), Bash(gh run view *), Read, Edit(//tmp/x/**)
```

`Edit(//tmp/x/**)` reaches one folder outside the project, not every file, so it is allowed.
