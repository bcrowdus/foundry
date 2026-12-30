# Plan: fix only what can really happen, and ask before growing a change

## Files

All in `plugins/foundry-flow/`. What each one says is in `spec.md`, *The rule* and *What changes*.

- `.claude-plugin/plugin.json`: version 1.10.0
- `templates/pipeline/CONTEXT.md`: the new section *What can really happen*
- `templates/pipeline/stages/01_intent/CONTEXT.md` and `references/intent.md`
- `templates/pipeline/stages/02_spec/CONTEXT.md`
- `templates/pipeline/stages/03_plan/references/audit-steps.md`
- `templates/pipeline/stages/03_plan/references/playbook-scale.md`
- `templates/pipeline/stages/04_build/CONTEXT.md`
- `templates/pipeline/stages/05_test/CONTEXT.md` and `references/test.md`
- `templates/pipeline/GLOSSARY.md`
- `README.md`

## Order

1. The rule in `CONTEXT.md`, and the version. The version check needs the version in the first commit that
   changes the plugin.
2. Before Test: the range in Intent, the narrow promise in Spec, the audit's examples and scale and the pointer in Build.
3. Test: what reviews are given, the range for a drop that has none, the label coming before the older lines
   on what is fixed or is a bug, triage, levels, the repeat rule, a fix that adds behaviour, and the column in
   `test.md`.
4. The glossary and the README.
5. Added after Test round 2 sent the drop back: the one table of `spec.md`, *The rule*, in `CONTEXT.md`, and
   every place that says what a label does brought to match or cut to a pointer. Files: `CONTEXT.md`,
   `stages/05_test/CONTEXT.md` and `references/test.md`, `GLOSSARY.md`, `README.md`.
6. Added after the second return to Spec: the agent decides harmless never-seen findings and small ones, and a
   new input counts as seen, the README's round 3
   paragraph and the glossary's `Choice` included. Files: `CONTEXT.md`, `stages/05_test/CONTEXT.md` and `references/test.md`,
   `GLOSSARY.md`, `README.md`.

Build names each step's commit after its number, so a number is never reused or changed once a
commit names it. A step added later takes the next unused number.

## Tests that prove it

These files are instructions for an agent, so no new unit test can show how they are followed. Each step passes
the gate, `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`, which checks the
version and the links.

- Step 1: the gate
- Step 2: the gate, and a reading of each file against `spec.md`
- Step 3: the gate, and drop-001's submodule, closed-folder and long-number findings walked through the new
  triage: any code for them is on the person's yes or listed in the summary with why. The same for, with ages 0 to 120, 121 accepted (a bug by
  class), 500 accepted (one row) and 500 causing a crash (the person decides)
- Step 6: the gate, and a walk of each row and each class, minor, major and blocker, in rounds 1, 2 and 3: each
  gets exactly one answer to who decides (the rule, the agent or the person) and to whether the drop goes back
- Step 5: the gate, and each row of the table walked through `05_test`, with and without harm, in rounds 1, 2
  and 3, for ages 0 to 120 and for letters only. Each gets exactly one answer
- Step 4: the gate, and a search of the plugin for the old wording of the two changed rules, `same rule`,
  `breaks a promise`, `every Observed`, `under misuse` and `a person types`

**Riskiest step: 3.** The labels sit beside the classes, the levels and the repeat rule, and a gap between
them leaves a finding with two answers.

## Risks

- An agent calls a real fault "outside" to avoid work. The summary names each one with its reason, and harm
  from such an input comes to the person.
- `CONTEXT.md` grows, and every stage reads it. The rule is written there once and nowhere else.
- A project updated in the middle of a drop has a `test.md` with no `Input` column. The agent adds the column
  at its next round. No script reads the table. Where its `intent.md` has no range, the range is written with
  the person before the next review.

## Options turned down

See decision record 0016.
