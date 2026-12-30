# 02_spec: design the change (optional)

One job: turn the accepted intent into a spec the person signs off. Skip this stage when the intent
already says how the change is made.

## Inputs

- This drop: `intent.md`.
- Every drop: `references/spec.md`, `../../CONTEXT.md`, `../../FLOW-RULES.md`, the decision records and code the intent
  names.

## Process

1. `status: Specifying`.
2. Write `spec.md` from the template: what changes, file by file, what is out of scope, and the
   open questions. Promise only what the expected inputs need
   (`../../CONTEXT.md` *What can really happen*). Make a wider promise smaller, with the person.
3. Where `CLAUDE.md` has a `## Python Standards` block and the drop changes Python, design the
   feature against those standards and write its feature rubric with the test names.
4. Note new terms and decisions in `intent.md` under `## Terms and decisions`.
5. Put each open question to the person in plain words, one round at a time, with a
   recommendation. Record what they decide in `spec.md` under `## Decisions at the spec read`, with
   the date.
6. Write `spec-plain.md`, and rewrite `intent-plain.md` where step 4 changed the intent.
   `status: Specified`; run the check.

## Human check

The person reads `spec-plain.md`, or the spec itself, and signs it off. Then `stages/03_plan`.
