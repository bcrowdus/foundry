---
status: accepted
---

# Expected inputs are tested first, and edge cases are fixed only where they matter

**Date.** Decided 2026-12-30.

**Context.** In `foundry-flow`, any finding that could be reproduced and broke a promise was a bug, and was fixed without asking. A test set up for the purpose can reproduce almost anything. In this repository's first drop, rare cases got code, the code had faults of its own, and the drop went back to Spec three times.

**Decision.** The intent says what inputs are expected and what should come out. These are tested first, and failures are fixed. Any other input is an edge case, fixed only where it is likely or harmful enough to matter. An edge case that could lose data, change a live system without saying, give a wrong result that looks right or open a security hole is the person's to decide. The agent decides the rest and lists them.

**Why.** Reproducing a fault shows that it can be made to happen, not that it will. Saying what is expected gives the reviews and the person the same thing to judge by. This would change if drops under the rule let real faults through as edge cases.

**Turned down.**

- A table of labels for where each input stands, seen or never seen, inside or outside a range. It was built and tested, each review round found new gaps in it, and it was hard to follow.
- Keeping every reproduced crash a bug. It again makes code for inputs that nobody expects.

**Consequences.** Every drop that reads input states what is expected before the code. "Likely" is the agent's judgement, so a fix the person wanted may be left, and is seen in the summary.
