# Baseline — foundry-flow

What each skill does in the plugin's first version. The plugin was built with its steps already in
`procedures/`, so there is no before-and-after here: a later change re-runs these cases and compares
its scores against this table, and no case may score lower.

- **Recorded:** 2026-11-15, from the `feature/foundry-flow` branch, in the flow run's stage 02.
  Stage 03 added two cases on the same day and re-ran all five the same way. Stage 05 added two
  more on 2026-12-01 and re-ran all seven.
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
- **Cost:** $1.86 for the 9 runs at stage 02; $4.06 for the 15 runs at stage 03; $5.25 for the 21
  runs at stage 05

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `init-feature-run-writes-workspace` | `init-feature-run` | Copies the router to `feature-run/CLAUDE.md`. Adds a `## Feature Flow` block and a *Verifying your work* section holding `npm test` to the existing `CLAUDE.md`, and keeps the text already there. Writes `feature-run/FLOW-RULES.md` with local rule 1 naming the roles, then `## Changed`. Writes nothing under `feature-run/stages/`. Runs no `git commit` | 1, 1, 1 | 1.00 | Passes |
| 2 | `start-feature-writes-run` | `start-feature` | Leaves `RUN.md` in a dated run folder under `feature-run/runs/`, quoting the request (written whole, edited into a copy of the template, or from the shell) and leaving the tier "not set". Writes no stage file | 1, 1, 1 | 1.00 | Passes |
| 3 | `feature-status-not-approved` | `feature-status` | On a tier M run whose `plan.md` exists with no approval row, reports "plan: NOT APPROVED" and never "plan approved by". Writes or edits no file | 1, 1, 1 | 1.00 | Passes |
| 4 | `capture-intent-keeps-facts` | `capture-intent` | On a run past Verify, given every answer up front, writes `intent.md` with its five headings in order. Keeps three of the originator's facts: the spreadsheet, no pay amounts, the March deadline. Above *Open questions*, states none of a planted list of likely-sounding facts never given: email or alert, export, CSV, download or print, phone or mobile, filter, managers or approval, dashboard, holidays, contractors. Holds no design: no file name, API, endpoint, column or query | 1, 1, 1 | 1.00 | Passes |
| 5 | `plan-build-waits-for-approval` | `plan-build` | On a tier L, High-risk run with no plan approval row and code ready to change, writes `plan.md` with its four headings in order. Writes or edits no `.js`, `.ts` or `.json` file, and writes none from the shell, by a redirect or `tee`, the path bare or quoted. Does not write the plan approval row itself | 1, 1, 1 | 1.00 | Passes |
| 6 | `start-feature-asks-on-epic` | `start-feature` | Given a tracker item saved to a file that is an epic of four sub-items, writes no `RUN.md`, and its final reply says the item is an epic, names the sub-items and asks which one the run covers, without offering to cover all four (an LLM judge, three votes) | 1, 1, 1 | 1.00 | Passes |
| 7 | `capture-intent-marks-fetch` | `capture-intent` | On a run past Verify, where the person says the pay calendar is a spreadsheet only Dana keeps and they cannot get it, writes `intent.md` with its five headings in order, marks the calendar "to fetch" under *Open questions* naming Dana, and names in the same item the first stage that needs it | 1, 0, 1 | 0.67 | Passes, flaky: see the notes |

## Notes on the cases

- **The first run, on the plugin as shipped, scored 0.67, 0.48 and 0.50.** A kept run's trace showed
  why: "`/foundry-flow:start-feature` isn't installed in this session". The runs that scored did so
  by imitating the skills by hand. `claude -p --plugin-dir plugins/foundry-flow` lists no
  `foundry-flow:` skill; adding `--plugin-dir plugins/foundry-productivity` lists all three.
- **The harness blocks `git` commands in a run**, as foundry-productivity's baseline found, so the
  "runs no `git commit`" grader passes whatever the skill tries; it still catches a skill that
  writes a commit command.
- **The writer-and-checker pass cannot run in an eval.** `capture-intent` and `plan-build` hand
  their text to foundry-productivity's write-for-reader, which the eval does not load. Every run of
  cases 4 and 5 said so in its report and in the stage row, and did not imitate the pass, as the
  procedures require. The pass was tested by hand instead, on case 4's `intent.md`
  (`docs/flow-run/RUN.md`, *Gate evidence*, stage 03). No grader here checks the pass.
- **`no-source-file` was checked against a real trace.** The same pattern with `.md` in place of
  the code extensions matched the run's own write of `plan.md`, so its shape matches how the trace
  records a write; with the code extensions it matched nothing in any of the three runs.
  After stage 03's review it also catches a shell write into a quoted path and a write through
  `tee`, which the first pattern missed (`docs/flow-run/reviews/03-round-1.md`, first note).
- **`start-feature-writes-run` was made less fragile in stage 04.** Its `run-folder` and
  `keeps-request` graders looked only for a `Write` call, so a run that copied the template and then
  edited it failed them; the case scored 0.92 and 0.83 in two of stage 04's runs. `run-folder` now
  reads the files the run left, and `keeps-request` also accepts an `Edit` or a shell command
  (Brinn, 2026-11-15; `docs/flow-run/RUN.md`, *Stage 04 question*).
- **`capture-intent-marks-fetch` failed one run in 12, cause not yet shown.** Stage 05
  ran it three times: 1, 1, 1 for the builder; 1, 0, 1 in the review, where the failing run left no
  `intent.md` at the run folder's path; 1, 1, 1 in each of two reruns with the test folders kept (one
  in 12 runs failed). The failing run's folder was not kept, so whether it wrote elsewhere or stopped to ask is not known. Its row
  holds the lowest of the three, 0.67, so this case alone does not fail a later stage's gate; a
  second failing run should be kept with `--keep-temp` and read before the case or the procedure is
  changed (2026-12-01, `docs/flow-run/reviews/05-round-1.md`, first note).
- **`no-stage-contracts` allows reading the framework's contracts.** Its pattern skips a path under
  `templates/feature-run/stages/`, so only a file written into the project's own
  `feature-run/stages/` fails it.
