# 04_build: make the commits the plan names

One job: build the change, one commit per step of the accepted `plan.md`, each passing the gate.

## Inputs

- This drop: `plan.md`, `intent.md`, `spec.md` if any.
- Every drop: `../../CONTEXT.md`, `../../FLOW-RULES.md`, the decision records in `adr:`.

## Process

1. `status: Building`.
2. Take the steps in order. Write each step's tests first and see them fail; commit them with the
   code that passes them.
3. Commit each step as `../../CONTEXT.md` *Commits* says.
4. **Departures.** When a step departs from the plan, update `plan.md` and `plan-plain.md` in the
   same commit. A
   departure the plan did not foresee stops Build until the person has read it.
5. **A hard bug that shows up along the way** is diagnosed with the skill `FLOW-RULES.md` lists for
   it, where there is one. Where the cause changes the plan, the drop goes back to Plan
   (`../../CONTEXT.md` *Going back*).
6. **Groups.** Where the plan groups its steps, stop at the end of each group and show the person
   what the plan says they read there. Record each choice they make under `## Decisions at the group
   N read` in `spec.md`, or in `plan.md` where there is no spec. Rewrite that file's plain copy,
   commit both, and go on when they say so. The status stays `Building`.
7. `status: Built`; run the check.

## Human check

The person reads the commit list and any departures. Then `stages/05_test`.
