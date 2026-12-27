---
status: accepted
---

# Foundry ships as separately installable plugins from one repository

**Date.** Decided 2026-09-12. Written 2026-12-26.

**Context.** Three repositories had drifted apart, each with its own marketplace, version and install step, and one idea built twice. They were merged into a single plugin on 2026-08-16. That plugin made a project that wanted one part install all of it.

**Decision.** Keep one repository and publish separate plugins from it, each installing and versioning on its own.

**Why.** Found in FOUNDRY.md: one repository gives one place to change a shared idea and one set of checks, and separate plugins let a project install only what it wants.

**Turned down.** The single plugin, which forced people to install everything. Three repositories, which had drifted.

**Consequences.** Command prefixes changed with the plugin names. Plugin versions no longer move together.

**Sources.** [9140338](https://github.com/bcrowdus/foundry/commit/9140338); [678123b](https://github.com/bcrowdus/foundry/commit/678123b); [PR 2](https://github.com/bcrowdus/foundry/pull/2); FOUNDRY.md, "Why separate plugins out of one repository".
