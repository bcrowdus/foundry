# 02_design — decide what will be built and how it will be checked

One job: write the spec the build will aim at, and set the work's tier. The `designer` agent does
it.

## Inputs

- The run's `RUN.md`, `00_verify/verify.md` and `01_plan/intent.md`
- The project's `CLAUDE.md`, foundry-flow's `RULES.md`, and the project's `FLOW-RULES.md`
- The project's own skills and standards that apply to the area, and the code the change touches
- foundry-flow's triage rubric and choice rubric, and the spec template, `spec.md`, which ship with
  the framework

**Do not load** other runs' specs to copy from. A design is decided from this intent and this code.

## Process

1. **Write `02_design/spec.md`** from the template: the Story in two to four plain sentences; one
   to four acceptance criteria, each saying how it will be checked and whether it is objective or
   product judgement (rule 6); what is out of scope; the design; and the areas of concern a reviewer
   should look at.
2. **Classify the risk** Normal or High-risk, by the three questions of rule 3, and write the reason
   in `spec.md`.
3. **Set the tier** from the triage rubric: walk its rows in order, the first that matches decides,
   and the higher tier wins when unsure (rule 4). Write the tier, the row number and the reason in
   `RUN.md`.
4. **Settle each open choice.** An open question `intent.md` left "for Design", or a choice between
   options no recorded rule answers, is scored with the choice rubric. Below its bar, it becomes a
   decision request (rule 7), and the stage stops.
5. **Carry each "to fetch" item.** Each input `verify.md` or `intent.md` marked "to fetch" goes in
   `spec.md`'s `## To fetch` table: what it is, who fetches it, where it goes, and the first stage
   that needs it. Design does not answer it or guess at it. Where the design rests on it, say so in
   `## Design`.
6. **Write the `## Summary`** at the top of `spec.md` where the tier is M or L, since the technical
   lead reads the spec at the plan approval (rule 11). Check it the way a cold reader would, with
   foundry-productivity's writer, humanizer and checker, as Plan checks `intent.md`.
7. **Record and commit.** Write the stage 02 row in `RUN.md`, then commit `spec.md` and `RUN.md` by
   explicit path (rule 8).

## Outputs

- `runs/<run>/02_design/spec.md`
- `runs/<run>/RUN.md`: the tier with its row and reason, and the stage 02 row

## Gate

- Every acceptance criterion says how it is checked and whether it is objective or product
  judgement.
- The risk classification has its reason, and `RUN.md` has the tier with its rubric row.
- At tiers M and L, `spec.md` starts with a cold-checked `## Summary`.
- Every "to fetch" item in `verify.md` and `intent.md` is in `## To fetch`, or it says "None."
- No decision request is open.
- `spec.md` and `RUN.md` are committed.

## Human check

None. The spec is not an approval stop at any tier (rule 4). At tiers M and L the technical lead
reads it with the plan, at the plan approval in Build.

## On stop

- **The intent cannot be built as written** (it asks for two things that cannot both be true, or
  needs access the project does not have). Write a decision request, and stop.
- **The work turns out High-risk.** Set tier L, write why, and go on: Build stops for the plan
  approval tier L keeps.
