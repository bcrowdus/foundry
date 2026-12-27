---
status: accepted
---

# A plugin never reads another plugin's files; shared files are copied into each

**Date.** Decided 2026-09-12, widened 2026-11-15. Written 2026-12-26.

**Context.** An installed plugin is an isolated copy of its own folder. A path to another plugin or to the repository root finds nothing, and fails without an error.

**Decision.** Each shared file has one source in `shared/` and an identical copy in every plugin that needs it. The validator fails when a copy differs.

**Why.** Found in FOUNDRY.md and AGENTS.md: a plugin cannot reach a sibling, so anything two plugins need has to be inside both.

**Turned down.** Not recorded.

**Consequences.** A change to a shared file is a release of every plugin that carries it.

**Sources.** [678123b](https://github.com/bcrowdus/foundry/commit/678123b); [520dc37](https://github.com/bcrowdus/foundry/commit/520dc37); [PR 9](https://github.com/bcrowdus/foundry/pull/9); FOUNDRY.md, "Procedures, extension files and shared copies".
