# Spec: fix only what can really happen, and ask before the change grows

## How

The new rule is written once, in the pipeline's main instructions. Each stage points to it. The kinds of finding
stay as today. Each finding also gets a label about its input.

## The rule

- An input is anything the change reads: typed text, files, folders, settings, or what another program returns.
- The intent says what is allowed for each input, and where that was seen. All else is outside.
- Tests use values inside the range, and one just past each end.

| Label | Means | What happens |
| --- | --- | --- |
| Seen | It exists in real use | Handled as today |
| Not seen | Allowed, but no example exists | You decide, and you see the count |
| Outside | Not allowed | One line in the record, no code, no test |
| No input | About a document, a test or wording | Handled as today |

- A crash, lost data, a silent write to a live system or a silent wrong result always comes to you.
- The agent decides what is outside. It tells you each one, why, and what inputs are expected.
- A wrong range is corrected first, with you, with the date and the old range.
- If a promise is wider than needed, the promise gets smaller.

## What changes in Test

- Every review gets the range.
- A new fault on real input that worked before is at least major.
- If a small fault comes back in the same rule, you choose: fix, leave, promise less, or go back to Spec.
- A fix that adds a promise is asked about first.

The plugin's version goes from 1.9.1 to 1.10.0. The pipeline that runs today does not change.

## Questions for you

1. The intent says three findings from drop-001 would get no code. Under the harm rule they would come to you
   first. Should the check say "no code without your yes"? I recommend yes.
2. Should a serious finding on input that was never seen force a return to Spec? I recommend no: you choose.
   This changes what the intent says.
