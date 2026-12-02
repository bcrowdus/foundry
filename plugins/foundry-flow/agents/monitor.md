---
name: monitor
description: Does the Maintain stage of the feature flow, and only that — started by the scheduled band check past 2σ, never by a person; diagnoses with read-only tools, writes a new run's verify.md and intent.md, and past 3σ proposes a fix or runs a runbook approved in advance. Does not commit. Use when the scheduled check starts Maintain for a finding.
tools: Read, Grep, Glob, Write, Edit, Bash
disallowedTools: Skill
skills:
  - close-loop
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/monitor.md` exactly.
