# Spec: fix only what can really happen, and ask before the change grows

## How

The new rule is written once, in the pipeline's main instructions. Each stage points to it. The kinds of finding
stay as today. Each finding also gets a label about its input.

## The rule

- An input is anything the change reads: typed text, files, folders, settings, or what another program returns.
- The intent says what is allowed for each input, and where it was seen, or `not seen yet`.
- Tests use values inside the range, and the first value past each end.

| Label | Where the input stands | No harm | Harm |
| --- | --- | --- | --- |
| No input | No input value is involved: a document, wording, a fault no input sets off | Handled as today | Handled as today |
| Seen | It exists in real use, or is any allowed value of a new input | Handled as today | Handled as today |
| Edge | For ages 0 to 120: 121 or -1. For "letters only": any non-letter | Handled as today | Handled as today |
| Not seen | Any other allowed value of an input already in use | Claude decides and tells you | You decide |
| Outside | For ages 0 to 120: 500, "abc" or an empty field. A rule like "letters only" has none | One line in the record, no code. You decide if it breaks a written promise | You decide |

- Harm is a crash, lost data, a silent write to a live system or a wrong result with no message.
- Where Claude decides, it fixes or leaves the finding, and lists what it did and why so you can object. A fix
  that adds a promise is still asked first.
- If you choose a fix, it is made then, with a test.
- The agent decides what is outside. It tells you each one, why, and what inputs are expected.
- If the spec promised something for an outside value, such as a message for "abc", and the code does otherwise,
  you choose: fix it or drop the promise.
- A wrong range is corrected first, with you, with the date and the old range.
- If a promise is wider than needed, the promise gets smaller.

## What changes in Test

- Every review gets the range. A drop that is already open writes its range with you first.
- The label comes before the old rules on what gets fixed.
- A new fault on real input that worked before is at least major.
- Small findings are Claude's: a small bug in round 2, a small repeat, a small suggestion, or one nobody can
  reproduce. Claude fixes or leaves it and tells you why.
- Serious means major or blocking: a wrong result, even one that comes with a message. Wording and cosmetic
  faults are small.
- A serious repeat forces a return to Spec if it is labelled Seen, Edge or No input. Otherwise you choose.
- A harmless finding on a never-seen value is always Claude's, however serious. It is listed for you.
- The third review round is offered only after a serious bug.
- A fix that adds a promise is asked about first.

The plugin's version goes from 1.9.1 to 1.10.0. The pipeline that runs today does not change.

## What you decided

- The first value past each end is not "outside".
- A new input is marked `not seen yet`. Its allowed values count as seen, so they no longer come to you.
- "Go back to Spec" stays one of your choices.
- These new rules are not locked, so a project can change them.
