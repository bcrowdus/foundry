# Plan: expected inputs first, edge cases second

## What changes

Only the next version of the `foundry-flow` plugin, 1.10.0. The pipeline that runs today does not change. The
branch already holds the table of labels, so the work is replacing it with your two steps.

## Order

Steps 1 to 6 are already done. Left:

7. Write your two-step rule in the main instructions, and bring Intent, Spec, the plan audit and Build into line.
8. Change Test to match. This is the riskiest step: earlier tries left findings with two answers here.
9. Change the glossary and the README. Added while building: the audit instructions also named the old
   section, so they get the new name.

## How it is checked

No test can show how an agent follows instructions. The repository's checks run at each step. Made-up cases, and
the three small findings from drop-001, are walked through the new Test rules.

## Risks

- An agent calls a real fault unlikely. You see each edge case with its reason, and anything with serious harm
  comes to you.
- A project updated in the middle of a drop writes its expected inputs with you before the next review.
