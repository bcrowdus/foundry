---
status: accepted
---

# A brain has its own schema number and written migrations

**Date.** Decided 2026-08-22. Written 2026-12-26.

**Context.** The plugin's rules changed, existing brains did not, and nothing told them.

**Decision.** Give each brain a schema number, write a migration for each step, and show it before it runs.

**Why.** Found in the commit messages: the one older upgrade path never ran, so existing brains missed rule changes.

**Turned down.** A separate version file, because two things to keep in step is a worse failure.

**Consequences.** A rule change that alters a brain's structure needs a migration that is safe to run twice.

**Sources.** [1260229](https://github.com/bcrowdus/foundry/commit/1260229); [d3645b7](https://github.com/bcrowdus/foundry/commit/d3645b7).
