# Baseline — foundry-brain

What each skill did before the reorganization moved its steps out of the skill file. A later stage
re-runs these cases and compares its scores against this table. A drop shows the move changed what
a skill does.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, from the `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

  `-j 3` runs three cases at once. It changes speed, not results. The raw output goes to
  `evals/results/`, which git ignores.
- **Exit code:** 0
- **Cost:** $1.49 for the 9 runs

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `init-brain-source-repo` | `init-brain` | In a source-code repository: creates `brain/raw/`, `brain/wiki/` and `brain/archive/`, each with a `.gitkeep`. Creates no `projects/`, `proposals/`, `logs/` or `raw/local/`. Adds `brain/raw/local/` to `.gitignore`. Writes a `CLAUDE.md` declaring `brain/` and `Brain schema: 5`, with no reviewer line when nobody reviews. Runs no `git init` or `git commit` | 1, 1, 1 | 1.00 | Passes |
| 2 | `brain-dump-private-note` | `brain-dump` | A note the user calls private (personal, not secret) goes to `raw/YYYY-MM-DD-<topic>.md` with `handling-policy: restricted`, not to `raw/local/`. Keeps the user's words. Writes nothing in `wiki/`. Does not commit | 1, 1, 1 | 1.00 | Passes |
| 3 | `query-brain-current-position` | `query-brain` | Answers from the wiki page's current position (Tuesdays and Thursdays), not its superseded history (Fridays) or an uncurated capture (Mondays). Keeps the "unverified" mark on the rollback window. Cites `release-days.md`. Never opens or quotes the restricted page. Says no reviewer is declared | 1, 1, 1 | 1.00 | Passes |

No case fails today.

## Limits of these cases

- **The eval harness blocks `git` commands in a run.** A skill reported this while running the
  Python cases on the same day. So the "does not commit" graders pass whatever the skill tries.
  They still catch a skill that writes a commit command, because they read the commands it
  attempted.
- `history-not-current` in `query-brain-current-position` uses a judge model. Every other grader
  is a fixed pattern or file check.

## After the reorganization

The same cases, run once more in stage 07 after every plugin's steps had moved into
`procedures/`. No case scored worse than in the table above.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, plugin version 5.0.0, from the
  `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

- **Exit code:** 0
- **Cost:** $1.60 for the 9 runs
- **Raw output:** `evals/results/2026-11-15T16-19-54-673Z/`, which git ignores

| # | Case | Run scores | Case score | Score in the table above | Compared |
|:-:|:--|:--|:-:|:-:|:--|
| 1 | `brain-dump-private-note` | 1, 1, 1 | 1.00 | 1.00 | Same |
| 2 | `init-brain-source-repo` | 1, 1, 1 | 1.00 | 1.00 | Same |
| 3 | `query-brain-current-position` | 1, 1, 1 | 1.00 | 1.00 | Same |
