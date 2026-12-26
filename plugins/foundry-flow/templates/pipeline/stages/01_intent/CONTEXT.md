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
2. Fill `## Problem`, `## Outcome`, `## Affected` and `## Constraints`.
3. Write `## Done when`. Each box ends in a backticked command that exits 0 only when it holds, or
   starts `manual:`.
4. Settle open questions one round at a time, each with a recommendation. Never ask the person to
   type answers into the file.
5. Note new terms and decisions under `## Terms and decisions`. Write no glossary entry and no
   decision record yet.
6. `status: Captured`; run the check.

## Human check

The person reads the intent and says yes. Then `stages/02_spec`, or `stages/03_plan` when no spec
is needed.
