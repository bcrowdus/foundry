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

**Where a finding's input stands.** Every finding gets one label. Read the table from the top and take the
first row that fits.

| Label | Where the input stands | No harm | Harm |
| --- | --- | --- | --- |
| No input | No input value is involved: a document, a test, wording, or a fault that no input sets off | Triage by class | Triage by class |
| Seen | A value that exists in real use, and the finding says where. Also any value the range allows for an input marked `not seen yet` (a new input) | Triage by class | Triage by class |
| Edge | The value just outside each end, or, for a rule with no ends, any value the rule refuses | Triage by class | Triage by class |
| Not seen | Any other value the range allows, for an input seen in real use. The finding gives the count | The agent decides | The person decides |
| Outside | Only for a rule with ends: further out than the value just outside an end, or a value of the wrong kind, such as empty or letters where a number goes. A rule with no ends has none | `Theoretical`: one row, no code, no test. Where it breaks a written promise, the person decides | The person decides |

**Harm** is a crash, lost data, a silent write to a live system, or a wrong result with no message. Where the
person decides on harm, the first fix offered is to refuse the input or warn.

- **Where the agent decides**, it fixes the finding or leaves it, whatever its class, and the summary lists
  each one with what it did and why, so the person can object. A fix is made with a test that fails first, where a
  test can show the fault. A fix that would add a promise, or change a decision of the person's, is still asked about first.
- **Small things are the agent's.** A finding that is minor, and is a `Choice`, a `Plausible` that no test
  reproduces, an `Observed` bug found at round 2, or a repeat of an earlier one, is decided by the agent in
  the same way, under any label. A harmless `Outside` one still gets no code. Harm from `Not seen` or `Outside`
  is still the person's, and so is a written promise broken on an `Outside` value.
- **A harmless finding labelled `Not seen` is the agent's at every level and in every round.** It does not
  stop Test, send the drop back or make round 3 due.
- **A fix the person chooses is carried out** in the round that found it, with a test that fails first where a
  test can show the fault, whatever the finding's class. Its test may use the value concerned.
- **A written promise on an `Outside` value goes to the person.** Where `intent.md` or the spec promises
  what happens to such a value, such as a message that refuses it, and the code does otherwise, the person
  chooses: fix it, or make the promise smaller.
- **The agent decides that a value is `Outside`.** The summary names each such finding, says why even when it seems obvious, and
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
  range, inside and just outside. A case labelled `Outside` is not a finding.
- `templates/pipeline/stages/04_build/CONTEXT.md`: a pointer to the rule on tests.
- `templates/pipeline/stages/05_test/CONTEXT.md`:
  - Every review is given `## Valid input`, and the spec rule it points to. Where the input was seen stays in
    `intent.md`.
  - The file points to the table above for what each label does, and does not restate it.
  - Where `intent.md` has no range for an input the change reads, the agent writes it with the person before
    any further review.
  - A table in `test.md` with no `Input` column gets one at the next triage.
  - *Triage*: the labels, and a pointer to the rule. `Theoretical` includes input labelled `Outside`.
  - *Levels*: a new fault on real input that worked before is at least major.
  - *Round 3*: a blocker that does harm, labelled `Not seen` or `Outside`, does not send the drop back by itself.
    The person chooses: fix it, leave it or send the drop back. The fix lists of rounds 1 to 3 include a
    finding the person chooses, and one the agent decides to fix under the table. The summary at the human
    check lists what the agent decided.
  - *The same rule twice*: a repeat finding forces the return only where it is major or a blocker and is
    labelled Seen, Edge or No input. For any other major or blocker that would be fixed, save a harmless one labelled `Not seen`, the person chooses:
    fix it, leave it, promise less, or send the drop back. The question says what it affects and whether that
    can be undone. A minor repeat is the agent's.
  - *Round 2*: an Observed bug stops Test and is put to the person only where it is major or a blocker, save a harmless one labelled `Not seen`. Minor
    ones are fixed or left by the agent, and listed.
  - *Round 3* is offered only where round 2 found a major or blocker Observed bug and fixing it changed code.
  - *Triage*: a minor `Choice`, and a minor `Plausible` that no test reproduces, is the agent's. This includes
    what a review set aside.
  - *A fix that changes behaviour*: a fix that would add behaviour that neither `intent.md` nor `spec.md`
    states is asked about first, with a recommendation.
- `templates/pipeline/stages/05_test/references/test.md`: an `Input` column in the findings table.
- `01_intent/CONTEXT.md`, its template, `audit-steps.md` and `playbook-scale.md` say "input, as `CONTEXT.md`
  defines it", in place of "input that a person types or a file supplies".
- `templates/pipeline/GLOSSARY.md`: range and the names of the five labels, pointing to the rule for which
  values each covers and what it does. It does not restate them.
  *Triage*, `Observed`, `Theoretical` and `Choice` updated: the agent decides a minor `Choice`.
- `05_test`: the sentence on repeats reads "A harmless repeat labelled `Not seen`, at any level, is the
  agent's too."
- `README.md`: the choice on other major or blocker repeats is only for one that would be fixed.
- `README.md`: the paragraph on what counts as a bug and on the return to Spec, with the same labels
  and the same words, `blocker` included. Its paragraph on round 3 says the round is offered
  only where round 2 finds a major or blocker bug and its fix changes code.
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
  (Replaced on 2026-12-30 at Build's end: a harmless never-seen one is the agent's, and listed.)
- 2026-12-30, after the audit: the value just outside each end is not `Outside`. An input never seen is
  written as `not seen yet`. `Send the drop back` stays a choice. The other findings are fixed.
- 2026-12-30: a major or blocker finding on an input never seen does not force a return. `intent.md` changed to
  match.
- 2026-12-30, at Test: harm comes to the person only where the input is `Not seen` or `Outside`. Harm on real
  input, and on the value just outside, is triaged by class.
- 2026-12-30: Test round 2 sent the drop back to Spec, under the released rule on a repeat finding. The rule
  in question is what each place an input can stand does. It is now one table, with a fifth label, `Edge`.
- 2026-12-30: the person accepted the table, with the label `Edge`, and signed off this spec.
- 2026-12-30, at Build's end: a harmless finding on a never-seen value is the agent's to decide, and listed in
  the summary. An input marked `not seen yet` is treated as seen for the values its range allows, so its
  findings no longer come to the person. This replaces the earlier decisions that both came to them.
- 2026-12-30: the agent also decides small findings: minor bugs at round 2, minor repeats, minor `Choice`
  findings and minor ones nobody can reproduce. Round 3 is offered only after a serious bug. The person signed
  off this spec.
- 2026-12-30, after the second audit: a harmless finding on a never-seen value is the agent's at every level
  and in every round, major and blocker included. The audit's other six findings are fixed.
- 2026-12-30, at Test: a value of the wrong kind, such as empty or letters where a number goes, is `Outside`.
  The old table gave it no row.
- 2026-12-30: Test round 2 of the second pass sent the drop back to Spec, under the released rule on a repeat
  finding. The rule in question is which values are `Outside`. It is stated once, in the table: the audit
  and the glossary point to it. Proposed, for the person's sign-off: a rule with no ends has no `Outside`, and a
  written promise broken on an `Outside` value goes to the person.
