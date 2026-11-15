# 03_build — plan the change, then make it

One job: write the plan, have it approved where the tier keeps that approval, then build the change
with its tests. The `developer` agent does it.

## Inputs

- The run's `RUN.md`, `01_plan/intent.md` and `02_design/spec.md`
- On a round after Test or Deploy sent the work back: the findings that sent it, in
  `04_test/evidence.md` or `05_deploy/review.md`, and the council's votes in `RUN.md`
- The project's `CLAUDE.md`, foundry-flow's `RULES.md`, and the project's `FLOW-RULES.md`
- The code the spec names, and the project's standards for it
- The plan template, `plan.md`, which ships with the framework

## Process

1. **Write `03_build/plan.md`** from the template: Files that change, Order of work, Risks, Proof.
   Proof names, for each acceptance criterion, the test or check that will show it.
2. **At tiers M and L, write the `## Summary`** at the top of `plan.md` for the technical lead
   (rule 11): what will change, what the spec decided, the risks, and what they are approving. Then
   commit `plan.md` and `RUN.md` by explicit path, ask the technical lead, and stop until the plan
   approval row is written in `RUN.md`. At tier S, go straight on.
3. **Build test first.** Commit the test alone, and show it fails; then commit the change that makes
   it pass. Stage by explicit path (rule 8).
4. **Keep `plan.md` in step** with what the change actually touches. A file the plan does not list
   is added to it, with why.
5. **Run the build, the tests and the linter**, and write what they returned in the stage 03 row of
   `RUN.md`.
6. **On a round sent back from Test or Deploy**, fix only the findings voted fix, each in its own
   commit, and name the finding in the commit message.

## Outputs

- `runs/<run>/03_build/plan.md`
- The test and the change, as commits on the feature's branch
- `runs/<run>/RUN.md`: the stage 03 row

## Gate

- At tiers M and L, the plan approval row is in `RUN.md` before the first code commit.
- The test commit comes before the change commit, and the test fails without the change.
- `plan.md` lists every file the change touches.
- The build, the tests and the linter pass, and what they returned is in `RUN.md`.

## Human check

At tiers M and L, and for any High-risk work, the technical lead reads the plan's `## Summary` and
the spec, and approves or sends it back. At tier S, none.

## On stop

- **The build needs something the plan did not foresee** (another module, a new dependency, a
  change to an interface others use). Stop, update `plan.md` and its summary, and ask again at tiers
  M and L; at tier S, a change that now matches a higher triage-rubric row raises the tier.
- **A guardrail blocks a step.** Do not work around it. Write what was blocked and why it was
  needed, and ask.
