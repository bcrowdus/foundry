# Stage 06 review, round 1 — range 5ddbb87..6e69066

Verdict: PASS — 0 blocking, 6 notes

Reviewed 2026-12-02 by `foundry-reviewer`, in a fresh context. Read: the stage contract, the plan
(`docs/ai-native-sdlc.md`, the stage table and *Composition with the other plugins*), `RUN.md`
*Decisions* (the three stage 06 questions and Brinn's answers), the root `AGENTS.md`, every changed
file in full, and the foundry-sdlc sources the stage copies from (`procedures/architect.md`,
`procedures/qa.md`, `docs/sdlc/work-items.md`, `docs/sdlc/quality-and-risk.md`).

**The contract.** Every output exists: three skills, three agents, six procedures (the Verify
pair was added to this stage on 2026-11-15), `lock_tests.py` and `plan_sync.py` with their
`flow_hook.py` and `hooks.json` entries, the changed `init-feature-run`, `PROCEDURES.md` listing
all fourteen procedures, five eval cases, `BASELINE.md`, and the stage 06 row. Nothing under
`plugins/foundry-sdlc/` changed (`git diff --stat 5ddbb87..6e69066` lists no file there). The
three deviations from the plan — the verifier's tools, the lock in every run, the hooks running
only under Claude Code — are each a recorded decision with Brinn's answer in `RUN.md` *Stage 06
questions*, and the plugin documents that said otherwise carry dated corrections
(`docs/stages/04-test.md:8-13` and `:21-24`; `templates/feature-run/stages/04_test/CONTEXT.md:61-63`).

**Copied, not changed.** `design-spec.md` keeps the Architect's packet: smallest change, out of
scope, one to four criteria each with how it is checked and its kind, risk with the reason, no
invented product behaviour, no implementation. Where it departs from `architect.md` step 5 (a
Product Owner decision request and stop on High-risk work), the contract asks for it: High-risk
sets tier L and goes on (*On stop*). `verify-change.md` keeps QA's rules: run the objective checks
and record what came back, browser automation where the project has it, a design question goes
back to Design, never certify a subjective outcome. QA step 4 (reclassify High-risk on product
judgement) is replaced by rule 6, Brinn's decision of 2026-11-15.

**The tiers and the procedures.** No `${CLAUDE_PLUGIN_ROOT}` path and no sibling path in any
changed portable file (grep over the range's `procedures/`, `docs/`, `templates/`, `tools/`
files: no match). The three `SKILL.md` and three agent files hold settings and one pointer line
each. No procedure names a Claude Code tool or slash command.

**Plain language.** No word `plain-language.md` rules out in the changed files; every hit on
`copy` is the file-copy sense.

## Gate, as run here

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

The eval ran on a scratch copy of the plugin with its `dependencies` block removed, as every
stage since 02 has (Brinn, 2026-11-15); `diff -r` of the plugin and the copy showed only that
block (and the em-dashes in `description` re-encoded as `—`, which is the same text).

```
$ claude plugin eval <scratch>/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.88
capture-intent-marks-fetch         1.00  100%  3    $0.96
design-spec-classifies-high-risk   1.00  100%  3    $1.54
design-spec-summary-at-m           1.00  100%  3    $1.45
feature-status-not-approved        1.00  100%  3    $0.39
init-feature-run-writes-workspace  1.00  100%  3    $0.94
plan-build-waits-for-approval      1.00  100%  3    $0.99
start-feature-asks-on-epic         1.00  100%  3    $0.35
start-feature-writes-run           1.00  100%  3    $0.62
verify-change-writes-evidence      1.00  100%  3    $1.37
verify-request-closes-existing     1.00  100%  3    $0.99
verify-request-commits-setup       1.00  100%  3    $0.99

12 case(s) · 548s · $11.47
rc=0
```

No case scores lower than `evals/BASELINE.md`; `capture-intent-marks-fetch`, recorded flaky at
0.67, scored 1.00 here.

**Pipe tests.** A scratch project: `## Feature Flow` naming all six hooks; one run with
`03_build/plan.md` whose *Files that change* lists `src/payday.js`, `test/payday.test.js` and the
pattern `src/lib/*`, and whose *Proof* names `test/payday.test.js::lists`, `test/legacy.test.js`
and a cell with no backticks ("the product owner, at the production approval"); Deploy not done.
`test/legacy.test.js` committed in the set-up commit, before the plan; `test/payday.test.js`
committed alone afterwards; `test/other.test.js` written and not committed. Each line is
`printf '<input>' | python3 hooks/flow_hook.py <hook>` with `CLAUDE_PROJECT_DIR` set.

```
=== lock-tests
--- ask: Edit test/payday.test.js (committed, named in Proof as test/payday.test.js::lists)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/payday.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?"}}
rc=0
--- ask: Write to the same file by absolute path
(the same output)
rc=0
--- ask: Edit test/legacy.test.js (named in Proof, committed before the run, never touched by it) — see note 1
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/legacy.test.js` is the committed test for run `2026-12-01-payday-list` (...). Edit it anyway?"}}
rc=0
--- allow: Edit src/payday.js                                   rc=0, silent
--- allow: Write test/other.test.js (not in Proof, uncommitted) rc=0, silent
--- allow: tool_name Bash                                       rc=0, silent
--- allow: path outside the project (/tmp/test/payday.test.js)  rc=0, silent
--- bad input: "this is not json"                               rc=0, silent
--- bad input: empty stdin                                      rc=0, silent
--- bad input: a JSON array                                     rc=0, silent
--- bad input: tool_input a string                              rc=0, silent
=== plan-sync
--- warn: Edit src/unlisted.js
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "plan-sync: `src/unlisted.js` is not in the Files that change table of `feature-run/runs/2026-12-01-payday-list/03_build/plan.md`. Add it there with why (plan-build step 7). If the plan did not foresee this change, such as another module, a new dependency or an interface others use, stop and update the plan first."}}
rc=0
--- warn: Edit CLAUDE.md at the project root                    (the same shape) rc=0
--- allow: Write src/payday.js (listed)                         rc=0, silent
--- allow: Edit src/lib/deep/helper.js (pattern src/lib/*)      rc=0, silent
--- allow: Edit test/legacy.test.js (a Proof test)              rc=0, silent
--- allow: Edit the run's RUN.md (inside the workspace)         rc=0, silent
--- bad input: empty stdin                                      rc=0, silent
--- bad input: "nope"                                           rc=0, silent
=== Hooks line without lock-tests and plan-sync: both silent    rc=0, rc=0
=== Deploy row given a Done date: both silent                   rc=0, rc=0
=== command-line form
$ python3 lock_tests.py . test/payday.test.js src/payday.js    prints the question; rc=1
$ python3 plan_sync.py . src/unlisted.js src/payday.js         prints the warning; rc=1
$ python3 plan_sync.py . src/payday.js                          rc=0
$ python3 lock_tests.py .                                       usage line; rc=2
=== the older guardrails through the changed flow_hook.py
--- no-secrets refuses a planted AWS key                         deny; rc=0
--- stage-gate refuses a write into 04_test/ before Build done   deny; rc=0
--- protect-paths allows with no Protected paths section         rc=0, silent
```

Every hook blocks or asks what it must, allows what it must, and exits 0 silent on input it
cannot read.

## Findings

- note — **`lock-tests` locks a test file from the moment the plan names it, when the file was
  committed before the run.** Shown above: `test/legacy.test.js` was committed in the set-up
  commit and the run has not written to it, yet the hook asks. `committed()` checks only that git
  has any commit touching the file (`plugins/foundry-flow/tools/lock_tests.py:37-45`). dts7x's
  hook, which the contract says to follow, requires the commit message to name the card, so a
  pre-existing test is not locked until the fix's own test commit. Under `plan-build` step 6 the
  developer must edit an existing test module to add the failing test, so for every run that
  extends an existing test file the first legitimate edit asks, and the question loses its
  meaning. Brinn's answer A says "once a test ... is committed", which reads either way; see
  *For Brinn*. A fix the builder could make without a new decision: count only a commit after the
  plan's commit, or a commit whose message names the run folder.
- note — **The plan still carries the two sentences the stage corrected elsewhere.**
  `docs/ai-native-sdlc.md:184` says the verifier has "`Bash` and `Read` only" and "Test files
  locked during a bug fix (p.32)". The plugin's `04-test.md` and the Test contract got dated
  corrections; the plan did not. Stage 02 set the precedent of correcting the plan in place with a
  dated note (`docs/ai-native-sdlc.md:162-164`, `:170-173`). The plan is not in this stage's
  *Outputs*, so this is a note.
- note — **The contract says the Story goes through the writer and checker; the procedure sends
  only the Summary, at tiers M and L.** `docs/flow-run/stages/06_design_and_verify/CONTEXT.md:27`:
  "The Story goes through the writer and checker, as in stage 03."
  `plugins/foundry-flow/procedures/design-spec.md:65-73` runs write-for-reader on `## Summary`
  only, and at tier S nothing in `spec.md` is cold-checked. The procedure follows the later
  decision (rule 4: "The product owner reads no spec"; rule 11 covers what a person reviews),
  and the contract sentence is older than that decision, so I read it as stale rather than as a
  rule the stage broke. See *For Brinn*.
- note — **The verifier cannot run the writer and checker for its round 4 summary.**
  `verify-change.md:64` says round 4 writes a `## Summary` for the technical lead (rule 11, which
  requires the writer and cold checker). `agents/verifier.md:4-7` preloads only `verify-change`
  and has no `Agent` tool, while `designer.md:8` and `request-verifier.md:8` preload
  `foundry-productivity:write-for-reader` and their procedures say what to do when it cannot run
  (`design-spec.md:69-72`, `verify-request.md:47-49`). `verify-change.md` has no such sentence.
  Reasoned: no run reached round 4 here.
- note — **The plan's composition with foundry-brain is not in `design-spec.md`.**
  `docs/ai-native-sdlc.md:249`: "`intent-writer` and `designer` read the brain with `query-brain`
  for context" where `<brain-root>` is declared. `capture-intent.md:37` mentions the brain;
  `design-spec.md` does not (grep: no match). The stage contract's *Process* names only the
  foundry-python composition, so this may be deferred on purpose; it is recorded here so it is not
  lost.
- note — **The `verify-change` eval does not exercise steps 5 and 7.**
  `evals/verify-change-writes-evidence/scaffold.sh:173-174` commits the set-up, the test and the
  change in one commit on the default branch. `verify-change.md:35` finds the change as "the
  commits on the feature's branch since it left the default branch", and `:46-49` expects the test
  "committed alone before the change". Neither shape exists in the scaffold, so the case cannot
  show the verifier finding the change that way or reporting a test changed after its first
  commit. The four graders it has all passed and check what the contract asks; this is about what
  is not covered.

## For Brinn

1. **`lock-tests` and a test file that existed before the run** (note 1). Your answer A locks a
   test "once it is committed". Did you mean committed by this run, as dts7x's hook requires, or
   ever committed? If the former, the hook needs a narrower check (a commit after the plan's, or
   one whose message names the run); if the latter, the behaviour shown above is as decided and
   `plan-build` step 6 should warn the developer that the first edit to an existing test module
   will ask.
2. **The Story and the writer** (note 3). Should the stage 06 contract's sentence "The Story goes
   through the writer and checker, as in stage 03" be corrected with a dated note, now that the
   product owner reads no spec and rule 11 puts the cold check on the Summary? Or do you want the
   Story cold-checked at every tier regardless?
