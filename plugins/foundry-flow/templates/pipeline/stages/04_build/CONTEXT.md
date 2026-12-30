# 04_build: make the commits the plan names

One job: build the change, one commit per step of the accepted `plan.md`, each passing the gate.

## Inputs

- This drop: `plan.md`, `intent.md`, `spec.md` if any.
- Every drop: `../../CONTEXT.md`, `../../FLOW-RULES.md`, the decision records in `adr:`.

## Process

1. `status: Building`. **Picking Build up again** (the status already says `Building`): run
   `git status`, then `git log --format=%s --grep='^drop-NNN '` with the drop's number. The next
   step is the first one in the plan's order with no `drop-NNN step N:` commit. Where the plan
   groups its steps and a finished group has no `drop-NNN group N read:` commit, show the person
   that group first. Uncommitted changes are the step in progress: read them before writing more. Where the drop's branch has Build commits without step names,
   compare the plan with the branch's commits and code to find the next step.
2. Take the steps in order. Write each step's tests first and see them fail; commit them with the
   code that passes them.
   Which input values they use is in `../../CONTEXT.md` *What can really happen*.
   **Lists and ranges.** Where a step's behaviour depends on a list or a range written in the code,
   such as a set of characters or file types, check before its commit that each part is tested: in
   a copy of the code, one change at a time, remove each entry and move each end of each range in by
   one, and see a test fail. Script it, and run only that list's tests for each change. Add the test
   where none does. Where none can, because something else covers that part, record the part and why
   under `## Not watched by a test` in `plan.md`, rewrite `plan-plain.md`, commit both with the
   step, and tell the person at the human check.
3. Commit each step as `../../CONTEXT.md` *Commits* says, one commit for each step, with a message
   that starts with the drop and the step's number:
   `python3 -m pipelines.flow.tools.hook commit -m "drop-001 step 2: add the export button"`.
   A commit that is not a plan step never says `step`: a fix to earlier work starts
   `drop-001 fix:`, and a change to the drop's documents alone starts `drop-001 docs:`. Where a
   step must be committed before it is finished, start it `drop-001 partial:`.
4. **Departures.** When a step departs from the plan, update `plan.md` and `plan-plain.md` in the
   same commit. A
   departure the plan did not foresee stops Build until the person has read it.
5. **A hard bug that shows up along the way** is diagnosed with the skill `FLOW-RULES.md` lists for
   it, where there is one. Where the cause changes the plan, the drop goes back to Plan
   (`../../CONTEXT.md` *Going back*).
6. **Groups.** Where the plan groups its steps, stop at the end of each group and show the person
   what the plan says they read there. When they say to go on, record each choice they made, or
   `None.`, under `## Decisions at the group N read` in `spec.md`, or in `plan.md` where there is
   no spec. Rewrite that file's plain copy and commit both as `drop-001 group 1 read: ...`, so that
   a later session knows the read happened. The status stays `Building`.
7. `status: Built`; run the check.

## Human check

The person reads the commit list, any departures, and any part of a list or range that no test
can watch. Then `stages/05_test`.
