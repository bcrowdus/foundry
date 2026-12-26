# 02_spec: design the change (optional)

One job: turn the accepted intent into a spec the person signs off. Skip this stage when the intent
already says how the change is made.

## Inputs

- This drop: `intent.md`.
- Every drop: `../../CONTEXT.md`, `../../FLOW-RULES.md`, the decision records and code the intent
  names.

## Process

1. `status: Specifying`.
2. Write `spec.md`: what changes, file by file, what is out of scope, and the open questions.
3. Where `CLAUDE.md` has a `## Python Standards` block and the drop changes Python, design the
   feature against those standards and write its feature rubric with the test names.
4. Note new terms and decisions in `intent.md` under `## Terms and decisions`.
5. `status: Specified`; run the check.

## Human check

The person signs off the spec. Then `stages/03_plan`.
