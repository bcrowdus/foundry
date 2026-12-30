# foundry-flow: fix only what can really happen, and ask before the change grows

## What is wrong

Most of the work in drop-001 went into small cases. Test ran four times, with 21 review runs, and the drop went
back to Spec three times. Small findings started each return. The reviews also found real faults, and they
must still find them.

Three rules caused this:

1. A finding is a bug as soon as someone can make it happen, even in a test built only for that.
2. A second finding in the same rule sends the drop back to Spec, even when it is small. You get no choice.
3. A fix can add a new promise to the spec, and you hear about it only afterwards.

## What will be true

**Only what can really happen is fixed.**

- For each input, the intent says what is allowed and where it was seen. Example: "a person's age, 0 to 120,
  seen in the sign-up form". A new input says `not seen yet`.
- Tests use values inside that range, and the first value past each end. If the code accepts that one, it is a bug.
- Every review gets the range.
- Each finding gets a label:

| Label | Where the input stands | What happens |
| --- | --- | --- |
| No input | No input value is involved | Handled as today |
| Seen | It exists in real use, or belongs to a new input | Handled as today |
| Edge | The first value past an end | Handled as today |
| Not seen | Allowed, and the input is in use, but this value was never met | Claude decides and tells you. With harm, you decide |
| Outside | Further out than that, or the wrong kind of value, such as "abc" for an age | One line in the record. You decide only if it does harm |

- Harm means a crash, lost data, a silent write to a live system or a wrong result with no message.
- For a plugin, anything its documents allow is in range, even if foundry never does it.
- The agent decides that an input is outside the range. It names each one, says why, even when that seems
  obvious, and reminds you what the expected inputs are.
- If the range is wrong, it is corrected first, with you, with the date and the old range.
- A new fault on real input that worked before is at least major.
- If the spec promises more than the project needs, the promise gets smaller.

**Small findings are Claude's to decide.** A small bug in the second review round, a small repeat, a small
suggestion and a small problem nobody can reproduce are fixed or left, and listed for you with why. You are
asked about serious ones. Serious means major or blocking: a wrong result, even one that comes with a message.
A serious repeat still forces a return, unless its value was never seen. Then you choose if it does harm, and
Claude decides if it does not.

**You are asked before a fix adds a promise.**

## What changes

The plugin's next version: the stage instructions for Intent, Spec, the plan audit and Test, the main
instructions and the glossary. The pipeline that runs today does not change.

## How we know it is done

You read the new instructions and see each point above. You see that the three small cases from drop-001 would
get code only on your yes, or with the reason listed for you. The repository's checks and tests pass.
