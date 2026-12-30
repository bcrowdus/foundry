---
kind: bug
priority: later
raised_by: agent, at drop-002 Test
date: 2026-12-30
---

# foundry-flow: two gaps in the two-step rule

## Problem

The rule is: test the expected inputs and outputs first, and fix an edge case only if it is likely or harmful
enough to matter. Two places are weaker than they look.

1. Claude may leave a small failed code-quality rule found in the second review round. The audit of that rule
   then stays failed, although the pipeline elsewhere expects a failure to be fixed or put to the person.
2. A security hole on an edge case goes to the person. A security hole on an expected input is not named in the
   list of things that count as broken even when nothing is written.

## Why it matters

Either one could let a real fault through without the person being asked.

## Affected

- `plugins/foundry-flow/templates/pipeline/stages/05_test/CONTEXT.md`
- `plugins/foundry-flow/templates/pipeline/GLOSSARY.md`, the `Observed` entry

## Done when

- A failed code-quality rule is fixed or put to the person.
- A security hole on an expected input counts as a bug even when nothing is written.
