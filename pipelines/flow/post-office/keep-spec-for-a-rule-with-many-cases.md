---
kind: idea
priority: later
raised_by: agent, at the review of drop-001
date: 2026-12-29
---

# Feature for foundry-flow: keep Spec when the change is a rule with many cases

## Problem

The Spec stage is skipped when the intent already says how the change is made. drop-001 skipped it, and
the rule for what counts as a changed plugin was written in the intent and the plan. The second round of
reviews found two faults in that rule, and the drop went back to Spec. The spec then held the rule once,
with a table of 13 cases that were tried with a throwaway version.

That the skipped stage caused the return is an inference: nothing shows that a spec written first would
have held those cases.

## Why it matters

A rule written in two places, without its cases, is found to be wrong late, after the code is built.

## Outcome

A change whose behaviour is a rule with several cases gets a spec, with the rule written once and a
table of the cases.

## Affected

`plugins/foundry-flow/templates/pipeline/stages/02_spec/CONTEXT.md` and
`stages/01_intent/CONTEXT.md`, where they say when to skip Spec.

## Done when

- The two stages say that such a change keeps Spec.

## Open questions

- How many cases make it "a rule with many cases"? Recommended: no number. Ask whether the rule needs a
  table to be understood.
