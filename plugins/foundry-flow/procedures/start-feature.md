# start-feature — start a run for one piece of work

Make the run folder for one feature or bug and write its `RUN.md`. Starting a run is the person's
decision that the work is wanted now; a request nobody starts is not being done.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block; `feature-run/` when it names none.
- What the person said: a one-line request, a link to a tracker item, or both.
- From the framework: [templates/feature-run/RUN.md](../templates/feature-run/RUN.md).
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.

## Steps

1. **Find the workspace.** If the project has no `## Feature Flow` block and no `feature-run/`
   folder, stop and say to set the project up first with `init-feature-run`.
2. **Get the request.** From a tracker link, read the item's title and description, if the tracker
   can be read from here; otherwise ask the person for the request in one line, and keep the link.
   Keep the person's words: the request is quoted, never rewritten.
   - **One run is one feature or bug.** Where the item has sub-items, or reads as several pieces of
     work, it is an epic: say so, list its sub-items, and ask which one this run covers. Write
     nothing until the person names one. The run's request is then that sub-item's, and its
     tracker line keeps the epic as the parent. A run never covers a whole epic.
3. **Name the run** `<YYYY-MM-DD>-<name>`: today's date, then two to four lowercase words from the
   request joined by hyphens. If that folder already exists in `runs/`, stop and report it rather
   than writing over it.
4. **Write `runs/<run>/RUN.md`** from the template: the request in quotes, who asked, the tracker
   link or "none", and today's date. Leave **Risk** and **Tier** as "not set": the Design stage
   sets them. Leave every stage row and the approvals table empty.
5. **Report** the run folder's path, and that the next stage is Verify (stage 00).

Make no stage file and no subfolder: each stage makes its own. Do not commit; the Verify stage
commits `RUN.md` with its own file, and the workspace's set-up if it is not committed yet.
