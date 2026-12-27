---
status: proposed
---

# The staged change pipeline is a new plugin, not a rewrite of foundry-sdlc

**Date.** Decided 2026-11-15. Written 2026-12-26.

**Context.** The staged pipeline in Anthropic's AI-Native SDLC Playbook differs from the role-based flow of `foundry-sdlc` in the shape of the flow.

**Decision.** Build `foundry-flow` as a new plugin and keep `foundry-sdlc` as a second choice. The second half is replaced by the record that removes `foundry-sdlc`.

**Why.** Found in the plan: a rewrite would change every stage name, every handoff and the task format at once.

**Turned down.** Rewriting `foundry-sdlc`.

**Consequences.** Two flows existed side by side, and a project was to use one of them.

**Sources.** the reorganization run log (`docs/reorganization-run/RUN.md` in git history at `252604d`); the plan, as it stood (`docs/ai-native-sdlc.md` in git history at `dd79c2c`).
