# 04_test — show each acceptance criterion holds

One job: check the change against every acceptance criterion and write what was seen. The
`verifier` agent does it, in a fresh context that did not build the change, and fixes nothing.

## Inputs

- The run's `RUN.md`, `02_design/spec.md` (its acceptance criteria) and `03_build/plan.md` (its
  Proof section)
- The change: the commits on the feature's branch
- foundry-flow's `RULES.md`, the project's `FLOW-RULES.md`, and the evidence template,
  `evidence.md`, which ships with the framework

**Do not load** the building session's conversation or its notes. The check must not take on the
assumptions that produced the code (rule 9).

## Process

1. **For each acceptance criterion**, run what proves it: the test, the command, the query, the
   screenshot comparison. Write what was run and what came back, unfiltered, with its exit code.
2. **A product-judgement criterion is not certified.** List it for the product owner, who decides it
   at the production approval (rules 5 and 6).
3. **Mark each finding** observed, reproduced or reasoned (rule 10). Only an observed or reproduced
   finding blocks; a reasoned one says what would show it.
4. **Run the build, the tests and the linter** on the change as committed.
5. **Write `04_test/evidence.md`** from the template, with the round number.
6. **Route by what was found** (rule 10):

   | Round | A blocking finding |
   | :-: | :-- |
   | 1 | Goes back to Build |
   | 2 or 3 | Goes to a council of three fresh agents, each given the finding and the change. Each votes fix or accept on each finding, weighing whether a real input ever reaches it; two of three decides. Write each vote in `RUN.md`. All accepted: the round passes. Any fix: back to Build |
   | 4 | No council. Write a `## Summary` (rule 11) and a decision request for the technical lead, and stop |

7. **Record and commit.** Write the round and its result in the stage 04 row of `RUN.md`, then
   commit `evidence.md` and `RUN.md` by explicit path (rule 8).

## Outputs

- `runs/<run>/04_test/evidence.md`
- `runs/<run>/RUN.md`: the stage 04 row, and any council votes

## Gate

- Every objective criterion has evidence: what was run and what came back.
- Every product-judgement criterion is listed for the product owner.
- No blocking finding is open, or the council accepted each one.
- The build, the tests and the linter pass.
- `evidence.md` and `RUN.md` are committed.

## Human check

None: tests are never a stop (rule 4). After round 4, the technical lead decides each finding still
open.

## On stop

- **A criterion cannot be checked as written** (the spec names no way to check it, or the check
  needs something out of reach). Mark it not checked, with why, and send it back to Design as a
  finding; do not invent a check.
- **A test changed after its first commit.** The test is locked during the build: report it as an
  observed finding rather than running the changed test as proof. (Corrected 2026-12-01, Brinn:
  this said "During a bug fix, a test file changed"; the lock applies to every run.)
