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
4. **Departures.** When a step departs from the plan, update `plan.md` in the same commit. A
   departure the plan did not foresee stops Build until the person has read it.
5. `status: Built`; run the check.

## Human check

The person reads the commit list and any departures. Then `stages/05_test`.
