# reorganization-run — the router

The staged build of [../foundry-reorganization.md](../foundry-reorganization.md). Every session that
works this run starts by reading this file. It names the sessions, the run order, the rules every
stage obeys, and how to resume. Named `AGENTS.md`, not `CLAUDE.md`, so any agent tool can follow it.

## The two sessions

| Name | Role | Starts each stage with |
|---|---|---|
| `foundry-builder` | Does each stage's work, runs its gate, commits, records it in `RUN.md` | "Read docs/reorganization-run/AGENTS.md and run the next stage." |
| `foundry-reviewer` | Reviews one stage's commits in a fresh context and writes findings to a file. Edits nothing else | The message the builder sends: "Read docs/reorganization-run/reviewer.md. Review stage NN, range A..B, round N." |

Brinn names each session once with `/rename`, and clears both with `/clear` between stages. Neither
session needs a handoff file: `RUN.md` and the stage contracts hold everything a fresh context
needs. A session's first step is to confirm its own name (the session list shows "This session is
…"); on a mismatch it asks Brinn to `/rename` it and does nothing else.

**The files are the record; a message only rings the doorbell.** Findings go in
`reviews/NN-round-N.md`, decisions in `RUN.md`. A message that does not arrive delays the run and
loses nothing.

## Run order

| # | Stage | Contract |
|---|---|---|
| 01 | foundation | [stages/01_foundation/CONTEXT.md](stages/01_foundation/CONTEXT.md) |
| 02 | baseline | [stages/02_baseline/CONTEXT.md](stages/02_baseline/CONTEXT.md) |
| 03 | productivity | [stages/03_productivity/CONTEXT.md](stages/03_productivity/CONTEXT.md) |
| 04 | brain | [stages/04_brain/CONTEXT.md](stages/04_brain/CONTEXT.md) |
| 05 | python | [stages/05_python/CONTEXT.md](stages/05_python/CONTEXT.md) |
| 06 | sdlc | [stages/06_sdlc/CONTEXT.md](stages/06_sdlc/CONTEXT.md) |
| 07 | release | [stages/07_release/CONTEXT.md](stages/07_release/CONTEXT.md) |

**The next stage** is the first row of `RUN.md`'s stage table whose *Approved* cell is empty. A
stage with commits but no approval is resumed, not restarted.

## One stage, start to finish

1. **Builder** reads this file, `RUN.md`, and the stage's `CONTEXT.md`, and loads only what the
   contract's *Inputs* name.
2. **Builder** does the work, runs the contract's *Gate*, and commits by explicit path. It writes
   the stage's row in `RUN.md`: the commit range and the gate result.
3. **Builder** sends `foundry-reviewer` the review message, with the range.
4. **Reviewer** follows `reviewer.md`, writes `reviews/NN-round-1.md`, and replies with one line:
   the verdict and the count of findings.
5. **Builder** fixes each blocking finding in a new commit and asks for the next round, if any
   finding blocked. **At most three rounds** (Brinn, 2026-11-15). A blocking finding still open
   after round 3 goes to Brinn.
6. **Builder** reports to Brinn in plain words: what the stage changed, the gate result, the
   review result, and anything he must decide. **Brinn reviews and says yes or no.**
7. On his yes, the **builder** writes the date in *Approved*, commits `RUN.md` and the review
   files, and pushes. Then it stops. Brinn clears both sessions.

## Rules every stage obeys

- **`AGENTS.md` at the repository root binds every change**: the portable and adapter tiers, no
  reaching another plugin, standard-library scripts only, the plain-language standard.
- **Do only the stage's one job.** Something found outside it goes in `RUN.md` under *Found
  along the way*, for Brinn, not into this stage's commits.
- **Never rewrite history.** No amend, no rebase, no force-push. A fix is a new commit, so every
  review range stays valid.
- **Stage by explicit path.** Never `git add -A` or `git add .`.
- **A decision the plan did not make stops the stage.** The builder writes it in `RUN.md` under
  *Decisions*, as a question with a recommendation, and asks Brinn. It does not choose and go on.
- **Evidence, not opinion.** A gate result is a command and its exit code, pasted, never a summary
  of it.

## Commits

**Brinn's standing yes for this run only (2026-11-15).** The builder commits each stage before
review, without asking each time, so the reviewer has a fixed range and Brinn reviews the same
commits. It pushes only after Brinn's yes at step 7. If Brinn says no, the builder undoes the
stage with a new revert commit. Outside this run, the usual rule holds: no commit without asking.

## Branch and pull request

Both sessions work in the same folder on disk, so they always see the same files, committed or
not. The run uses the branch the plan was written on, renamed `feature/foundry-reorganization`
in stage 01 (it was never pushed, so the rename touches nothing remote). The plan files go in with
stage 01's first commit. Stage 07 opens one pull request, and Brinn runs the full review on it.
