---
kind: idea
priority: later
raised_by: Brinn, at drop-001 Spec
date: 2026-12-28
---

# Feature for foundry-flow: fix only problems that can really happen

## Problem

Reviews reach past what a change is for. They find things that are possible but never happen in the project,
and the pipeline then has them fixed. A performance problem is one only when it becomes one. The same goes
for edge cases.

The triage rules at Test already say that a bug is observed, not imagined, and that a problem which needs an
environment the code does not run in is not fixed. But a finding that breaks a promise in the intent or the
spec is Observed as soon as someone can make it happen, even in a test set up only for that. So a promise
written too widely turns a "what if" into a bug that must be fixed.

## Why it matters

In drop-001 the spec said how every kind of file in a plugin is compared. A review showed that this was not
true for submodules, which this repository does not have, or for folders that git cannot open. Both got code
and tests. The code for the folders had bugs of its own. That took another review round and sent the drop
back to Spec, where both were taken out again.

## Outcome

A finding is fixed only if one of these is true:

- It can happen in this project as it is really used.
- It breaks the main purpose of the change in normal use.

Any other finding gets one line in the record, with no code and no test. Where the spec or the intent promises
more than the project needs, the promise is made smaller instead of the code being made bigger.

A crash, lost data or a silent write to a live system stays a bug as the triage rules say today.

## Affected

In `plugins/foundry-flow/templates/pipeline/`. The rule is written once, in `CONTEXT.md`, which every stage reads,
and the other places point to it:

- `CONTEXT.md`: the rule itself.
- `stages/05_test/CONTEXT.md`, *Triage: a bug is observed, not imagined*: the classes Observed and Theoretical.
  Every finding goes through triage, so this also covers review skills that come from other plugins.
- `stages/02_spec/CONTEXT.md`: promise only what the project needs.
- `stages/03_plan/references/audit-steps.md`: the plan audit asks for rules on cases too.
- `GLOSSARY.md`: the finding classes.

The rule holds only for work that goes through the pipeline. For skills used outside it, each person puts it in their own
`CLAUDE.md`.

## Done when

- The rule is written in one place, and Spec, the plan audit and Test point to it.
- The triage rules send a finding that cannot happen in the project to one line in the record, also where the
  spec's wording covers it.
- The Spec stage and the plan audit ask whether a case can happen before a rule is written for it.

## Open questions

- Who decides that something cannot happen in the project: the agent, with the reason in the record, or the
  person?
- A plugin is used in other people's projects. Does "as it is really used" cover those too?
