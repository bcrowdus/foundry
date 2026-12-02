# Stage 06 review, round 2 — range 6e69066..804ddee

Verdict: PASS — 0 blocking, 0 notes

Reviewed 2026-12-02 by `foundry-reviewer`. Round 1 passed with no blocking finding and two
questions for Brinn; this round checks the lines the one fix commit changed, and raises no new
notes, as `reviewer.md` says for a later round.

**Brinn's answers** (`RUN.md`, *Stage 06 review questions, asked 2026-12-02*): both A. The lock
holds only once the run has committed to the test; the stage contract's Story sentence is corrected
with a dated note.

**The changed lines.**

- `plugins/foundry-flow/tools/lock_tests.py:40-54`: `committed()` now finds the commit that added
  `plan.md` (`git log --diff-filter=A -1 -- <plan>`) and asks only when a commit touching the test
  lies in `<that commit>..HEAD`. No plan commit, or git not runnable, means not locked, so the hook
  stays silent rather than blocking. `question()` skips a build whose plan path cannot be made
  relative (`:65-66`). The docstring (`:13-20`) states the new rule with the date and Brinn's name.
- `plugins/foundry-flow/procedures/plan-build.md:81` and `init-feature-run.md:74`: one sentence
  each, saying the lock starts when the run commits the test. Plain words; no ruled-out term.
- `docs/flow-run/stages/06_design_and_verify/CONTEXT.md:27-30`: the dated correction quotes the
  old sentence and gives the reason. It matches `design-spec.md` step 9 as written.

Nothing under `plugins/foundry-sdlc/` changed. No skill, agent, eval case or other procedure step
changed.

## Gate, as run here

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ claude plugin validate plugins/foundry-flow --strict; echo rc=$?
rc=0
```

The eval was not run again here: the fix changed no skill, no procedure step, no eval case and no
grader, and no case drives `lock-tests`. Round 1's run (12 cases at 1.00, rc=0) stands for the
files that reach an eval.

**Pipe tests**, on round 1's scratch project: a set-up commit holding `plan.md` (its *Proof* names
`test/payday.test.js::lists` and `test/legacy.test.js`) and `test/legacy.test.js`; then the run's
commit of `test/payday.test.js`; `test/other.test.js` written, not committed. Each line is
`printf '<input>' | python3 hooks/flow_hook.py lock-tests` with `CLAUDE_PROJECT_DIR` set.

```
--- allow: Edit test/legacy.test.js (committed with the plan, before the run's own test commit)
rc=0, silent                                       ← round 1 asked here; the fix
--- ask: Edit test/payday.test.js (committed after the plan)
{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/payday.test.js` is the committed test for run `2026-12-01-payday-list` (feature-run/runs/2026-12-01-payday-list/03_build/plan.md, Proof). A build does not change its own test to make the change pass: a test that must change goes back to the plan, and is said in RUN.md. Edit it anyway?"}}
rc=0
--- allow: Write test/other.test.js (uncommitted)   rc=0, silent
--- allow: Edit src/payday.js                        rc=0, silent
--- bad input: "nope"                                rc=0, silent
--- bad input: empty stdin                           rc=0, silent
=== the run then commits a change to test/legacy.test.js
--- ask: Edit test/legacy.test.js
{"hookSpecificOutput": {... "permissionDecision": "ask", "permissionDecisionReason": "lock-tests: `test/legacy.test.js` is the committed test for run `2026-12-01-payday-list` (...). Edit it anyway?"}}
rc=0
=== command-line form, both tests now committed by the run
$ python3 lock_tests.py . test/legacy.test.js test/payday.test.js
(one question per file)
rc=1
```

The hook asks for a test the run has committed to, allows a test committed before the run until
the run commits to it, allows every other file, and exits 0 silent on input it cannot read.

## Findings

None. Round 1's two questions are answered and the fix does what the answers say.
