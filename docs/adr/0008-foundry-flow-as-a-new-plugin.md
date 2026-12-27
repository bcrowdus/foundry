---
status: accepted
---

# The staged change pipeline is a new plugin, not a rewrite of foundry-sdlc

**Date.** Decided 2026-11-15. Written 2026-12-26.

**Context.** The staged pipeline in Anthropic's AI-Native SDLC Playbook differed from the role-based flow of `foundry-sdlc` in the shape of the flow.

**Decision.** Build `foundry-flow` as a new plugin, and at the time keep `foundry-sdlc` as a second choice. Record 9 replaces the second half: `foundry-sdlc` has been removed.

**Why.** Found in the commit that added the plan: a rewrite would change every stage name, every handoff and the task format at once.

**Turned down.** Rewriting `foundry-sdlc`.

**Consequences.** Two flows existed side by side until `foundry-sdlc` was removed, and a project was to use one of them.

**Sources.** [51ec49d](https://github.com/bcrowdus/foundry/commit/51ec49d).
