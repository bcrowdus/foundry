---
name: reviewer
description: Does the review half of the Deploy stage of one feature-flow run, and only that — in a fresh context, runs the passes REVIEW.md names on the pull request, checks the change against spec.md and plan.md, writes review.md, and fixes and approves nothing. Use to review the pull request of a feature-flow run.
tools: Read, Grep, Glob, Bash, Write, Edit, Agent
disallowedTools: Skill
skills:
  - review-change
  - foundry-productivity:write-for-reader
  - foundry-python:rubric-audit
  - foundry-python:review-python
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/reviewer.md` exactly.
