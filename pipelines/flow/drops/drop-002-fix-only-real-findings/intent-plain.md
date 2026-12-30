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

| Label | Means | What happens |
| --- | --- | --- |
| Seen | It exists in real use | Handled as today |
| Not seen | Allowed, but no example exists | You decide, and you see the count |
| Outside | Further out than the first value past an end | One line in the record, no code, no test |
| No input | No real input is in question: a document, a test, wording, a fault no input sets off, or the first value past an end being accepted | Handled as today |

- A crash, lost data, a silent write to a live system or a wrong result with no message comes to you when its
  input was never seen, or is outside the range. On real input it is fixed as usual.
  The first fix to try is to refuse the input or warn.
- For a plugin, anything its documents allow is in range, even if foundry never does it.
- The agent decides that an input is outside the range. It names each one, says why, even when that seems
  obvious, and reminds you what the expected inputs are.
- If the range is wrong, it is corrected first, with you, with the date and the old range.
- A new fault on real input that worked before is at least major.
- If the spec promises more than the project needs, the promise gets smaller.

**Small findings do not force a return.** You choose: fix, leave, promise less, or go back to Spec. You are told what it
affects and whether that can be undone. A serious one still forces a return, unless its input was never
seen. Then you choose.

**You are asked before a fix adds a promise.**

## What changes

The plugin's next version: the stage instructions for Intent, Spec, the plan audit and Test, the main
instructions and the glossary. The pipeline that runs today does not change.

## How we know it is done

You read the new instructions and see each point above. You see that the three small cases from drop-001 would
get no code without your yes. The repository's checks and tests pass.
