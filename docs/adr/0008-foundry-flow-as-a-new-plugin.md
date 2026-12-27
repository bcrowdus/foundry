---
status: accepted
---

# The staged change pipeline is a new plugin, not a rewrite

**Date.** Decided 2026-11-15. Written 2026-12-26.

**Context.** The staged pipeline in Anthropic's AI-Native SDLC Playbook differed in shape from the role-based flow that Foundry had then.

**Decision.** Build `foundry-flow` as a new plugin.

**Why.** Found in the commit that added the plan: a rewrite would change every stage name, every handoff and the task format at once.

**Turned down.** Rewriting the role-based flow in place.

**Consequences.** Two flows existed side by side for a time. The role-based one has since been removed.

**Sources.** [51ec49d](https://github.com/bcrowdus/foundry/commit/51ec49d).
