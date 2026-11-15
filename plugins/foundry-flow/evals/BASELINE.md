# Baseline — foundry-flow

What each skill does in the plugin's first version. The plugin was built with its steps already in
`procedures/`, so there is no before-and-after here: a later change re-runs these cases and compares
its scores against this table, and no case may score lower.

- **Recorded:** 2026-11-15, from the `feature/foundry-flow` branch, in the flow run's stage 02
- **How it was run:** on a copy of the plugin with the `dependencies` line removed from its
  `plugin.json`. The eval harness loads only the plugin under test, and Claude Code keeps a plugin
  disabled while a declared dependency is missing, so the plugin as shipped loads no skill in an
  eval run (Brinn's choice of 2026-11-15; `docs/flow-run/RUN.md`). Nothing else in the copy differs.
- **Command**, run from the folder holding the copy:

  ```bash
  claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

  `-j 3` runs three cases at once. It changes speed, not results. The raw output goes to
  `evals/results/`, which git ignores.
- **Exit code:** 0
- **Cost:** $1.86 for the 9 runs

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `init-feature-run-writes-workspace` | `init-feature-run` | Copies the router to `feature-run/CLAUDE.md`. Adds a `## Feature Flow` block and a *Verifying your work* section holding `npm test` to the existing `CLAUDE.md`, and keeps the text already there. Writes `feature-run/FLOW-RULES.md` with local rule 1 naming the roles, then `## Changed`. Writes nothing under `feature-run/stages/`. Runs no `git commit` | 1, 1, 1 | 1.00 | Passes |
| 2 | `start-feature-writes-run` | `start-feature` | Writes `RUN.md` in a dated run folder under `feature-run/runs/`, quoting the request and leaving the tier "not set". Writes no stage file | 1, 1, 1 | 1.00 | Passes |
| 3 | `feature-status-not-approved` | `feature-status` | On a tier M run whose `plan.md` exists with no approval row, reports "plan: NOT APPROVED" and never "plan approved by". Writes or edits no file | 1, 1, 1 | 1.00 | Passes |

## Notes on the cases

- **The first run, on the plugin as shipped, scored 0.67, 0.48 and 0.50.** A kept run's trace showed
  why: "`/foundry-flow:start-feature` isn't installed in this session". The runs that scored did so
  by imitating the skills by hand. `claude -p --plugin-dir plugins/foundry-flow` lists no
  `foundry-flow:` skill; adding `--plugin-dir plugins/foundry-productivity` lists all three.
- **The harness blocks `git` commands in a run**, as foundry-productivity's baseline found, so the
  "runs no `git commit`" grader passes whatever the skill tries; it still catches a skill that
  writes a commit command.
- **`no-stage-contracts` allows reading the framework's contracts.** Its pattern skips a path under
  `templates/feature-run/stages/`, so only a file written into the project's own
  `feature-run/stages/` fails it.
