---
kind: idea
priority: later
raised_by: agent, at the review of drop-001
date: 2026-12-29
---

# Feature for foundry-flow: after a return, review only what changed

## Problem

When a drop goes back to Spec or Plan and returns to Test, the first round of reviews reads the whole
change again. The limit of three rounds also starts again after each return, so a drop has no limit
on reviews in total.

In drop-001, four passes of Test made seven rounds of three reviews each, which is 21 review runs. The
last pass found nothing to fix.

## Why it matters

Each review run costs time and tokens. The person is not shown how many there have been.

## Outcome

- After a return, the first round covers what changed since the last pass, and the parts that the new
  spec or plan touches.
- Before each new round, the person sees how many review runs the drop has had.

## Affected

`plugins/foundry-flow/templates/pipeline/stages/05_test/CONTEXT.md`, the steps for round 1.

## Done when

- The Test stage says what round 1 covers after a return, and shows the running total.

## Open questions

- Should a change that was written again from a new rule get one review of the whole change?
  Recommended: yes, where most of the code was written again.
