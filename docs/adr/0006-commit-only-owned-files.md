---
status: accepted
---

# A run commits only the files it owns

**Date.** Decided 2026-08-23. Written 2026-12-26.

**Context.** A working tree can hold a person's unfinished changes when a skill commits.

**Decision.** Read the status, stage each file by path, read the staged changes, and stop when an owned file already holds changes this run did not make. Never stage the whole tree.

**Why.** Found in the commit message: staging everything commits a person's unfinished work under the name of the run.

**Turned down.** Staging the whole working tree.

**Consequences.** A run can stop and ask. The validator checks skills that can commit.

**Sources.** [b8d1bed](https://github.com/bcrowdus/foundry/commit/b8d1bed).
