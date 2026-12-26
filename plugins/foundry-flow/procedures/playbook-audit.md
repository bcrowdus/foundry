# playbook-audit: check a drop's documents before Build

An audit reads one drop's intent, spec and plan against the handoff tests and against the code they
name, and writes `playbook-audit.md` in the drop. Only the person starts it.

Parts A and C are for the session the person asked. Part B is for the auditor, a fresh context that
did not write the documents. An auditor does part B only and starts no other agent.

## A. Start

1. Require the drop at `Planned`, with its documents committed (front matter aside).
2. Starting the audit is the person's yes: set `audit: yes`.
3. Start a fresh context with only this: "Follow the playbook-audit procedure, part B, for
   {drop}." Add no summary and no opinion. Give it a model and effort no lower than the writing
   session's.

## B. Audit

Read `intent.md`, `spec.md` if any, `plan.md`, the proposed decision records, and
`pipelines/flow/stages/03_plan/references/playbook-scale.md`. Open every function, line and rule the
documents name. Do not read other drops or an earlier report.

1. Score each row of the scale, citing file and line.
2. Trace each decision in the intent through spec, plan step and Done-when box. Name any that stops
   partway, and anything nothing asked for.
3. Check the spec (the plan, without one) against the accepted decision records and project rules.
4. Recommend only what a decision or rule needs, as the smallest change that meets it.
5. Write `playbook-audit.md` from
   `pipelines/flow/stages/03_plan/references/playbook-audit.md`, taking the verdict from the scale.
   Change nothing else and commit nothing.

## C. After

1. Commit the report and `intent.md`: inspect `git status` and stage each file by explicit path.
2. Show the verdict, the findings and the decisions for the person. Wait.
3. Fix only the findings they name. A fix that changes a decision of theirs sends the drop back
   instead: see *Going back* in `pipelines/flow/CONTEXT.md`. Record each fix under
   `## Fixes applied`.
