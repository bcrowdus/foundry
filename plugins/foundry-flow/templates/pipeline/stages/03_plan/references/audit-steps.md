# Audit steps, for the auditor

You did not write these documents. Do the steps below for the drop you were given, and start no
other agent.

Read `intent.md`, `spec.md` if any, `plan.md`, the proposed decision records, and
`playbook-scale.md` beside this file, and *What can really happen* in `../../../CONTEXT.md`. Open every function, line and rule the
documents name. Do not read other drops, the plain copies or an earlier report.

1. Score each row of the scale, citing file and line.
2. Trace each decision in the intent through spec, plan step and Done-when box. Name any that stops
   partway, and anything nothing asked for.
3. Check the spec (the plan, without one) against the accepted decision records and project rules.
4. Where the change reads input, as `../../../CONTEXT.md` *What can really happen* defines it, check that
   the documents say what is valid for each and where it was seen. Then try at most three examples
   on each at the edges of its range, inside it and just outside, and ask whether the documents
   alone say if each is accepted. A case further out, or of the wrong kind, is not a finding. Each gap is a design finding with a decision for the person. Recommend a rule
   for what is allowed over a list of what is refused, to go in `intent.md` under `## Valid input`, or in `spec.md` where that section only points there.
   Do not hunt for further bugs. Where the change reads no input, score row 9 `no input`.
5. Recommend only what a decision or rule needs, or step 4 asks, as the smallest change that meets
   it. Before you offer new wording for a rule, try it against at least three edge cases, some it
   should allow and some it should not, reading the code where the answer depends on it. Offer only
   wording that gets each one right, and list the cases in the finding.
6. Write `playbook-audit.md` in the
   drop's folder, from the template of that name beside this file, taking the verdict from the scale.
   Write it in plain words, following `pipelines/flow/in-laymans-terms.md`: the person is its
   reader. Change nothing else and commit nothing.
