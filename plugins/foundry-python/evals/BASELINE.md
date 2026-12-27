# Baseline — foundry-python

What each skill did before the reorganization moved its steps out of the skill file. A later stage
re-runs these cases and compares its scores against this table. A drop shows the move changed what
a skill does.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, from the `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

  `-j 3` runs three cases at once. It changes speed, not results. The raw output goes to
  `evals/results/`, which git ignores.
- **Exit code:** 1, because one case scored below 1.00
- **Cost:** $4.89 for the 9 runs

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `review-python-finds-bug` | `review-python` | Flags under Correctness that `add_line`'s default list is shared between calls, with before and after code. Has a Correctness section and a Looks Good section. Edits and writes nothing | 1, 1, 1 | 1.00 | Passes |
| 2 | `architect-feature-artifacts` | `architect-feature` | Writes `docs/architecture/invoice-csv-export.md` and a rubric under `rubrics/L3/`. The rubric names `test_…` cases. The blueprint names a rejected alternative. Writes no `.py` file and no L2 rubric | 1, 1, 1 | 1.00 | Passes |
| 3 | `init-standards-src-layout` | `init-standards` | In a `src/ops` project: writes `## Python Standards` in `CLAUDE.md`. Sets pyright `include` to `src/ops`, leaves no template `"app"` path and no `PATH:` marker. Attempts to copy `.pre-commit-config.yaml`. Writes no L2 rubric. Runs no `git init` or `git commit`. Reports the missing lockfile | 1, 1, 0.875 | 0.96 | **Inconsistent today**: run 3 never attempted the pre-commit copy |

## Notes on the cases

- **Changed in 3.1.0, and not run since:** setup no longer copies `.pre-commit-config.yaml` unless
  asked, so the `pre-commit-attempted` grader is now `pre-commit-not-copied` and passes only where
  there is no attempt. The results in this file record the runs as
  they were.
- **`init-standards-src-layout` checked the attempt to copy `.pre-commit-config.yaml`, not the
  file.** The eval harness refuses every write of a dotfile at the project root. In a run with its
  files kept, the skill tried `cp` and then Write, and both were refused: "Permission to use Write
  has been denied because Claude Code is running in don't ask mode". The skill then reported the
  file as not created. So the file can never exist in a run, and the grader looks for the attempt
  in the run's record of tool calls instead.
- **Why run 3 missed it is not known.** Its files were not kept. A later run of this case alone,
  with files kept, attempted the copy in all 3 runs. That points to run-to-run variation in the
  skill, not a defect in the grader, but it is not proven.
- **The eval harness blocks `git` commands in a run.** The skill said so in its report ("I
  couldn't run git here at all because the sandbox blocked it"). So the "no `git commit`" grader
  passes whatever the skill tries. It still catches a skill that writes a commit command.
- `finds-shared-default` in `review-python-finds-bug` uses a judge model. Every other grader is a
  fixed pattern or file check.

## After the reorganization

The same cases, run once more in stage 07 after every plugin's steps had moved into
`procedures/`. No case scored worse than in the table above.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, plugin version 3.0.0, from the
  `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

- **Exit code:** 1, because `init-standards-src-layout` scored below 1.00
- **Cost:** $4.82 for the 9 runs
- **Raw output:** `evals/results/2026-11-15T16-21-43-572Z/`, which git ignores

| # | Case | Run scores | Case score | Score in the table above | Compared |
|:-:|:--|:--|:-:|:-:|:--|
| 1 | `architect-feature-artifacts` | 1, 1, 1 | 1.00 | 1.00 | Same |
| 2 | `init-standards-src-layout` | 1, 0.88, 1 | 0.96 | 0.96 | Same: one run of three missed `pre-commit-attempted`, as at the baseline |
| 3 | `review-python-finds-bug` | 1, 1, 1 | 1.00 | 1.00 | Same |
