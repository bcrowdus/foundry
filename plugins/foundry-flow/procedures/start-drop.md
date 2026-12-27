# start-drop: begin a change

Read [RULES.md](../RULES.md) first.

## Inputs

- What the person wants changed, or fixed, or a post office entry they are accepting.

## Steps

1. Require `pipelines/flow/CONTEXT.md`. Without it, say the pipeline is not set up and stop.
2. Read it, then `pipelines/flow/FLOW-RULES.md`. Where the framework is available, run
   `python3 <the framework>/tools/install.py <project root> --check`; if the project is behind,
   say so in one line and carry on.
3. Choose `defect` for something that is causing a problem and `feature` for something that adds or
   changes value, and a short slug. Say which. Where `pipelines/flow/post-office/` holds an entry
   for this, say so, and start the drop from it with `--from NAME` when the person named it or says
   yes (`pipelines/flow/post-office/CONTEXT.md`).
4. Follow `pipelines/flow/stages/01_intent/CONTEXT.md`.

Commit only what the drop owns: inspect `git status` and stage each file by explicit path.
