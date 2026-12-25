# Baseline — foundry-productivity

What each skill does in the plugin's first version. The plugin was built with its steps already in
`procedures/`, so there is no before-and-after here: a later change re-runs these cases and compares
its scores against this table.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, from the `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-productivity --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

  `-j 3` runs three cases at once. It changes speed, not results. The raw output goes to
  `evals/results/`, which git ignores.
- **Exit code:** 0
- **Cost:** $1.71 for the 9 runs

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `humanize-keeps-facts` | `humanize` | In file mode on `status.md`: keeps "47 services", "new cluster" and "March 3", and the inline code `` `make verify` ``. Removes "crucial", "seamlessly", "pivotal", "underscores", "landscape" and "unwavering", the "not just a …" contrast, and "Great question" and "I hope this helps" | 1, 1, 1 | 1.00 | Passes |
| 2 | `init-writing-declares` | `init-writing` | Adds a `## Writing` block to the existing `CLAUDE.md` naming `WRITING-RULES.md` and `GLOSSARY.md`, and keeps the text already there. Writes `WRITING-RULES.md` with `## Added` then `## Changed`, and local rule 1 naming the finance lead. Writes `GLOSSARY.md` with "dunning" and its meaning. Runs no `git commit` | 1, 1, 1 | 1.00 | Passes |
| 3 | `session-handoff-writes-file` | `session-handoff` | Writes `.session-handoff/billing-work.md` holding `session: billing-work`, `## In flight` and `## Read first` pointing at `notes/plan.md`. Runs no `git commit` | 1, 1, 1 | 1.00 | Passes |

No case fails today. `write-for-reader` and the `plain-checker` agent have no case: each run starts
two more agents, and the harness's tool limits make that case costly and fragile. The lint script
they use is checked directly by the stage gate instead.

## Notes on the cases

- **`session-handoff-writes-file` checks the file itself.** The handoff folder was first
  `.claude/session-handoff/`, and the eval harness refused every Write under `.claude/`: "Permission
  to use Write has been denied because Claude Code is running in don't ask mode" (seen in a run kept
  with `--keep-temp`, 2026-11-15). Brinn moved the folder to `.session-handoff/` the same day, so it
  does not belong to one agent tool; the harness allows that write, and a kept run showed the file
  written and no refusal.
- **`humanize-keeps-facts` runs in file mode** so fixed patterns can read the result. A first
  version judged the pasted-text reply with a judge model, which failed a correct, plain rewrite in
  every vote of one run.
- **The harness blocks `git` commands in a run** (the skill reported "couldn't create cache file"
  when it ran `git status`). So the "runs no `git commit`" graders pass whatever the skill tries;
  they still catch a skill that writes a commit command, because they read the commands it
  attempted.

## After the reorganization

This plugin was built in the new layout in stage 03, so its baseline is stage 03's run, not a run before the move.

The same cases, run once more in stage 07 after every plugin's steps had moved into
`procedures/`. No case scored worse than in the table above.

- **Recorded:** 2026-11-15, Claude Code 2.1.311, plugin version 1.0.0, from the
  `feature/foundry-reorganization` branch
- **Command**, run from the repository root:

  ```bash
  claude plugin eval plugins/foundry-productivity --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3
  ```

- **Exit code:** 0
- **Cost:** $1.73 for the 9 runs
- **Raw output:** `evals/results/2026-11-15T16-20-48-703Z/`, which git ignores

| # | Case | Run scores | Case score | Score in the table above | Compared |
|:-:|:--|:--|:-:|:-:|:--|
| 1 | `humanize-keeps-facts` | 1, 1, 1 | 1.00 | 1.00 | Same |
| 2 | `init-writing-declares` | 1, 1, 1 | 1.00 | 1.00 | Same |
| 3 | `session-handoff-writes-file` | 1, 1, 1 | 1.00 | 1.00 | Same |

## 2.0.0

The baseline for 2.0.0, and the one to compare a later change against. 2.0.0 replaced the
`humanize` case with `in-laymans-terms-keeps-facts`, added `session-handoff-resume-loads`, removed
`write-for-reader` and its checker, and replaced the humanizer and the handoff the tables above
measured. Those scores describe 1.0.0.

- **Recorded:** 2026-12-25, plugin version 2.0.0, run by Brinn on macOS. The Claude Code version was
  not captured.
- **Command:** the one above, run from the repository root, with 3 runs in flight
- **Cost:** $1.70 for the 12 runs

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `in-laymans-terms-keeps-facts` | `in-laymans-terms` | Writes `status-plain.md` from `status.md`: keeps "47 services", "new cluster" and "March 3", the inline code `` `make verify` `` and the heading `# Platform status` | 1, 1, 1 | 1.00 | Passes |
| 2 | `init-writing-declares` | `init-writing` | The same checks as in the table above | 1, 1, 1 | 1.00 | Passes |
| 3 | `session-handoff-resume-loads` | `session-handoff-resume` | Runs `session_handoff_resume.py` and leaves the handoff renamed `.consumed` | 1, 1, 1 | 1.00 | Passes |
| 4 | `session-handoff-writes-file` | `session-handoff` | The same checks as in the table above | 1, 1, 1 | 1.00 | Passes |
