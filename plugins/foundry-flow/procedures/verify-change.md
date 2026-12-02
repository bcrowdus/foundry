# verify-change — the Test stage: show each acceptance criterion holds

Do stage 04, Test, for one run: check the change against every acceptance criterion in a context
that did not build it, write what was run and what came back, and route the run by what was found.
The checker reports and fixes nothing. foundry-sdlc's QA role is merged in here.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block, and the build, test and lint commands in its *Verifying your work*
  section.
- What the person said: the run to work on, by its folder name, or nothing when only one run is
  waiting at Test.
- The stage contract: the project's own copy at `feature-run/stages/04_test/CONTEXT.md` if there is
  one, otherwise the framework's
  [templates/feature-run/stages/04_test/CONTEXT.md](../templates/feature-run/stages/04_test/CONTEXT.md).
  The contract names everything else to read.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.
- The framework's [evidence template](../templates/stage-files/evidence.md).

## Steps

1. **Find the run** and read its `RUN.md`. If the person named no run and more than one waits at
   Test, list them and ask which.
2. **Check that Build is done** (rule 2): the stage 03 row has a Done date, and `03_build/plan.md`
   exists. If either is missing, stop and say which. Do not do Build's work here.
3. **Check in a context that did not build the change** (rule 9). Where this session wrote any of
   the change's commits, start the `verifier` agent in a fresh context and give it only the run's
   folder name; do not pass on the building session's notes or reasoning. Where no fresh context
   can be started, go on, and write "self-check: run in the session that built the change; it does
   not clear the stage" at the top of `evidence.md` and in the stage 04 row.
4. **Work out the round.** Round 1 is the first `evidence.md`. Each time a round sends the work back
   to Build and Build commits a fix, the next check is the next round. Read the stage 04 row and
   the council votes in `RUN.md` for the round before.
5. **Find the change**: the commits on the feature's branch since it left the default branch, read
   with `git log` and `git diff` from their common ancestor.
6. **For each acceptance criterion** in `spec.md`, run what its **Checked by:** line and the *Proof*
   table of `plan.md` name. Write each command with its output unfiltered and its exit code, as
   `<command>; echo rc=$?`. Where the project has browser automation and the criterion is about
   what a screen does, use it and record what it showed.
   - **A product-judgement criterion is not certified** (rule 6). List it for the product owner,
     who decides it at the production approval, and write "not certified" under *Holds*.
   - **A criterion that cannot be checked as written** (no way named, or the way needs something out
     of reach) is marked not checked, with why, and sent back to Design as a finding. Do not invent
     a check.
7. **Check that the test was not changed to pass.** For each test the *Proof* table names, read its
   history on the branch (`git log --follow -- <file>`). The test is committed alone before the
   change; where a later commit on the branch changed it, write an observed finding naming the
   commit, and do not count that test as proof.
8. **Run the build, the tests and the linter** the *Verifying your work* section names, on the
   change as committed. Write each command, what it returned, and its exit code. A section that
   names no such command, or says "none", is written as such.
9. **Mark each finding** observed, reproduced or reasoned (rule 10). Only an observed or reproduced
   finding blocks. A reasoned finding is a note, and says what would show it.
10. **Write `04_test/evidence.md`** from the template, with the round number. Write nothing else in
    the project except the run's `RUN.md`: the checker fixes nothing, and a file it changed would be
    part of the change it is checking.
11. **Route by what was found** (rule 10):

    | Round | A blocking finding |
    | :-: | :-- |
    | 1 | The work goes back to Build |
    | 2 or 3 | A council of three fresh agents, each given the finding and the change, votes fix or accept on each finding, weighing whether a real input ever reaches it; two of three decides. Write each vote in `RUN.md` *Decisions*. All accepted: the round passes. Any fix: back to Build |
    | 4 | No council. Write a `## Summary` at the top of `evidence.md` (rule 11) and a decision request for the technical lead in `RUN.md`, and stop |

    At round 4, write the summary with foundry-productivity's write-for-reader procedure, by name:
    the source is `evidence.md`; the reader is the technical lead. Where write-for-reader cannot
    run, because foundry-productivity is not loaded or no fresh context can be started from here,
    keep the summary you wrote as a draft, **do not imitate the check**, and write "summary not
    cold-checked" in the stage 04 row, so it is checked before the technical lead is asked.

    Where this check runs as the `verifier` agent and cannot start the council itself, return the
    blocking findings to whoever started it, which starts the council and writes the votes.
12. **Record and commit.** Write the stage 04 row in `RUN.md`: the round, its result, and, when no
    blocking finding is open, the date under Done. Then commit `04_test/evidence.md` and `RUN.md` by
    explicit path (rule 8): read `git status`, stage those two paths by name, re-read the staged
    diff, then commit. Never stage broadly.
13. **Report** in plain words: each criterion and whether it holds, each finding with its mark, any
    product-judgement criterion listed for the product owner, the round's result, and where the run
    goes next: Deploy on a pass, Build on a fix, the technical lead after round 4.

## What the verifier never does

- **Fix anything**: the code, a test, the plan or the spec. A fault is a finding.
- **Certify a product-judgement criterion**, whatever it read or clicked through.
- **Write outside the run folder.** It writes `04_test/evidence.md` and the run's `RUN.md`, and
  nothing else.

## On stop

Follow the contract's *On stop*. A changed test during the build is a finding, not proof. A check
that fails outside the files `plan.md` lists is run on the commit before the change, before it is
blamed on the change: a check already failing there is its own run, not this one's finding.
