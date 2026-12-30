# Plan: expected inputs first, edge cases second

## Files

All in `plugins/foundry-flow/`. What each one says is in `spec.md`, *The rule* and *What changes*. The branch
already holds the table of labels from steps 1 to 6, at version 1.10.0, so these steps replace it.

- `templates/pipeline/CONTEXT.md`
- `templates/pipeline/stages/01_intent/CONTEXT.md` and `references/intent.md`
- `templates/pipeline/stages/02_spec/CONTEXT.md`
- `templates/pipeline/stages/03_plan/references/audit-steps.md` and `playbook-scale.md`
- `templates/pipeline/stages/04_build/CONTEXT.md`
- `templates/pipeline/stages/05_test/CONTEXT.md` and `references/test.md`
- `templates/pipeline/GLOSSARY.md`
- `README.md`
- `procedures/playbook-audit.md`: the renamed section (a departure, found in Build)

## Order

Steps 1 to 6 are in the branch's history. The steps still to build:

7. The rule in `CONTEXT.md`, in place of the table, and the stages before Test brought to match: Intent, Spec,
   the audit and Build.
8. Test and `test.md`: edge cases by the rule, the `Case` column, small findings, repeats and new promises.
   Cut every restatement of the rule to a pointer.
9. The glossary and the README.

Build names each step's commit after its number, so a number is never reused or changed once a
commit names it. A step added later takes the next unused number.

## Tests that prove it

These files are instructions for an agent, so no new unit test can show how they are followed. Each step passes
the gate, `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`.

- Step 7: the gate, and a reading of each file against `spec.md`
- Step 8: the gate, and these cases walked through Test, for ages 0 to 120: age 40 gives a wrong group (fixed);
  "abc" shows an unplanned error (the agent's); age 500 wipes saved records (the person's); and drop-001's
  submodule, closed-folder and long-number findings. Each gets exactly one answer in rounds 1, 2 and 3
- Step 9: the gate, and a search of the plugin that finds none of `Valid input`, `not seen yet`, `Not seen`,
  `Outside`, `Input label`, or `Edge` as a label

**Riskiest step: 8.** Test is where the old lines on what gets fixed meet the new rule, and each earlier try left
a finding with two answers there.

## Risks

- An agent calls a real fault unlikely. The summary lists each edge case with its reason, and serious harm comes
  to the person.
- A project updated in the middle of a drop has an intent with no expected inputs. The agent writes them with the
  person before the next review.

## Options turned down

See decision record 0016.
