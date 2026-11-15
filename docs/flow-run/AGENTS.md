# flow-run — the router

The staged build of [../ai-native-sdlc.md](../ai-native-sdlc.md): the `foundry-flow` plugin. Every
session that works this run starts by reading this file. It names the sessions, the run order, the
rules every stage obeys, and how to resume. Named `AGENTS.md`, not `CLAUDE.md`, so any agent tool
can follow it.

**Status:** written 2026-11-15. No stage has started. The questions the plan left open are answered
in `RUN.md` *Decisions*.

The run copies the shape of [../reorganization-run/AGENTS.md](../reorganization-run/AGENTS.md),
which built the layout this plugin starts in. What is the same is stated again here, so a session
never has to read the earlier run.

## The two sessions

| Name | Role | Starts each stage with |
|---|---|---|
| `foundry-builder` | Does each stage's work, runs its gate, commits, records it in `RUN.md` | "Read docs/flow-run/AGENTS.md and run the next stage." |
| `foundry-reviewer` | Reviews one stage's commits in a fresh context and writes findings to a file. Edits nothing else | The message the builder sends: "Read docs/flow-run/reviewer.md. Review stage NN, range A..B, round N." |

The names are the ones the reorganization run used, so neither session needs renaming. Brinn clears
both with `/clear` between stages. Neither session needs a handoff file: `RUN.md` and the stage
contracts hold everything a fresh context needs. A session's first step is to confirm its own name
(the session list shows "This session is …"); on a mismatch it asks Brinn to `/rename` it and does
nothing else.

**The files are the record; a message only rings the doorbell.** Findings go in
`reviews/NN-round-N.md`, decisions in `RUN.md`. A message that does not arrive delays the run and
loses nothing.

## Run order

The stages follow the build order in [../ai-native-sdlc.md](../ai-native-sdlc.md), *Build order*,
which follows the playbook's dependency graph (p.9): each stage uses only what earlier stages built.

| # | Stage | Build-order phase | Contract |
|---|---|---|---|
| 01 | foundation | 1 | [stages/01_foundation/CONTEXT.md](stages/01_foundation/CONTEXT.md) |
| 02 | workspace | 1 | [stages/02_workspace/CONTEXT.md](stages/02_workspace/CONTEXT.md) |
| 03 | plan and build | 1 | [stages/03_plan_and_build/CONTEXT.md](stages/03_plan_and_build/CONTEXT.md) |
| 04 | guardrails | 1 | [stages/04_guardrails/CONTEXT.md](stages/04_guardrails/CONTEXT.md) |
| 05 | first proof | 1, its proof | [stages/05_first_proof/CONTEXT.md](stages/05_first_proof/CONTEXT.md) |
| 06 | design and verify | 2 | [stages/06_design_and_verify/CONTEXT.md](stages/06_design_and_verify/CONTEXT.md) |
| 07 | review and release | 3 | [stages/07_review_and_release/CONTEXT.md](stages/07_review_and_release/CONTEXT.md) |
| 08 | evals | 4 | [stages/08_evals/CONTEXT.md](stages/08_evals/CONTEXT.md) |
| 09 | maintain | 5 | [stages/09_maintain/CONTEXT.md](stages/09_maintain/CONTEXT.md) |
| 10 | release | — | [stages/10_release/CONTEXT.md](stages/10_release/CONTEXT.md) |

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
   finding blocked. **At most three rounds.** A blocking finding still open after round 3 goes to
   Brinn.
6. **Builder** reports to Brinn in plain words: what the stage changed, the gate result, the
   review result, and anything he must decide. **Brinn reviews and says yes or no.**
7. On his yes, the **builder** writes the date in *Approved*, commits `RUN.md` and the review
   files, and pushes. Then it stops. Brinn clears both sessions.

## Rules every stage obeys

- **`AGENTS.md` at the repository root binds every change**: the portable and adapter tiers, no
  reaching another plugin, standard-library scripts only, the plain-language standard, a procedure
  that names the action and never the tool, an adapter file that holds its settings and one pointer
  line.
- **foundry-flow is built in the final layout from the start**, as foundry-productivity was: every
  skill and agent is a pointer to a file in `procedures/`, listed in `PROCEDURES.md`, and
  `validate_repo.py` lists the plugin as converted from stage 01.
- **foundry-sdlc is not changed**, except to re-copy a shared document from `shared/`, which
  `validate_repo.py` requires to be byte-identical in every plugin that carries it. foundry-flow
  copies from foundry-sdlc; it never edits its rules, skills, procedures or documents. A project
  uses one of the two, never both. (Exception added 2026-11-15, Brinn, after stage 01's review:
  this rule said only "foundry-sdlc is not changed", which contradicted the validator whenever a
  stage changed `shared/PRECEDENCE.md`.)
- **Do only the stage's one job.** Something found outside it goes in `RUN.md` under *Found along
  the way*, for Brinn, not into this stage's commits.
- **Never rewrite history.** No amend, no rebase, no force-push. A fix is a new commit, so every
  review range stays valid.
- **Stage by explicit path.** Never `git add -A` or `git add .`.
- **A decision the plan did not make stops the stage.** The builder writes it in `RUN.md` under
  *Decisions*, as a question with a recommendation, and asks Brinn. It does not choose and go on.
- **Evidence, not opinion.** A gate result is a command and its exit code, pasted, never a summary
  of it.
- **Every hook is tested by piping hook input into it** — a case it must block, a case it must
  allow, input that is not JSON — and the runs are pasted in the gate evidence.
- **Hooks and scripts run on Mac and Windows**: standard-library Python invoked through the
  interpreter, paths built with `pathlib`, no bash and no `jq` (*Mac and Windows* in the plan).

## The eval line

`claude plugin eval` cannot run a case from its bare form. Every gate here uses the line Brinn
decided in the reorganization run (its `RUN.md`, *Decisions*, 2026-11-15):

```bash
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

foundry-flow has no baseline from before; each stage that adds a skill adds its eval cases, and a
later stage's run must not score any earlier case lower.

## Commits

**Brinn's standing yes for this run (2026-11-15).** The builder commits each stage before review,
without asking each time, so the reviewer has a fixed range and Brinn reviews the same commits. It
pushes only after Brinn's yes at step 7. If Brinn says no, the builder undoes the stage with a new
revert commit.

## Branch and pull request

Both sessions work in the same folder on disk, so they always see the same files, committed or
not. The run uses the branch `feature/foundry-flow`, made from `main` after the reorganization
merged. The plan files go in with stage 01's first commit. Stage 10 opens one pull request, and
Brinn runs the full review on it (Brinn, 2026-11-15).
