# post-office: note an idea or a bug, or decide on one

Read [RULES.md](../RULES.md) first.

## Inputs

- What the person wants noted, or the entry they want to accept, decline or read.

## Steps

1. Require `pipelines/flow/post-office/CONTEXT.md`. Without it, say the post office is not set up
   here, and that `init-flow` adds it, and stop.
2. Read `pipelines/flow/CONTEXT.md`, `pipelines/flow/FLOW-RULES.md` and that file.
3. Follow it for what was asked. Adding an entry starts no drop and changes no code.

Commit only what you added or changed: inspect `git status` and stage each file by explicit path.
