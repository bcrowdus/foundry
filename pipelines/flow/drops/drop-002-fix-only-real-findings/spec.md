# Spec: expected inputs first, edge cases second

## Approach

The rule is written once, in the pipeline's `CONTEXT.md`, in a few lines, and the stages point to it. The
finding classes and levels stay as they are. There are no input labels and no table.

## The rule, as `CONTEXT.md` will state it

**Expected first.** `intent.md` says under `## Expected inputs and outputs` what goes in and what should come
out. These are tested first, and a failure is fixed.

**Edge cases second.** Any other input is an edge case. Try the ones near the expected ones. Fix an edge case
only if it is likely or harmful enough to matter. Otherwise note it and move on.

- **Serious harm** is lost data, a live system changed without saying, a wrong result that looks right, or a security hole. An
  edge case that could do it goes to the person, with how likely it is and a recommendation. Refusing the input
  or warning is offered first.
- The agent decides every other edge case. The summary lists each with how likely, how bad and what it did.
- An edge case never sends the drop back or makes round 3 due.
- What a plugin's documents allow is expected, and so is an input the signed-off intent or spec says what to
  do with. One written in to carry out an edge-case fix stays an edge case.
- The bullets on edge cases apply at Build and Test, not at the plan audit.
- Where real use shows that an edge case is normal, it is added to the expected inputs, and the person is told.
- A fix made for an edge case has a test that fails first, where a test can show the fault.

## What changes

All in `plugins/foundry-flow/`, compared with the released 1.9.1.

- `templates/pipeline/CONTEXT.md`: a new section, *What can really happen*, holding the rule above.
- `templates/pipeline/stages/01_intent/CONTEXT.md`, `references/intent.md`: the section
  `## Expected inputs and outputs`, deleted where a change reads no input.
- `templates/pipeline/stages/02_spec/CONTEXT.md`: promise only what the expected inputs need. A wider promise
  is made smaller, with the person.
- `templates/pipeline/stages/03_plan/references/audit-steps.md`, `playbook-scale.md`: the audit's awkward
  examples are findings only where they are likely or could do serious harm.
- `templates/pipeline/stages/04_build/CONTEXT.md`: test the expected inputs first.
- `templates/pipeline/stages/05_test/CONTEXT.md`:
  - Every review is given `## Expected inputs and outputs`. A drop that lacks it writes it with the person
    before its next review.
  - An edge case is handled by the rule, whatever its class. Everything else is handled by class, as today.
  - A new fault on an expected input that worked before is at least major.
  - *Small findings*: a minor bug at round 2, a minor repeat, a minor `Choice` and a minor `Plausible` that no
    test reproduces are fixed or left by the agent, and listed with why.
  - *Round 2* stops Test only for a major or blocker bug, not on an edge case. Fixes that are due are made
    whether or not it stopped.
  - *Round 3* is offered only where round 2 found such a bug and fixing it changed code.
  - *The same rule twice*: a major or blocker repeat that is not an edge case sends the drop back to Spec.
  - *A fix that changes behaviour*: a fix that adds behaviour neither `intent.md` nor `spec.md` states is
    asked about first, with a recommendation.
  - The human check lists what the agent decided.
- `templates/pipeline/stages/05_test/references/test.md`: a `Case` column: `Expected`, `Edge` with how likely
  and how bad, or `-` where no input is involved. A table without it gets it at the next triage.
- `templates/pipeline/GLOSSARY.md`: *expected input*, *edge case* and *serious harm*, pointing to the rule.
  *Triage*, `Observed` and `Choice` say where the agent decides.
- `README.md`: the rule in two sentences, and the return to Spec.
- `.claude-plugin/plugin.json`: 1.10.0.

## Out of scope

- The released pipeline in `pipelines/flow/`.
- What a review after a return covers, when Spec may be skipped, and the Done log.

## Rules and records it cannot satisfy

None.

## Open questions

None.

## Decisions at the spec read

- 2026-12-30: rewritten around two steps, at the person's word: the labels and table were too hard to follow.
- 2026-12-30, at Test: a security hole counts as serious harm.
