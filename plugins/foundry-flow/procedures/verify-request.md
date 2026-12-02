# verify-request — the Verify stage: check the request is real before anyone plans it

Do stage 00, Verify, for one run: show, with evidence, that a bug happens or a feature is absent,
look for work that collides with it, and route the run by what was found. The check is of the claim,
not of the argument for it, so it runs in a context that did not write the request.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block; `feature-run/` when it names none.
- What the person said: the run to work on, by its folder name, or nothing when only one run is
  waiting at Verify.
- The stage contract: the project's own copy at `feature-run/stages/00_verify/CONTEXT.md` if there
  is one, otherwise the framework's
  [templates/feature-run/stages/00_verify/CONTEXT.md](../templates/feature-run/stages/00_verify/CONTEXT.md).
  The contract names everything else to read.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.
- The framework's [verify template](../templates/stage-files/verify.md).

## Steps

1. **Find the run** and read its `RUN.md`. A run waits at Verify while its stage 00 row has no
   result. If the person named no run and more than one waits, list them and ask which. If the
   workspace or the run does not exist, stop and say so.
2. **Check in a context that did not write the request** (rule 9). Where this session wrote the
   request, its `RUN.md`, or the conversation behind it, start the `request-verifier` agent in a
   fresh context and give it only the run's folder name; do not pass on what you know about the
   request. Where no fresh context can be started, go on, and write "self-check: run in the session
   that wrote the request" in `verify.md` and the stage 00 row.
3. **Follow the contract's *Process*.** What the contract leaves to this procedure:
   - **Restate the claim** as one testable sentence before checking anything.
   - **Run it yourself.** Write each command with its output unfiltered and its exit code, as
     `<command>; echo rc=$?`. Never pipe a command into another that hides its exit code. Or quote
     the file and the line.
   - **A feature that already exists** closes the run: show where it is, by the command that runs
     it or the file and line that hold it. **A bug that does not happen** closes it the same way,
     with the run that shows it does not.
   - **Look for conflicts** in the other runs under `runs/` whose Deploy row has no Done date, and
     in the project's recent commits (`git log`), for anything touching the same thing.
   - **Mark what you found** observed, reproduced or reasoned (rule 10). A fault shown only by
     reading is parked, not proceeded with.
   - **Something only a person can get** (a file, a reading from a machine out of reach): where the
     claim itself cannot be checked without it, say so as the verdict's reason, and leave the run at
     Verify. Where the claim is shown and only a later stage needs it, the verdict is proceed, with
     a **To fetch:** line naming who fetches it and the first stage that needs it.
4. **Write `00_verify/verify.md`** from the template, with one verdict. A closed or parked run
   starts with a `## Summary` for the person who asked (rule 11): what was checked, what it showed,
   and why the run ends or waits. Write it with foundry-productivity's write-for-reader procedure,
   by name; where it cannot run, keep the summary you wrote, do not imitate the check, and say so in
   the stage 00 row. A verdict of needs a decision also writes a decision request in `RUN.md`
   (rule 7).
5. **Record.** Write the stage 00 row in `RUN.md`: the file, the verdict with its evidence mark,
   and, for proceed or closed, the date under Done. A parked run and one that needs a decision get
   no Done date: they wait.
6. **Commit by explicit path** (rule 8). Read `git status` first. Commit `00_verify/verify.md` and
   the run's `RUN.md` by name, re-read the staged diff, then commit. Never stage broadly. Where a
   file already held changes this run did not write, stop and ask.
7. **Commit the workspace's set-up, if `git status` shows it uncommitted**, in a commit of its own,
   as the contract's *Process* says: the paths of `feature-run/CLAUDE.md`,
   `feature-run/FLOW-RULES.md`, `feature-run/runs/.gitkeep` and `feature-run/tools/` that git lists,
   and the project's `CLAUDE.md`, each by name. Read the diff of `CLAUDE.md` first; where it changes
   more than the `## Feature Flow` block and the *Verifying your work* section, leave it out and
   say so in the report. Never sweep in anything else `git status` lists.
8. **Report** in plain words: the claim, the verdict and what shows it, the commits made, any
   set-up file left out and why, and where the run goes next: Plan on proceed; nowhere on closed
   or parked; the person who owns the question on needs a decision.

## What the request-verifier never does

- **Fix the bug, or build the feature.** It shows the fault or the gap, and stops.
- **Plan or design.** What the fix should be belongs to Plan and Design.
- **Ask whether the work is wanted.** Starting the run was that decision.

## On stop

Follow the contract's *On stop*. A check that needs a server that is down or access the agent does
not have is written as the verdict's reason, and the run stays at Verify; do not guess.
