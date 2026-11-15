---
name: intent-writer
description: Does the Plan stage of one feature-flow run, and only that — asks what the request leaves open and writes intent.md in plain words for the product owner, adding no fact it was not given. Use to run stage 01 of a feature-flow run.
tools: Read, Write, Edit, Bash, Agent, AskUserQuestion
disallowedTools: Skill
skills:
  - capture-intent
  - foundry-productivity:write-for-reader
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/intent-writer.md` exactly.
