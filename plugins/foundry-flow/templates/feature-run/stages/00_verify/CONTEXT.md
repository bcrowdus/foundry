# 00_verify — check the request is real before anyone plans it

One job: show, with evidence, whether what was asked for is true and still needed, and route the run
by what was found. The `request-verifier` agent does it, in a context that did not write the
request.

## Inputs

- The run's `RUN.md`: the request in the words of the person who asked, and the tracker link, if
  there is one
- The tracker item, if `RUN.md` links one
- The project's `CLAUDE.md`, foundry-flow's `RULES.md`, and the project's `FLOW-RULES.md`
- The code, the commands and the docs the request names, and the other runs in `runs/`, to look for
  conflicts
- The verify template, `verify.md`, which ships with the framework

**Do not load** the conversation that produced the request, or the reasoning of whoever wrote it.
Check the claim, not the argument for it.

## Process

1. **Restate the claim as one testable sentence**: "running X gives Y", "file F says Z", or "there
   is no way to do W".
2. **Check it.**
   - A bug: reproduce it. Run the command yourself, with its output unfiltered, and write the exit
     code. Or quote the file and line.
   - A feature: show it is absent. Run the nearest command, or search the code and docs, and write
     what came back.
   - A claim only a person can check (what a customer meant, what a policy says): quote what you
     found and set the verdict to needs a decision.
3. **Look for conflicts**: an open run in `runs/` that touches the same thing, or a recent change
   that already did it.
4. **Mark what you found** observed, reproduced or reasoned (rule 10).
5. **Write `00_verify/verify.md`** from the template, with one verdict:

   | Verdict | When | The run |
   | :-- | :-- | :-- |
   | Proceed | The bug reproduces or the feature is absent, and nothing conflicts | Goes on to Plan |
   | Closed | Not a bug, already exists, or already fixed | Ends. Write a `## Summary` for whoever asked (rule 11) |
   | Parked | Shown only by reading, with no run that shows it | Waits until a run shows the fault. Write a `## Summary` |
   | Needs a decision | A conflict, or a question no rule answers | A decision request in `RUN.md` (rule 7) |

6. **Record and commit.** Write the verdict in the stage 00 row of `RUN.md`, then commit
   `verify.md` and `RUN.md` by explicit path (rule 8).
7. **Commit the workspace's set-up, if it is not committed yet.** `init-feature-run` commits
   nothing, so the first run's Verify does it. Where `git status` lists any of
   `feature-run/CLAUDE.md`, `feature-run/FLOW-RULES.md`, `feature-run/runs/.gitkeep` or
   `feature-run/tools/`, or a change to the project's `CLAUDE.md`, commit those paths by name in a
   commit of their own. Read the diff of `CLAUDE.md` first: where it changes more than the
   `## Feature Flow` block and the *Verifying your work* section, leave it out of the commit and
   say so in the report.

## Outputs

- `runs/<run>/00_verify/verify.md`
- `runs/<run>/RUN.md`: the stage 00 row, and a decision request where the verdict needs one

## Gate

- `verify.md` holds the claim, what was run or read and what it showed, and one verdict.
- A closed or parked run has its `## Summary`.
- `verify.md` and `RUN.md` are committed, and so is the workspace's set-up, apart from a
  `CLAUDE.md` holding other changes, which the report names.

## Human check

None on proceed, closed or parked: whoever asked reads a closed or parked summary afterwards, and
nothing waits on it. Starting the run was the person's decision that the work is wanted now. On
needs a decision, the person who owns the question answers it, and the answer is written in
`RUN.md` before the run moves.

## On stop

- **Checking the claim needs something out of reach** (a server that is down, access the agent
  does not have). Write that as the verdict's reason, leave the run at stage 00, and do not guess.
  This is only for the claim itself. Where the claim is shown and only a later stage needs
  something out of reach, the verdict is proceed: name it under the verdict as "to fetch", with who
  fetches it and the first stage that needs it.
- **New evidence disputes a closed verdict.** The run reopens at stage 00, and a fresh
  `request-verifier` checks again.
