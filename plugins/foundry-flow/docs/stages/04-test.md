# Stage 04 — Test

**Purpose.** Show, with evidence, that each acceptance criterion holds, using a checker that did not
build the change (p.29–33).

**Who does what.**

- The `verifier` agent runs in a fresh context, with tools to run commands and read files only. It
  reports and fixes nothing (p.29). The verdict "is not colored by the assumptions that produced
  the code" (p.29, 31; [RULES.md](../../RULES.md) rule 9).
- It reads the acceptance criteria in `spec.md`, the Proof section of `plan.md`, and the change. For
  each criterion it runs what proves it and writes what it saw.
- It marks every finding observed, reproduced or reasoned; only a shown one blocks (rule 10).
- A blocking finding sends the work back to Build for a fix commit, then a fresh `verifier` runs
  again. In rounds 2 and 3 a council of three fresh agents first votes fix or accept on each
  finding, weighing whether a real input reaches it; after round 4 an open finding goes to the
  technical lead (rule 10).
- During a bug fix the test files are locked, so a test cannot be changed to pass (p.32).
- A product-judgement criterion is not certified here. It is listed for the product owner, who
  decides it at the production approval (rule 6).

**The file it writes.** `evidence.md`: each acceptance criterion, with what was run and what was
seen, and anything that did not match.

**Its gate.** `evidence.md` is committed; every objective criterion has evidence; the build, the
tests and the linter pass (p.33). Tests are never a person's stop: the flow runs on to Deploy.
