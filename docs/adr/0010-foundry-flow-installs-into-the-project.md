---
status: accepted
---

# foundry-flow copies its stage files and scripts into the project

**Date.** Decided 2026-11-15 for the stage files, 2026-12-25 for the scripts. Written 2026-12-26.

**Context.** A project's commits need checking even where the plugin is not installed.

**Decision.** `init-flow` installs the stage files and scripts under `pipelines/flow/`.

**Why.** Found in rule 8 of the plugin: the pipeline can be followed and its commits checked without the plugin.

**Turned down.** Not recorded.

**Consequences.** Each project holds its own copy, which has to be updated when the plugin changes.

**Sources.** [51ec49d](https://github.com/bcrowdus/foundry/commit/51ec49d); [PR 18](https://github.com/bcrowdus/foundry/pull/18); plugins/foundry-flow/RULES.md, rule 8.
