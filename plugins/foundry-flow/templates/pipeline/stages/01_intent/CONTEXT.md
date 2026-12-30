# 01_intent: settle what is wanted

One job: write the drop's `intent.md` with the person, so what is wanted and how it is checked are
settled before any design.

## Inputs

- This drop: `intent.md`.
- Every drop: `../../CONTEXT.md`, `../../FLOW-RULES.md`, the glossary entries and decision records
  the request touches.

Do not load other drops, or the plain copies.

## Process

1. Where there is a remote, fetch first, so a number taken elsewhere is seen. Start the drop if
   there is none: `python3 -m pipelines.flow.tools.drops new SLUG --type feature|defect`,
   then make a branch named for the folder. `status: Capturing`. A post office entry the person
   accepted is started with `--from NAME` in place of `--type` (`../../post-office/CONTEXT.md`).
2. **A defect whose cause is not known is diagnosed first**, once the drop exists, with the skill
   `FLOW-RULES.md` lists for it where there is one. Get one command that fails because of the bug,
   then find the cause. That command goes into `## Done when`. Keep any script it needs in the
   drop's folder and undo what was added to the code to find the cause: the fix and its regression
   test are Build's. Where it turns out not to be a bug, close the drop (*Not a bug* below).
3. Fill `## Problem`, `## Outcome`, `## Affected` and `## Constraints`. Where the change reads
   input, as `../../CONTEXT.md` *What can really happen* defines it, ask what is valid and where it
   was seen, and write both under `## Valid input`, preferably as a rule for what is allowed. Where
   it reads none, delete the section.
4. Write `## Done when`. Each box ends in a backticked command that exits 0 only when it holds, or
   starts `manual:`.
5. Settle open questions one round at a time, each with a recommendation, put in plain words
   (`../../CONTEXT.md` *Plain words*). Never ask the person to type answers into the file.
6. Note new terms and decisions under `## Terms and decisions`. Write no glossary entry and no
   decision record yet.
7. Write `intent-plain.md`. `status: Captured`; run the check.

## Not a bug

The drop is closed on the main branch, so that its record and its number are not lost with its
branch.

1. Write why in `intent.md` and commit it, as `../../CONTEXT.md` *Commits* says. Ask the person
   whether to close the drop, and go on only on their yes.
2. Where the drop's branch is behind the main branch, rebase it onto the main branch.
3. Only then take the *Last commit* value and write the drop's line in the Done log
   (`../06_deploy/references/done-log-line.md`), with the reason as where the content went.
4. Delete the drop's folder and commit the deletion with the log line.
5. Bring the main branch to the drop's branch by fast-forward. Where the main branch has moved
   again, do not rebase the commit that deletes the folder: undo that one commit, so that the
   folder and the log are as they were before it, and repeat from step 2.

## Human check

The person reads `intent-plain.md`, or the intent itself, and says yes. Then `stages/02_spec`, or `stages/03_plan` when no spec
is needed.
