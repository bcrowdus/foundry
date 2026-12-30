# Spec: fix only what can really happen, and ask before the change grows

## How

The new rule is written once, in the pipeline's main instructions. Each stage points to it. The kinds of finding
stay as today. Each finding also gets a label about its input.

## The rule

- An input is anything the change reads: typed text, files, folders, settings, or what another program returns.
- The intent says what is allowed for each input, and where it was seen, or `not seen yet`.
- Tests use values inside the range, and the first value past each end. If the code accepts that value, it
  is a bug. "Outside" means further out: for ages 0 to 120, 500 but not 121.

| Label | Means | What happens |
| --- | --- | --- |
| Seen | It exists in real use | Handled as today |
| Not seen | Allowed, but no example exists | You decide, and you see the count |
| Outside | Not allowed | One line in the record, no code, no test. If it does harm, you still decide |
| No input | No real input is in question: a document, a test, wording, a fault no input sets off, or the first value past an end being accepted | Handled as today |

- A crash, lost data, a silent write to a live system or a silent wrong result comes to you only when its input
  was never seen, or is outside the range. On real input it is fixed as usual.
- The agent decides what is outside. It tells you each one, why, and what inputs are expected.
- A wrong range is corrected first, with you, with the date and the old range.
- If a promise is wider than needed, the promise gets smaller.

## What changes in Test

- Every review gets the range. A drop that is already open writes its range with you first.
- The label comes before the old rules on what gets fixed.
- A new fault on real input that worked before is at least major.
- A second fault in the same rule forces a return to Spec only if it is serious, and its input is real or it is
  not about an input. In all other cases you choose: fix, leave, promise less, or go back.
- A fix that adds a promise is asked about first.

The plugin's version goes from 1.9.1 to 1.10.0. The pipeline that runs today does not change.

## What you decided

- The first value past each end is not "outside".
- A new input is marked `not seen yet`, and its findings come to you.
- "Go back to Spec" stays one of your choices.
- These new rules are not locked, so a project can change them.
