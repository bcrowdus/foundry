---
status: proposed
---

# A review finding is fixed according to whether its input can really happen

**Date.** Decided 2026-12-30.

**Context.** In `foundry-flow`, any finding that could be reproduced and broke a promise was a bug, and was fixed without asking. A test set up for the purpose can reproduce almost anything. In this repository's first drop, rare cases got code, the code had faults of its own, and the drop went back to Spec three times.

**Decision.** The intent says what is allowed for each input, and where that was seen. Every finding says where its input stands. A value that is seen in real use, or is the first one past an end of the range, is fixed as before. A new input counts as seen within its range. For an input in use, a value allowed but never seen is the agent's to decide, however serious, unless it does harm, and then it is the person's. Small findings are the agent's too, and it lists what it did. One further out, or of the wrong kind such as letters for a number, gets no code, unless it does harm and the person asks for a fix. Harm means a crash, lost data, a silent write to a live system or a wrong result with no message. A finding about no input at all, such as wording, is handled as before. The pipeline's `CONTEXT.md` holds the one table that says this.

**Why.** Reproducing a fault shows that it can be made to happen, not that it will. Writing the range down early gives the reviews and the person the same thing to judge by. This would change if drops under the rule let real faults through as "outside".

**Turned down.**

- Fixing only what happens in the project as it is used today, with no label for an allowed input that was never seen. It would drop a case the change is meant to accept, without anyone asking.
- Keeping every reproduced crash or lost data a bug. It again makes code for inputs that nothing allows.
- A new finding class for each label. The classes say what kind of problem it is, and the label says whether its input can happen. One list would mix the two.

**Consequences.** Every drop that reads input must write its range before the code. The person is asked about harm from unexpected values and about serious findings on values in use. The agent decides more on its own judgement, so a fix the person did not want is seen only afterwards, in the summary. A range written too narrow can hide a real fault until someone meets it.
