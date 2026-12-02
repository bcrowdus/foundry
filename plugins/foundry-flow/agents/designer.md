---
name: designer
description: Does the Design stage of one feature-flow run, and only that — writes spec.md with its acceptance criteria and how each is checked, classifies the risk, and sets the tier from the triage rubric. Use to run stage 02 of a feature-flow run.
tools: Read, Write, Edit, Bash, Grep, Glob, Agent, AskUserQuestion
disallowedTools: Skill
skills:
  - design-spec
  - foundry-productivity:write-for-reader
  - foundry-python:architect-feature
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/designer.md` exactly.
