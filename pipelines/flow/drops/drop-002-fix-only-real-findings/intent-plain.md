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
  seen in the sign-up form".
- Tests use values inside that range, and one just past each end.
- Every review gets the range.
- Each finding gets a label:

| Label | Means | What happens |
| --- | --- | --- |
| Seen | It exists in real use | Handled as today |
| In range, not seen | Allowed, but no example exists | You decide, and you see the count |
| Outside the range | Not allowed | One line in the record, no code, no test |
| No input | About a document, a test or wording | Handled as today |

- A crash, lost data, a silent write to a live system or a wrong result with no message always comes to you.
  The first fix to try is to refuse the input or warn.
- If the range is wrong, it is corrected first, with you, with the date and the old range.
- A new fault on real input that worked before is at least major.
- If the spec promises more than the project needs, the promise gets smaller.

**Small findings do not force a return.** You choose: fix, leave, or promise less. You are told what it
affects and whether that can be undone.

**You are asked before a fix adds a promise.**

## What changes

The plugin's next version: the stage instructions for Intent, Spec, the plan audit and Test, the main
instructions and the glossary. The pipeline that runs today does not change.

## Questions for you

1. Should a crash or lost data from input outside the range come to you, or always be fixed? I recommend that
   it comes to you.
2. Who decides that an input is outside the range? I recommend the agent, and the summary names each one.
3. A plugin runs in other people's projects. Does what its documents allow count as in range? I recommend yes.

## How we know it is done

You read the new instructions and see each point above. You see that the three small cases from drop-001 would
get no code. The repository's checks and tests pass.
