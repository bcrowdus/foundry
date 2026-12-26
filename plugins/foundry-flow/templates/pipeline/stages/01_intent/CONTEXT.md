# 01_intent: settle what is wanted

One job: write the drop's `intent.md` with the person, so what is wanted and how it is checked are
settled before any design.

## Inputs

- This drop: `intent.md`.
- Every drop: `../../CONTEXT.md`, `../../FLOW-RULES.md`, the glossary entries and decision records
  the request touches.

Do not load other drops.

## Process

1. Where there is a remote, fetch first, so a number taken elsewhere is seen. Start the drop if
   there is none: `python3 -m pipelines.flow.tools.drops new SLUG --type feature|defect`,
   then make a branch named for the folder. `status: Capturing`.
2. **A defect whose cause is not known is diagnosed first**, once the drop exists, with the skill
   `FLOW-RULES.md` lists for it where there is one. Get one command that fails because of the bug,
   then find the cause. That command goes into `## Done when`. Keep any script it needs in the
   drop's folder and undo what was added to the code to find the cause: the fix and its regression
   test are Build's. Where it turns out not to be a bug, write why in `intent.md` and commit it.
   Then, on the person's yes, delete the folder and add its line to the Done log
   (`../06_deploy/references/done-log-line.md`), with the reason as where the content went.
3. Fill `## Problem`, `## Outcome`, `## Affected` and `## Constraints`.
4. Write `## Done when`. Each box ends in a backticked command that exits 0 only when it holds, or
   starts `manual:`.
5. Settle open questions one round at a time, each with a recommendation. Never ask the person to
   type answers into the file.
6. Note new terms and decisions under `## Terms and decisions`. Write no glossary entry and no
   decision record yet.
7. `status: Captured`; run the check.

## Human check

The person reads the intent and says yes. Then `stages/02_spec`, or `stages/03_plan` when no spec
is needed.
