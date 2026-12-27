---
status: proposed
---

# A project extends a plugin with its own rules file and cannot replace a locked rule

**Date.** Decided 2026-11-15. Written 2026-12-26.

**Context.** A project's own rules could only go in a section of its `CLAUDE.md`.

**Decision.** Each plugin reads a rules file the project owns. Each plugin lists its locked rules in a table in `RULES.md`; a project may make one stricter but never replace it, in that file or in `CLAUDE.md`.

**Why.** Found in the reorganization plan and run log: without a lock, a project could switch off a safety rule.

**Turned down.** A marker on each locked rule, because the rulesets are laid out differently and one table needs one check.

**Consequences.** A project that replaces an unlocked rule names the rule and says why.

**Sources.** [PR 9](https://github.com/bcrowdus/foundry/pull/9); the reorganization plan (`docs/foundry-reorganization.md` in git history at `252604d`); the reorganization run log (`docs/reorganization-run/RUN.md` in git history at `252604d`).
