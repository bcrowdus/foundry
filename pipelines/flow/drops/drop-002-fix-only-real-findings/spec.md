# Spec: fix only what can really happen, and ask before growing a change

## Approach

The rule on what can really happen is written once, in the pipeline's `CONTEXT.md`, and the stages point to
it. The finding classes stay as they are. Each finding also gets an input label, and the label can take the
decision away from the class. So nothing a script reads changes, and no new class is needed.

## The rule, as `CONTEXT.md` will state it

**Input** is anything the change reads and does not itself make: what a person types, files and folders,
settings, and what another program returns.

**Range.** `intent.md` says under `## Valid input` what is allowed for each input, and where it was seen in
real use, or `not seen yet`. What a plugin's documents allow is inside it. A change that
reads no input deletes the section.

**Tests** use values inside the range, and the value just outside each end, to show it is refused. For a
rule with no ends, such as "letters only", they use one value the rule refuses.

**Outside** is a value further out than the one just outside each end: for an age of 0 to 120, 500 but not
121 or -1. The value just outside must be refused, and a finding that it is not is triaged by class. With no
ends, a finding that a value the rule refuses is accepted is triaged by class too.

**Labels**, for every finding:

| Label | Means | What happens |
| --- | --- | --- |
| Seen | The input exists in real use, and the finding says where | Triage by class, as today |
| Not seen | The range allows it, and no example was found. The finding gives the count | The person decides |
| Outside | As above | Class `Theoretical`: one row, no code, no test |
| No input | No input value from real use is in question: the finding is about a document, a test or wording, a fault that no input sets off, or the value just outside the range | Triage by class, as today |

- **Harm from an input never seen, or outside the range, comes to the person**: a crash, lost data, a silent
  write to a live system, or a wrong result with no message. Harm labelled `Seen` or `No input` is triaged by
  class. The first fix offered is to refuse the input or warn.
- **The agent decides Outside.** The summary names each such finding, says why even when it seems obvious, and
  restates the expected inputs.
- **A wrong range is corrected first**, with the person. `## Valid input` notes the date and what it said before.
- **A promise wider than the range needs** is made smaller, with the person, instead of the code bigger.
- Misuse that is not about an input, such as skipping the hook, is triaged as today.

## What changes

All in `plugins/foundry-flow/`.

- `templates/pipeline/CONTEXT.md`: a new section, *What can really happen*, holding the rule above.
- `templates/pipeline/stages/01_intent/CONTEXT.md`, `references/intent.md`: `## Valid input` asks for each
  input's range and where it was seen.
- `templates/pipeline/stages/02_spec/CONTEXT.md`: promise only what the range needs.
- `templates/pipeline/stages/03_plan/references/audit-steps.md`, step 4: the examples are at the edges of the
  range, inside and just outside. A case further out is not a finding.
- `templates/pipeline/stages/04_build/CONTEXT.md`: a pointer to the rule on tests.
- `templates/pipeline/stages/05_test/CONTEXT.md`:
  - Every review is given `## Valid input`.
  - Wherever this file and the glossary's `Observed` say a finding is fixed or is a bug, its label comes
    first. `Not seen`, and harm from `Outside`, go to the person, also at round 3, where such a blocker does
    not send the drop back by itself. `Outside` is `Theoretical`, also where it loses data. Misuse that is
    not about an input stays as it is.
  - Where `intent.md` has no range for an input the change reads, the agent writes it with the person before
    the next review.
  - *Triage*: the labels, and a pointer to the rule. `Theoretical` includes input outside the range.
  - *Levels*: a new fault on real input that worked before is at least major.
  - *The same rule twice*: a repeat finding forces the return only where it is major or a blocker and is
    labelled Seen or No input. For any other that would be fixed, a minor one or one labelled Not seen, the
    person chooses: fix it, leave it, promise less, or send the drop back. The question says what it affects
    and whether that can be undone.
  - *A fix that changes behaviour*: a fix that would add behaviour that neither `intent.md` nor `spec.md`
    states is asked about first, with a recommendation.
- `templates/pipeline/stages/05_test/references/test.md`: an `Input` column in the findings table.
- `01_intent/CONTEXT.md`, its template, `audit-steps.md` and `playbook-scale.md` say "input, as `CONTEXT.md`
  defines it", in place of "input that a person types or a file supplies".
- `templates/pipeline/GLOSSARY.md`: range and the four labels; *Triage* and `Theoretical` updated.
- `README.md`: the paragraph on what counts as a bug and on the return to Spec.
- `.claude-plugin/plugin.json`: 1.9.1 to 1.10.0.

## Out of scope

- The released pipeline in `pipelines/flow/`.
- What a review after a return covers, when Spec may be skipped, and the Done log. Each has a post office entry.
- Review skills from other plugins. They are given the range, and the triage labels what they report.

## Rules and records it cannot satisfy

None.

## Open questions

None.

## Decisions at the spec read

- 2026-12-30: the check in `intent.md` on drop-001's three findings now says that none gets code without the
  person's yes. Under the harm rule each comes to the person.
- 2026-12-30, after the audit: the value just outside each end is not `Outside`. An input never seen is
  written as `not seen yet`. `Send the drop back` stays a choice. The other findings are fixed.
- 2026-12-30: a major or blocker finding on an input never seen does not force a return. `intent.md` changed to
  match.
- 2026-12-30, at Test: harm comes to the person only where the input is `Not seen` or `Outside`. Harm on real
  input, and on the value just outside, is triaged by class.
