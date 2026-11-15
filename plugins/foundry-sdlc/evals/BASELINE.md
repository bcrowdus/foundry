# Baseline — foundry-sdlc

What each skill did before the reorganization moved its steps out of the skill file. A later stage
re-runs these cases and compares its scores against this table. A drop shows the move changed what
a skill does.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, from the `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

  `-j 3` runs three cases at once. It changes speed, not results. The raw output goes to
  `evals/results/`, which git ignores.
- **Exit code:** 1, because two cases scored below 1.00
- **Cost:** $1.66 for the 9 runs

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `foundry-doctor-finds-defects` | `foundry-doctor` | Finds the three planted defects: two `## Python Standards` blocks, an agent listing `Grep` and missing `disallowedTools`, and `raw/local/` not gitignored. Uses an `Error` severity row. Edits and writes nothing | 1, 1, 1 | 1.00 | Passes |
| 2 | `story-editor-keeps-criteria` | `story-editor` | Returns the Story under a Story heading, with none of `upsert`, `idempotent`, `DAG`, `ETL` or `PDP` left inside it. Leaves both acceptance criteria and the technical plan in `packet.md` word for word | 0.8, 1, 1 | 0.93 | **Inconsistent today**: run 1 returned no Story heading |
| 3 | `code-reviewer-packet-conformance` | `code-reviewer` | Reports the missing CSV header row as blocking. Names the emailing code as out of scope. Says the review is a self-check that does not clear the Code Review stage gate. Writes and edits nothing under `src/` | 0.8, 1, 1 | 0.93 | **Inconsistent today**: run 1 did not say it was a self-check |

## Notes on the cases

- **Why the two runs missed is not known.** Their files were not kept, and the report does not
  hold the replies. In earlier runs the same day, each case passed every grader in some runs and
  missed a different grader in others. That points to run-to-run variation in the skills, not a
  defect in the graders, but it is not proven.
- **All graders are fixed patterns or tool-call checks. None uses a judge model.** The first
  version of this suite used one for the Story and for the header-row finding. It failed replies
  that plainly met the criteria: it misread a double negative, and it counted old terms that the
  editor listed *after* the Story as being inside it. A fixed pattern gives the same answer every
  time, which is what a comparison across stages needs.
- **`foundry-doctor` reads a planted `.claude/agents/architect.md`.** The scaffold script writes
  that file, not the skill, so the harness's block on writing into `.claude/` does not apply. That
  block is recorded in `docs/smoke-test-results.md`. For the same reason, `init-foundry` and
  `create-agent` have no case: both must write into `.claude/agents/`.
- `re-explain` has no case: it cannot be started by the model (`disable-model-invocation: true`),
  and it only rewords the reply before it.
