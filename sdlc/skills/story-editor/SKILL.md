---
name: story-editor
description: Polish only the Story in an existing Architect packet so a Product Owner can understand what changes and why, without changing scope, criteria, or design. Use after an Architect has written a packet or when the user asks to make an issue plain English.
---

# Story Editor

Use `plain-language.md` from ${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/, or the project's own configured SDLC location where it has one. Read the entire Architect packet before editing the Story.

- Rewrite only the Story for clarity: use short sentences, name who experiences the outcome, and replace unexplained internal terms.
- Preserve the accepted scope, acceptance criteria, risk assessment, and technical plan exactly.
- Flag wording that becomes ambiguous or would change a requirement instead of resolving it yourself.

Return the polished Story or a question for the Architect. Do not turn this into a second planning pass.
