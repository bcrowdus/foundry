# RUN — [feature name]

The record of one feature's run. Each stage writes its row here when it ends; every approval and
every decision is written here, not left in chat.

- **Request:** [what was asked for, in the words of the person who asked]
- **Asked by:** [name]
- **Tracker:** [link to the tracker item, or "none". For a sub-item of an epic: its link, then
  "sub-item of" and the epic's link]
- **Started:** [YYYY-MM-DD]
- **Risk:** not set
- **Tier:** not set

<!-- Design sets Risk and Tier (rules 3 and 4):
- **Risk:** Normal | High-risk — [the reason]
- **Tier:** S | M | L — triage rubric row [N]: [the reason] -->

## Stages

| # | Stage | File | Result | Commit | Done |
| :-: | :-- | :-- | :-- | :-- | :-- |
| 00 | Verify | `00_verify/verify.md` | | | |
| 01 | Plan | `01_plan/intent.md` | | | |
| 02 | Design | `02_design/spec.md` | | | |
| 03 | Build | `03_build/plan.md` | | | |
| 04 | Test | `04_test/evidence.md` | | | |
| 05 | Deploy | `05_deploy/review.md` | | | |

_Result_: the stage's gate result or verdict, with what was run. _Done_: the date the stage ended.

## Approvals

One row per approval, written when the person gives it. A script reads this table, so every row
keeps this exact shape. A file that exists is never an approval, and an approval said in chat counts
only once its row is here.

| # | Stage | Approves | Who | Role | Date | Recorded as |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |

<!-- The only rows the flow uses (rule 4). Copy the one you need and fill it in:

| 1 | 03_build | plan | [name] | technical lead | YYYY-MM-DD | review closed: [link] |
| 2 | 05_deploy | merge | [name] | technical lead | YYYY-MM-DD | review closed: [link] |
| 3 | 05_deploy | production | [name] | release manager | YYYY-MM-DD | message: [where it was said] |

"Recorded as" starts with "merge:", "review closed:" or "message:", then where to find it. -->

## Decisions

<!-- Each decision request and its answer (rule 7), each council vote (rule 10), and the product
owner's answer on each product-judgement criterion (rule 6): the date, what was decided, who decided,
and why. -->

## Found along the way

<!-- Anything found outside this run's job, for its owner to decide on. -->
