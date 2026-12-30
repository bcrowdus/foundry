# Spec: fix only what can really happen, and ask before growing a change

## Approach

The rule on what can really happen is written once, in the pipeline's `CONTEXT.md`, and the stages point to
it. The finding classes stay as they are. Each finding also gets an input label, and the label can take the
decision away from the class. So nothing a script reads changes, and no new class is needed.

## The rule, as `CONTEXT.md` will state it

**Input** is anything the change reads and does not itself make: what a person types, files and folders,
settings, and what another program returns.

**Range.** `intent.md` says under `## Valid input` what is allowed for each input, and where that was seen.
Whatever the rule does not allow is outside it. What a plugin's documents allow is inside it. A change that
reads no input deletes the section.

**Tests** use values inside the range, and one just outside each end, to show it is refused.

**Labels**, for every finding:

| Label | Means | What happens |
| --- | --- | --- |
| Seen | The input exists in real use, and the finding says where | Triage by class, as today |
| Not seen | The range allows it, and no example was found. The finding gives the count | The person decides |
| Outside | The range does not allow it | Class `Theoretical`: one row, no code, no test |
| No input | The finding is about a document, a test or wording | Triage by class, as today |

- **Harm comes to the person**, whatever the label: a crash, lost data, a silent write to a live system, or a
  wrong result with no message. The first fix offered is to refuse the input or warn.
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
  - *Triage*: the labels, and a pointer to the rule. `Theoretical` includes input outside the range.
  - *Levels*: a new fault on real input that worked before is at least major.
  - *The same rule twice*: where every repeat finding that would be fixed is minor, the person chooses: fix it,
    leave it, promise less, or send the drop back. The question says what it affects and whether that can be
    undone. A major or blocker sends the drop back, as today.
  - *A fix that changes behaviour*: a fix that would add behaviour that neither `intent.md` nor `spec.md`
    states is asked about first, with a recommendation.
- `templates/pipeline/stages/05_test/references/test.md`: an `Input` column in the findings table.
- `templates/pipeline/GLOSSARY.md`: range and the four labels; *Triage* and `Theoretical` updated.
- `README.md`: the two paragraphs on what counts as a bug and on the return to Spec.
- `.claude-plugin/plugin.json`: 1.9.1 to 1.10.0.

## Out of scope

- The released pipeline in `pipelines/flow/`.
- What a review after a return covers, when Spec may be skipped, and the Done log. Each has a post office entry.
- Review skills from other plugins. They are given the range, and the triage labels what they report.

## Rules and records it cannot satisfy

None.

## Open questions

- **A check in the intent no longer matches.** It says that drop-001's submodule, closed-folder and long-number
  findings get no code. Under the harm rule, each is a wrong pass or a crash, so it comes to the person.
  Recommended: change the check to "none gets code without the person's yes".
- **Which repeat findings force a return?** By level alone, a wrong result on input that was never seen can be
  major, and would send the drop back. Recommended: only a major or blocker labelled Seen or No input forces
  it. For Not seen, the person chooses. This changes what the intent says.

## Decisions at the spec read

None yet.
