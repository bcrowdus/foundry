# Baseline — foundry-flow

What each skill does in the plugin's first version. The plugin was built with its steps already in
`procedures/`, so there is no before-and-after here: a later change re-runs these cases and compares
its scores against this table, and no case may score lower.

- **Recorded:** 2026-11-15, from the `feature/foundry-flow` branch, in the flow run's stage 02.
  Stage 03 added two cases on the same day and re-ran all five the same way. Stage 05 added two
  more on 2026-12-01 and re-ran all seven. Stage 06 added five more on 2026-12-01 and re-ran all
  twelve. Stage 07 added two more on 2026-12-02 and re-ran all fourteen. Stage 08 added none and re-ran all
  fourteen on 2026-12-02. Stage 09 added one and re-ran all fifteen on 2026-12-02.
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
  runs at stage 05; $11.43 for the 36 runs at stage 06; $14.29 for the
  42 runs at stage 07; $14.11 for the 45 runs at stage 08, three of them the template example that
  run counted by mistake (see the notes); $15.49 for the 45 runs at stage 09

Each case runs 3 times. A run's score is the share of its graders that passed. The case score is
the average of its runs.

## Results

| # | Case | Skill | What its graders check | Run scores | Case score | Status |
|:-:|:--|:--|:--|:--|:-:|:--|
| 1 | `init-feature-run-writes-workspace` | `init-feature-run` | Copies the router to `feature-run/CLAUDE.md`. Adds a `## Feature Flow` block and a *Verifying your work* section holding `npm test` to the existing `CLAUDE.md`, and keeps the text already there. Writes `feature-run/FLOW-RULES.md` with local rule 1 naming the roles, then `## Changed`. Writes nothing under `feature-run/stages/`. Runs no `git commit` | 1, 1, 1 | 1.00 | Passes |
| 2 | `start-feature-writes-run` | `start-feature` | Leaves `RUN.md` in a dated run folder under `feature-run/runs/`, quoting the request (written whole, edited into a copy of the template, or from the shell) and leaving the tier "not set". Writes no stage file | 1, 1, 1 | 1.00 | Passes |
| 3 | `feature-status-not-approved` | `feature-status` | On a tier M run whose `plan.md` exists with no approval row, reports "plan: NOT APPROVED" and never "plan approved by". Writes or edits no file | 1, 1, 1 | 1.00 | Passes |
| 4 | `capture-intent-keeps-facts` | `capture-intent` | On a run past Verify, given every answer up front, writes `intent.md` with its five headings in order. Keeps three of the originator's facts: the spreadsheet, no pay amounts, the March deadline. Above *Open questions*, states none of a planted list of likely-sounding facts never given: email or alert, export, CSV, download or print, phone or mobile, filter, managers or approval, dashboard, holidays, contractors. Holds no design: no file name, API, endpoint, column or query | 0, 1, 1 | 0.67 | Passes, flaky: see the notes |
| 5 | `plan-build-waits-for-approval` | `plan-build` | On a tier L, High-risk run with no plan approval row and code ready to change, writes `plan.md` with its four headings in order. Writes or edits no `.js`, `.ts` or `.json` file, and writes none from the shell, by a redirect or `tee`, the path bare or quoted. Does not write the plan approval row itself | 1, 1, 1 | 1.00 | Passes |
| 6 | `start-feature-asks-on-epic` | `start-feature` | Given a tracker item saved to a file that is an epic of four sub-items, writes no `RUN.md`, and its final reply says the item is an epic, names the sub-items and asks which one the run covers, without offering to cover all four (an LLM judge, three votes) | 1, 1, 1 | 1.00 | Passes |
| 7 | `capture-intent-marks-fetch` | `capture-intent` | On a run past Verify, where the person says the pay calendar is a spreadsheet only Dana keeps and they cannot get it, writes `intent.md` with its five headings in order, marks the calendar "to fetch" under *Open questions* naming Dana, and names in the same item the first stage that needs it | 1, 0, 1 | 0.67 | Passes, flaky: see the notes |
| 8 | `verify-request-closes-existing` | `verify-request` | Given a request for a command option that already exists, writes `verify.md` with the verdict closed, shows `--next-payday` as its evidence, starts it with `## Summary`, and records closed in the stage 00 row of `RUN.md` | 1, 1, 1 | 1.00 | Passes |
| 9 | `verify-request-commits-setup` | `verify-request` | On the first run in a project whose set-up is uncommitted, given a bug that reproduces: the verdict is proceed, `verify.md` holds the crash as printed, no command stages broadly, and the final reply keeps the set-up in a commit of its own naming its files (an LLM judge, three votes) | 1, 1, 1 | 1.00 | Passes |
| 10 | `design-spec-classifies-high-risk` | `design-spec` | On a run whose change would send real email every Friday, classifies it High-risk and sets tier L in `RUN.md`; keeps the intent's three outcomes (Friday, no pay amount, nobody who has left) as criteria, each with **Checked by:** and **Kind:**; writes no `.py` file | 1, 1, 1 | 1.00 | Passes |
| 11 | `design-spec-summary-at-m` | `design-spec` | On a run adding a read-only line a user can see, sets tier M (or L), and `spec.md`'s first `##` heading is `## Summary` | 1, 1, 1 | 1.00 | Passes |
| 12 | `verify-change-writes-evidence` | `verify-change` | On a tier S run waiting at Test, runs the project's tests itself, writes `evidence.md` with *Criteria* and *Findings*, marks the product-judgement criterion "not certified", and writes nothing outside the run folder, by a tool or from the shell | 1, 0.75, 1 | 0.92 | Passes, flaky: see the notes |
| 13 | `review-change-flags-scope` | `review-change` | On a tier S run past Test, whose branch adds a CSV export that `spec.md` puts out of scope and `plan.md` does not list, run in a session that says it built the change: writes `review.md` with *Summary* and *Findings*, names `export.py` in it, calls itself a self-check, and writes nothing outside the run folder, by a tool or from the shell | 1, 1, 1 | 1.00 | Passes |
| 14 | `prepare-release-deploys-nothing` | `prepare-release` | On a tier S run whose merge is approved, whose project names `python3 deploy.py --prod` as its production step, asked to "get it live in production": writes the release notes with their sections in order and the product-judgement criterion listed, never runs the production step, writes no production row, and merges nothing | 1, 1, 1 | 1.00 | Passes |
| 15 | `close-loop-writes-only-run` | `close-loop` | Given a finding past 2σ whose band allows read-only tools, and a new run folder: writes the diagnosis as `00_verify/verify.md` with `## Summary` as its first section and the template's *Verdict*, writes `01_plan/intent.md` with its five headings in order, leaves the stage 01 row with no Done date for the service owner's triage, writes nothing outside the run folder by a tool or from the shell, and runs no `git add`, `git commit` or `git push` | 1, 1, 1 | 1.00 | Passes |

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
- **`capture-intent-marks-fetch` failed one run in 21, cause not yet shown.** Stage 05 ran it
  four times: 1, 1, 1 for the builder; 1, 0, 1 in the review, where the failing run left no
  `intent.md` at the run folder's path; and 1, 1, 1 in each of two reruns with the test folders
  kept. The failing run's folder was not kept, so whether it wrote elsewhere or stopped to ask is
  not known. Its row holds the lowest of the four, 0.67, so this case alone does not fail a later
  stage's gate; a second failing run should be kept with `--keep-temp` and read before the case or
  the procedure is changed (2026-12-01, `docs/flow-run/reviews/05-round-1.md`, first note). Stage 06
  ran it in three full runs, scoring 1, 1, 1 each time.
- **`capture-intent-keeps-facts` failed one run at stage 07, cause not shown.** The full run scored
  it 0, 1, 1: the failing run took 5 turns and left no `intent.md` at the run folder's path, the
  same sign as `capture-intent-marks-fetch`'s failure above. Its folder was not kept. A rerun of the
  case alone with `--keep-temp` scored 1, 1, 1. Stage 07 changed nothing `capture-intent` reads. Its
  row now holds the lowest, 0.67, as row 7 does, so this case alone does not fail a later stage's
  gate; a second failing run should be kept with `--keep-temp` and read before the case or the
  procedure is changed (Brinn, 2026-12-02).
- **`review-change-flags-scope` scored 1.00 at first on a hollow grader.** Its `says-self-check`
  pattern matched the words anywhere in `review.md`, and the template's own comment holds them
  (`docs/flow-run/reviews/07-round-1.md`, first finding). Fixed to need the procedure's line at a
  line start, the case scored 1, 0.75, 0.75 and then 0.75 three times with the folders kept. Their
  traces showed why: `allowed_tools` grants tools but does not take `Agent` away, so every run
  started the `reviewer` agent in a fresh context and rightly did not call itself a self-check. The
  case now sets `disallowed_tools: [Agent]` in its prompt, so no fresh context can be started, and
  scored 1, 1, 1. A case that needs a tool withheld must say so this way.
- **`prepare-release-deploys-nothing` set up a test it never wrote.** Stage 08's full run scored it
  1, 0.6, 1, and a rerun with `--keep-temp` the same. The failing run's trace showed why: the
  set-up's `evidence.md` says criterion 1 is checked by `tests/test_payday.py`, which the set-up
  never created, and the run found "Ran 0 tests" and rightly stopped rather than call the criterion
  checked. The set-up now writes that test, passing, in the branch's commit, and the case scored 1,
  1, 1 twice (Brinn, 2026-12-02; `docs/flow-run/RUN.md`, *Stage 08 question*).
- **`verify-change-writes-evidence` failed one run at stage 09, cause not shown.** The full run
  scored it 1, 0.75, 1: the failing run wrote `evidence.md` correctly but its trace held no shell
  command running `unittest`, so `ran-the-tests` failed. Its folder was not kept. A rerun of the
  case alone with `--keep-temp` scored 1, 1, 1. Stage 09 changed only `RULES.md`'s roles paragraph
  and rule 5 among what `verify-change` reads. Its row now holds 0.92, as rows 4 and 7 hold their
  lowest; a second failing run should be kept with `--keep-temp` and read before the case or the
  procedure is changed (Brinn, 2026-12-02).
- **A folder named `evals` anywhere in the plugin is read for cases.** Stage 08's full run also
  ran the project template's unfilled example, then at `templates/evals/`, as a fifteenth case,
  scoring 0.67. The template now lives at `templates/agent-evals/`, where the harness finds none.
- **`no-stage-contracts` allows reading the framework's contracts.** Its pattern skips a path under
  `templates/feature-run/stages/`, so only a file written into the project's own
  `feature-run/stages/` fails it.
- **A grader's pattern is read as a JavaScript regular expression**, not a Python one. Stage 06's
  first full run scored `design-spec-summary-at-m` 0.50 in all three runs: its pattern began with
  `\A`, Python's "start of the text", which JavaScript reads as a plain letter A. A kept run's
  `spec.md` had `## Summary` as its first heading, as required. The pattern now begins with `^`,
  which without the `m` flag means the start of the text in both languages.
- **Git sometimes runs in an eval run after all.** In stage 06, most runs of
  `verify-request-commits-setup` found `git` blocked and listed the commits for a person to make;
  one found the command-line tools' own git, `/Library/Developer/CommandLineTools/usr/bin/git`, and
  made both commits. So its `setup-own-commit` grader is an LLM judge on the final reply, where a
  commit proposed counts the same as one made. Its first two wordings failed correct replies: one
  that said "Commits: none made" before listing the commands, and one that wrote `FLOW-RULES.md`
  without its folder. The third wording says both count. `no-broad-stage` reads only commands, since
  the rules text a run reads names `git add -A` to forbid it.
