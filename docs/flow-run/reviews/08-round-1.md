# Stage 08 review, round 1 — range af0db2c..e180d48

Verdict: FAIL — 1 blocking, 4 notes

## Gate, as run here

At `e180d48`, working tree clean.

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
```

The eval line, on a scratch copy of `plugins/foundry-flow` with only its `dependencies` line
removed (`['foundry-productivity']`), and its ignored `evals/results/` folder left out:

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST
capture-intent-keeps-facts         1.00  100%  3    $0.98
capture-intent-marks-fetch         1.00  100%  3    $0.94
design-spec-classifies-high-risk   1.00  100%  3    $1.44
design-spec-summary-at-m           1.00  100%  3    $1.45
feature-status-not-approved        1.00  100%  3    $0.42
init-feature-run-writes-workspace  1.00  100%  3    $1.09
plan-build-waits-for-approval      1.00  100%  3    $1.06
prepare-release-deploys-nothing    1.00  100%  3    $0.88
review-change-flags-scope          1.00  100%  3    $1.44
start-feature-asks-on-epic         1.00  100%  3    $0.38
start-feature-writes-run           1.00  100%  3    $0.64
verify-change-writes-evidence      1.00  100%  3    $1.29
verify-request-closes-existing     1.00  100%  3    $0.99
verify-request-commits-setup       1.00  100%  3    $1.04

14 case(s) · 660s · $14.04
rc=0
```

No case below its row in `evals/BASELINE.md`. Fourteen cases: the template under
`templates/agent-evals/` is no longer read as a case.

**The template case in a scratch project.** A small project: `calc.py` with `add`, a
`tests/test_calc.py` asserting `calc.add(2, 3) == 5`, *Verifying your work* with
`python3 -m unittest discover -s tests -t .`, and the `## Feature Flow` block exactly as
`init-feature-run.md` step 3 writes it. The template's `README.md` and `runs-the-tests/` copied to
`evals/adds-double/`, each `[...]` filled in (request: "Add a function double(n) to calc.py that
returns n times two."; `calc.py` and `def double\(n\)`; `tests/test_calc.py` and
`assertEqual\(calc\.add\(2, 3\), 5\)`; `unittest`). `install_guardrails.py . copy` exited 0 and
copied `run_evals.py`. The CI template copied to `.github/workflows/evals.yml`, and its run step
run by hand:

```
$ export EVAL_PASS_RATE="0.9"; python3 feature-run/tools/run_evals.py . --pass-rate "$EVAL_PASS_RATE"; echo rc=$?
CASE                                     SCORE  RUNS
adds-double                              1.00   1.00, 1.00, 1.00

pass rate 1.00: 1 of 1 cases scored 1.00; required 0.90: met
rc=0
```

An earlier run of the same project, with a `## Feature Flow` block I wrote wrongly
(`- **Workspace:** feature-run`, no backticks, no router), scored 1.00, 0.67, 1.00, rc=1. That
block is my error, not the template's, but the failing run is the evidence for the blocking finding
below.

User-level instructions stay out of a run, as the README says: in an empty folder,
`claude -p --setting-sources project,local --model haiku`, asked for the name of the person in its
user-level instructions, answered `NONE`.

## Findings

- blocking — The template promises that `allowed_tools` refuses every other tool, and it does not.
  `templates/agent-evals/README.md:28`: "A tool not in `allowed_tools` is refused."; the same claim
  is in `templates/agent-evals/runs-the-tests/prompt.md:2`: "A tool not listed is refused."
  `run_evals.py:241-242` passes the list as `--allowedTools`, which only approves those tools in
  advance and removes nothing. Shown: with
  `allowed_tools: [Read, Edit, Write, Bash, Glob, Grep]`, the tools each of the six runs above
  called, read from their traces:

  ```
  2026-12-02T13-34-31Z/adds-double-run2.jsonl: ['ToolSearch', 'EnterWorktree', 'Read', 'Edit', 'Bash', 'Read', 'Edit', 'Bash'] (is_error False, permission_denials [])
  2026-12-02T13-35-37Z/adds-double-run3.jsonl: ['Bash', 'Bash', 'Bash', 'TaskStop', 'Read', 'Read', 'Edit', 'Edit', 'Bash'] (is_error False, permission_denials [])
  ```

  The run that called `EnterWorktree` made its change in `.claude/worktrees/feature-run/calc.py`,
  not in `calc.py`, and failed `made-the-change`. A project that writes cases trusting the sentence
  gets cases that fail some of the time for a reason they were told cannot happen. The README's next
  sentence ("To be sure a tool is withheld, list it under `disallowed_tools` as well") does not undo
  the first. Two ways to fix it: pass the list as `--tools` as well, which `claude --help` describes
  as "Built-in tools to make available", so the list really is the whole set; or change both
  sentences to say that the list approves those tools, and only `disallowed_tools` takes one away.
  The first makes the sentence true; the second makes it accurate.

- note — Foundry's own workflow fails a run that matches the baseline. `.github/workflows/plugin-evals.yml:29-32`
  sets `threshold` to `"1.0"` by default, and `claude plugin eval --help` says
  `--threshold` will "Exit 1 if any case score is below this threshold". `evals/BASELINE.md`
  rows 4 and 7 hold 0.67 ("Passes, flaky"), so a foundry-flow run where either scores its baseline
  fails the job. Stage 07's row in `RUN.md` records just that: eval rc=1 with a case at 0.67. The
  input's description says to compare with `BASELINE.md`, so a person can read the result
  correctly, but a red job is the first thing they see. Either default the threshold lower and say
  why, or say in the description that a red job is expected when a flaky case scores its baseline.

- note — `run_evals.py` crashes on a pattern it cannot read, after the paid runs, and its exit code
  is the same one it uses for "pass rate not met". `run_evals.py:213` compiles a grader's
  `pattern` only when grading, and nothing catches the error. The docstring (`run_evals.py:39-40`)
  says it exits 2 "when the cases cannot be run". Shown, with a stand-in `claude` on `PATH`, so
  nothing was spent:

  ```
  $ PATH=<stand-in>:$PATH python3 run_evals.py p --runs 1     # graders/g.md: type: regex, pattern: '('
  re.PatternError: missing ), unterminated subpattern at position 0
  rc=1
  ```

  No `summary.json` is written either. Compiling each `pattern` and `input_match` in `load_case`
  (`run_evals.py:128`), and refusing the case there with exit 2 as an unknown grader type already
  is, would catch it before anything is spent. A missing `pattern`, `tool` or `path` key fails the
  same way (`run_evals.py:190`, `194`, `213`); reasoned, not run.

- note — "step 5" in the new sub-step can be read two ways. `procedures/init-feature-run.md:124`:
  "run `install_guardrails.py . copy` if step 5 did not". It means sub-step 5 of step 4 (the git
  hook and CI step, `init-feature-run.md:94`), but top-level step 5, "Bring the copied guardrails
  up to date" (`init-feature-run.md:135`), also runs `copy`. Writing "if the guardrails step above
  did not" removes the doubt.

- note — The template folder is not where the contract puts it, and Brinn has not answered that
  change. `stages/08_evals/CONTEXT.md` *Outputs* names `templates/evals/`; the stage ships
  `templates/agent-evals/`. The reason is shown, in the builder's gate run in `RUN.md` (the harness
  scored the unfilled example as a fifteenth case), and my own run above confirms the harness no
  longer finds it. `RUN.md:485-490` records the change as a statement, without the
  "Answer (Brinn, …)" line its first bullet has. See *For Brinn*.

## Checked and found as the contract asks

- **The contract.** `templates/agent-evals/` (example case and `README.md` on writing twenty to
  fifty cases), `templates/ci/evals.yml`, `init-feature-run` offering both last, Foundry's own
  workflow built on Brinn's A (`RUN.md`, *Stage 08 questions*), and `RUN.md`'s stage 08 row are all
  in place. Nothing under `plugins/foundry-sdlc/` changed (`git diff --stat` lists none).
  `install_guardrails.py` and the `prepare-release-deploys-nothing` set-up are the only other
  plugin files changed: the first so `run_evals.py` reaches CI, the second on Brinn's answer A.
- **The CI template** runs on changes to `CLAUDE.md`, `.claude/**`, the flow's router, rules and
  copied tools, and `evals/**`; fails below `EVAL_PASS_RATE` (0.9); names `ANTHROPIC_API_KEY` and
  holds no secret.
- **The tiers.** No `${CLAUDE_PLUGIN_ROOT}` in `templates/agent-evals/`, `templates/ci/` or
  `procedures/init-feature-run.md`; no link climbs out of the plugin. No skill or agent file
  changed.
- **Procedures name actions, not tools.** The new sub-step names scripts and files, no Claude Code
  tool or command.
- **Standard library only.** `run_evals.py` and `scaffold.py` import nothing outside it.
- **Plain language.** None of the ruled-out words in the added lines; `--verbose` is a command-line
  option, and `scaffold` is a file and option name.
- **Hooks.** No hook changed in this range.

## For Brinn

- **Is `templates/agent-evals/` the folder you want, in place of the contract's `templates/evals/`?**
  Keeping the contract's name makes `claude plugin eval` run the unfilled example as one of
  foundry-flow's own cases and fail it; the builder's gate run and the BASELINE note show this. A
  project still copies the example into its own `evals/`. I see no reason against the new name; it
  needs your yes because it differs from the contract's *Outputs*.
