---
status: proposed
---

# Skill steps live in procedure files that name no tool

**Date.** Decided 2026-11-15. Written 2026-12-26.

**Context.** Most skills held their own steps, so the steps only ran under Claude Code.

**Decision.** Each plugin keeps its steps in `procedures/`, lists them in `PROCEDURES.md`, and keeps only settings and a pointer in the skill or agent file.

**Why.** Found in the reorganization plan: Brinn's reason was that the procedures stay usable if the agent tool changes.

**Turned down.** Leaving the steps in the skill files.

**Consequences.** A procedure names the action and the adapter chooses the tool. Whether a procedure runs in another agent tool had not been tried when this was merged.

**Sources.** [PR 9](https://github.com/bcrowdus/foundry/pull/9); the reorganization plan (`docs/foundry-reorganization.md` in git history at `252604d`).
