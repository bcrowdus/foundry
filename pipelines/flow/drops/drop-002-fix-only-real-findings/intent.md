---
status: Specifying
type: feature
adr: 0016
audit:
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

**Only what can really happen is fixed.**

- For each input the change reads, the intent says what is valid, as a rule for what is allowed, and where
  it was seen in real use, or `not seen yet`. An example: "a person's age, 0 to 120, seen in the sign-up
  form".
- Tests use values inside the range and at its edge, to show what is refused. Which values, and what counts
  as outside the range, are in `spec.md`, *The rule*.
- Every review is given the range.
- Every finding says where its input stands, and that decides what happens:

| Label | Where the input stands | What happens |
| --- | --- | --- |
| No input | No input value is involved: a document, a test, wording, or a fault no input sets off | Triage as today |
| Seen | A value that exists in real use, with where it was found. Also any allowed value of an input marked `not seen yet` | Triage as today |
| Edge | The value just outside the range | Triage as today |
| Not seen | The range allows it, the input is in real use, but no example of this value was found | With no harm, the agent decides and the summary says what it did and why. With harm, the person decides, and the question gives the count, such as "0 of 52 files" |
| Outside | Further out than the value just outside the range, or a value of the wrong kind, such as empty or letters for a number | One row, no code and no test. With harm, the person decides |

- Harm is a crash, lost data, a silent write to a live system or a wrong result with no message. It goes to the
  person where the input is `Not seen` or `Outside`. Refusing the input or warning is tried first.
- What a plugin's documents allow is part of the range, even where this repository never does it.
- The agent decides that an input is outside the range. The summary names each such finding with the reason,
  even where it seems obvious, and says what the expected inputs are, so the person need not remember them.
- Where a finding shows that the range is wrong, the range is corrected first, with the person. The record
  says the date and what the old range claimed.
- A new fault on real input that worked before is at least major.
- Where the spec or the intent promises more than the project needs, the promise is made smaller.

**Small findings are the agent's, and do not force a return.** A minor bug found at the second round, a minor
repeat in the same rule, a minor suggestion and a minor problem nobody can reproduce are fixed or left by the
agent, and listed with why. The person is asked about major and blocking ones. A major or blocking repeat sends
the drop back where it is labelled Seen, Edge or No input; for one on a value never seen that does harm, the person chooses. A harmless
one is the agent's at every level.

**The person is asked before a fix adds a promise.** Where a fix at Test would add behaviour that neither
the intent nor the spec states, the agent asks first, and recommends an answer.

## Affected

In `plugins/foundry-flow/templates/pipeline/`. Each rule is written in one place and the others point to it.

- `CONTEXT.md`: the rule on what can really happen.
- `stages/01_intent/CONTEXT.md` and its `references/intent.md`: valid input, with where it was seen.
- `stages/02_spec/CONTEXT.md`: promise only what the project needs.
- `stages/03_plan/references/audit-steps.md`: the audit's awkward examples stay inside the range and just
  outside it. In drop-001 an audit led to code for a version number of 5,000 digits.
- `stages/05_test/CONTEXT.md`: triage, *The same rule twice*, *A fix that changes behaviour*, and what each
  review is given.
- `GLOSSARY.md`: the finding classes and the five labels.
- `stages/03_plan/references/playbook-scale.md`: the same meaning of "input".
- `stages/04_build/CONTEXT.md`, `stages/05_test/references/test.md` and `README.md`.
- `plugins/foundry-flow/.claude-plugin/plugin.json`: a higher version.

## Constraints

- The pipeline's locked rules stay.
- Only `plugins/foundry-flow/` changes. `pipelines/flow/` is the released pipeline.
- The rules hold for work that goes through the pipeline, not for skills used outside it.

## Terms and decisions

- The labels sit beside the triage classes (Observed, Plausible, Choice, Untested, Theoretical, Note).
  Spec or Plan settles how the two fit in one table.
- This widens the post office entry the drop came from. That entry dropped every case that cannot happen
  "in the project as it is really used". A value allowed but not yet seen is now the
  agent's to decide, or the person's where it does harm.
- Decided by the person, 2026-12-29: changes 1 to 3 are one drop.
- Decided by the person, 2026-12-30: a crash or lost data from input outside the range goes to the person.
  This replaces the post office entry, which kept it a bug.
- Decided by the person, 2026-12-30: the agent decides that an input is outside the range, and always states
  why and what the expected inputs are.
- Decided by the person, 2026-12-30: what a plugin's documents allow counts as in range.
- Decided by the person, 2026-12-30, at Spec: drop-001's three findings may get code on the person's yes.
- Decided by the person, 2026-12-30, at Spec: a major finding on an input never seen does not force a return.
- 2026-12-30: the Playbook audit sent the drop back to Spec. The rule in question is what counts as outside
  the range: the value just outside each end had two answers. `spec.md` is to state it, once. Edge cases
  tried, for ages 0 to 120: 121 and -1 accepted are bugs by class; 5,000 accepted is one row; 5,000 causing a
  crash goes to the person; for a rule with no ends, such as letters only, an accepted digit is a bug.
- Decided by the person, 2026-12-30: the value just outside is not `Outside`; an input never seen is written
  as `not seen yet`; `send the drop back` stays a choice; every other finding of the audit is fixed too. The
  findings still to apply: old Test and glossary lines that give a second answer, two meanings of "input", an
  open drop with no range, label names, "two paragraphs" of the README, and the list of affected files.
- Decided by the person, 2026-12-30, at Test: harm comes to them only from an input never seen or outside the
  range. This narrows the rule that it always did, which would have asked about ordinary bugs.
- Decided by the person, 2026-12-30, after Test round 2: one table says where an input stands, with a fifth
  label, `Edge`, for the value just outside the range.
- Decided by the person, 2026-12-30, after Build: the aim is clearer rules without more findings coming back to
  them. A harmless finding on a never-seen value is decided by the agent, and a new input counts as seen within
  its range.
- Decided by the person, 2026-12-30, after Build: the agent decides small findings too. This replaces their
  choice on minor repeat findings.
- 2026-12-30: the second Playbook audit sent the drop back to Spec. The rule in question is who decides a
  serious, harmless finding on a never-seen value; `spec.md` states it, once. Decided by the person: the agent,
  and it lists what it did and why. Cases tried, for ages 0 to 120 with 18 to 90 in use: age 5 refused with a
  message at round 1 or repeated at round 2 is the agent's; age 5 giving a wrong total with no message is the
  person's; age 40 refused, major, repeated, and 121 accepted, major, repeated, go back to Spec; 500 causing a
  crash is the person's, with no forced return. The other six findings are fixed: the README's round 3 and the
  glossary's `Choice`; no failing test where none can exist; the plan's step 3 and step 6 tests; the label
  count; the new-input rule said twice.
- Decided by the person, 2026-12-30, at Test: a value of the wrong kind, such as "abc" for an age, is
  `Outside` the range.
- 2026-12-30: the second pass of Test, round 2, sent the drop back to Spec under the released rule on a repeat
  finding. The rule in question is which values are `Outside`. `spec.md` states it, once.

## Open questions

None.

## Done when

- [ ] manual: the person reads the changed contracts and sees each outcome above, written in one place
- [ ] manual: the person reads how drop-001's submodule, closed-folder and long-number findings would be
      treated under the new rules, and sees that any code for them is either on the person's yes or listed in the
      summary with why
- [ ] The repository's checks and tests pass: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
