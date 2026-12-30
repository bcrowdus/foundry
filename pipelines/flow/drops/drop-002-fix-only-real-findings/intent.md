---
status: Testing
type: feature
adr: 0016
audit: no
---

# foundry-flow: fix only what can really happen, and ask before growing a change

## Problem

Most of drop-001's effort went into minor cases. It took four passes of Test, seven rounds of three reviews
each, and went back to Spec three times. Each return was started by minor findings. Reviews also caught real
problems, such as a correct merge being refused, and those must still be caught.

Three rules in the pipeline let this happen.

1. **A finding is a bug once it can be reproduced**, even in a test set up only for that. So a promise
   written too widely turns a "what if" into a bug that must be fixed. In drop-001, submodules, which this
   repository does not have, and folders git cannot open got code and tests. Both were later taken out.
2. **A second finding in the same rule sends the drop back to Spec, whatever its size.** The person has no
   choice then.
3. **A fix may add a new promise to the spec, and the agent only says so afterwards.** In drop-001 one fix
   added a rule for when git fails. The next round found four faults in it, and the rule grew again.

## Outcome

**Expected inputs and outputs first, edge cases second.** State what goes in and what should come out, test
that first, and fix what fails. Anything else is an edge case: fix it only if it is likely or harmful enough to
matter, otherwise note it and move on.

- The intent says what is expected: what goes in and what should come out. An example: "a person's age, 0 to
  120; the output is their age group". What a plugin's documents allow is expected.
- An edge case that could do serious harm goes to the person, with how likely it is and a recommendation.
  Serious harm is lost data, a live system changed without saying, or a wrong result that looks right, or a security hole.
- The agent decides every other edge case, and lists each with how likely, how bad and what it did.
- An edge case never sends the drop back.

**Small findings are the agent's.** A minor bug found at the second round, a minor repeat, a minor suggestion
and a minor problem nobody can reproduce are fixed or left by the agent, and listed with why. A major or
blocking repeat on an expected input, or on no input at all, sends the drop back.

**The person is asked before a fix adds a promise.** Where a fix at Test would add behaviour that neither
the intent nor the spec states, the agent asks first, and recommends an answer.

## Affected

In `plugins/foundry-flow/templates/pipeline/`. Each rule is written in one place and the others point to it.

- `CONTEXT.md`: the rule on expected inputs and edge cases.
- `stages/01_intent/CONTEXT.md` and its `references/intent.md`: expected inputs and outputs.
- `stages/02_spec/CONTEXT.md`: promise only what the project needs.
- `stages/03_plan/references/audit-steps.md` and `playbook-scale.md`: which awkward examples count.
- `stages/04_build/CONTEXT.md`: test the expected first.
- `stages/05_test/CONTEXT.md` and `references/test.md`: edge cases, small findings, repeats, new promises, and
  what each review is given.
- `GLOSSARY.md`, `README.md`.
- `plugins/foundry-flow/.claude-plugin/plugin.json`: a higher version.

## Constraints

- The pipeline's locked rules stay.
- Only `plugins/foundry-flow/` changes. `pipelines/flow/` is the released pipeline.
- The rules hold for work that goes through the pipeline, not for skills used outside it.

## Terms and decisions

Earlier decisions about a table of input labels are replaced by the entry below. Git holds them.

- Decided by the person, 2026-12-29: the three changes are one drop.
- Decided by the person, 2026-12-30: what a plugin's documents allow counts as expected.
- Decided by the person, 2026-12-30: the agent decides small findings.
- Decided by the person, 2026-12-30, at the second pass of Test: the rules were too hard to follow. They are
  rewritten around two steps, expected inputs and outputs first and edge cases second, judged by how likely
  and how harmful. This replaces the labels, the table, the `not seen yet` mark and the "wrong kind" rule.
- Decided by the person, 2026-12-30, at Test: a security hole counts as serious harm.

## Open questions

None.

## Done when

- [ ] manual: the person reads the changed contracts and sees each outcome above, written in one place
- [ ] manual: the person reads how drop-001's submodule, closed-folder and long-number findings would be
      treated under the new rules, and sees that each is an edge case: the person's where it could do serious harm,
      otherwise the agent's and listed with why
- [ ] The repository's checks and tests pass: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
