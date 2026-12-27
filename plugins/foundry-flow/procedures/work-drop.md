# work-drop: run the stage a drop is in

Read [RULES.md](../RULES.md) first.

## Inputs

- The drop, by number or folder name. Without one, show the board and ask.

## Steps

1. Require `pipelines/flow/CONTEXT.md`. Read it, then `pipelines/flow/FLOW-RULES.md`.
2. Where the framework is available, run
   `python3 <the framework>/tools/install.py <project root> --check`; if the project is behind,
   say so in one line and carry on.
3. A drop the board marks `~` is on its own branch: switch to it first, with the command the board
   prints. Where the working tree holds changes, ask the person before switching.
4. Read the drop's `status:`. An `-ing` status means the stage is in progress: follow its contract
   in `pipelines/flow/stages/`. An `-ed` status waits on the person: show what there is to read and
   the human check, and start the next stage only when they say yes.
5. Do one stage, then stop at its human check.

Commit only what the drop owns: inspect `git status` and stage each file by explicit path.
