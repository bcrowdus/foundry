---
name: developer
description: Does the Build stage of one feature-flow run, and only that — writes plan.md before any code, stops for the technical lead's approval where the tier keeps it, then builds the change test first. Use to run stage 03 of a feature-flow run.
tools: Read, Write, Edit, Bash, Grep, Glob, Agent, AskUserQuestion
disallowedTools: Skill
skills:
  - plan-build
  - foundry-productivity:write-for-reader
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/developer.md` exactly.
