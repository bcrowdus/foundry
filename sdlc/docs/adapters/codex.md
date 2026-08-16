# Codex adapter

**Optional.** This adapter maps the core roles to Codex without changing the SDLC's rules.

Use Codex in the role the issue needs: Architect, Story Editor, Developer, Code Reviewer, or QA.
Give it the current issue packet and the role template from `docs/sdlc/agent-roles/`. Keep the
handoff in the issue or pull request, not only in the conversation.

For Code Review, use a fresh Codex context from the one that implemented the change. For High-risk
work, use a separate review context and, when practical, a different model or provider. Browser or
computer-use checks can support QA when they prove an objective result; they do not replace a
Product Owner judgement.

Codex can support review and QA workflows, as reflected in the official [Codex use cases](https://learn.chatgpt.com/use-cases). The project still chooses its own review command, runtime setup, and evidence location.
