---
status: proposed
---

# A review finding is fixed according to whether its input can really happen

**Date.** Decided 2026-12-30.

**Context.** In `foundry-flow`, any finding that could be reproduced and broke a promise was a bug, and was fixed without asking. A test set up for the purpose can reproduce almost anything. In this repository's first drop, rare cases got code, the code had faults of its own, and the drop went back to Spec three times.

**Decision.** The intent says what is allowed for each input, and where that was seen. Every finding is labelled by its input: seen, not seen, outside the range, or no input. An input outside the range gets no code, and the pipeline's `CONTEXT.md` says exactly what counts as outside. One allowed but never seen is the person's choice. A crash, lost data, a silent write to a live system or a silent wrong result goes to the person where its input was never seen or is outside the range. On real input it is fixed as before.

**Why.** Reproducing a fault shows that it can be made to happen, not that it will. Writing the range down early gives the reviews and the person the same thing to judge by. This would change if drops under the rule let real faults through as "outside".

**Turned down.**

- Fixing only what happens in the project as it is used today, with no label for an allowed input that was never seen. It would drop a case the change is meant to accept, without anyone asking.
- Keeping every reproduced crash or lost data a bug. It again makes code for inputs that nothing allows.
- A new finding class for each label. The classes say what kind of problem it is, and the label says whether its input can happen. One list would mix the two.

**Consequences.** Every drop that reads input must write its range before the code. The person is asked more often about harm and about inputs never seen, and less is fixed on the agent's own judgement. A range written too narrow can hide a real fault until someone meets it.
