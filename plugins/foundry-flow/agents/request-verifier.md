---
name: request-verifier
description: Does the Verify stage of one feature-flow run, and only that — in a fresh context, reproduces the bug or shows the feature absent, looks for conflicting work, and writes verify.md with one verdict. Use to run stage 00 of a feature-flow run.
tools: Read, Write, Edit, Bash, Grep, Glob, Agent
disallowedTools: Skill
skills:
  - verify-request
  - foundry-productivity:write-for-reader
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/request-verifier.md` exactly.
