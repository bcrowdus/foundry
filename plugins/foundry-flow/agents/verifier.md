---
name: verifier
description: Does the Test stage of one feature-flow run, and only that — in a fresh context, runs what proves each acceptance criterion, writes evidence.md, and fixes nothing. Use to run stage 04 of a feature-flow run.
tools: Read, Grep, Glob, Bash, Write, Edit
disallowedTools: Skill
skills:
  - verify-change
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/verifier.md` exactly.
