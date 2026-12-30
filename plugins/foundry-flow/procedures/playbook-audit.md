# playbook-audit: check a drop's documents before Build

An audit reads one drop's intent, spec and plan against the handoff tests and against the code they
name, and writes `playbook-audit.md` in the drop. Only the person starts it.

These steps are for the session the person asked. The audit itself is done by a fresh context that
did not write the documents, following
`pipelines/flow/stages/03_plan/references/audit-steps.md` in the project.

Read [RULES.md](../RULES.md) first.

## Start

1. Require the drop at `Planned`, with its documents committed (front matter aside).
   Where the framework is available, run
   `python3 <the framework>/tools/install.py <project root> --check`; if the project is behind,
   say so in one line and carry on.
2. Starting the audit is the person's yes: set `audit: yes`.
3. Start a fresh context with only this: "Follow
   `pipelines/flow/stages/03_plan/references/audit-steps.md` for {drop}." Add no summary and no
   opinion. Give it a model and effort no lower than the writing
   session's.

## After

1. Commit the report and `intent.md`: inspect `git status` and stage each file by explicit path.
2. Show the verdict, the findings and the decisions for the person. Wait.
3. Fix only the findings they name. A fix that changes a decision of theirs, and adding an
   exception to one does, is not patched in. It sends the drop back to Spec, or to Capturing where
   the problem or outcome changes (*Going back* in `pipelines/flow/CONTEXT.md`), and a drop that
   skipped Spec gets one now. Note under `## Terms and decisions` in `intent.md` that the audit sent
   it back, which rule is in question, and that `spec.md` is to state that rule, once: the intent
   (`## Expected inputs and outputs` too), plan, decision records and feature rubric point there and do not restate
   it. Since going back deletes the report, keep in the note the edge cases it tried and each
   finding not yet fixed. Commit the note.
   Record each other fix under `## Fixes applied`. Where a fix
   adds a rule under `## Expected inputs and outputs` in `intent.md`, carry it in the same fix into the spec, the
   plan and the tests the plan names, and rewrite their plain copies. Where that section only points
   to the spec, write the rule in the spec alone, update the tests the plan names, leave the plan
   pointing to the spec, and rewrite the plain copies of what changed.
