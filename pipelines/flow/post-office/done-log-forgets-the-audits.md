---
kind: bug
priority: later
raised_by: agent, at the review of drop-001
date: 2026-12-29
---

# foundry-flow: the Done log forgets the audits of a drop that went back

## Problem

The Done log says `audit: no` for drop-001, but three Playbook audits ran on it. When a drop goes back to
Spec or Plan, the pipeline makes `audit:` blank and deletes the report. The Done log takes only the last
answer, which was no.

The line should say that audits ran, and what they found.

## Why it matters

A later reader thinks the drop had no second check. The reports can still be read in git history, but
nothing says to look.

## Affected

- `plugins/foundry-flow/templates/pipeline/CONTEXT.md`, *Going back*
- `plugins/foundry-flow/templates/pipeline/stages/06_deploy/references/done-log-line.md`

## Done when

- A drop that had an audit and then went back shows that audit in its Done-log line.
