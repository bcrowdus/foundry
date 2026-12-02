# Evals for this project's agent set-up

The project's `CLAUDE.md`, its `.claude/` folder (skills, hooks, settings) and the plugins it
enables steer what an agent does here. A change to any of them can make the agent worse at work it
did well last week, and nothing else in CI notices. An eval is a real task from this project's own
work, with the checks that say whether the agent did it acceptably. The suite re-runs every task
whenever the set-up changes, and CI fails the change when too few tasks pass (the playbook,
p.34–35).

## What is here

- `runs-the-tests/` — one example case. Copy this `README.md` and the example's folder into an
  `evals/` folder at the project's root, rename the folder after the task, and fill in each `[...]`.
  The framework keeps them under `agent-evals/`, not `evals/`, because `claude plugin eval` runs
  every case under any folder named `evals` in a plugin, and would run this unfilled example as
  one of the framework's own.
- `run_evals.py`, which runs the cases, is not here: `init-feature-run` copies it into
  `feature-run/tools/`, with the guardrails.

## Write twenty to fifty cases from real tasks

1. **Collect the tasks.** Take twenty to fifty requests from the project's recent work whose
   accepted result you know: a merged change, a fixed bug, a question answered well. A task the
   agent once got wrong, and a production incident, are worth the most: each stays in the suite so
   the same mistake shows up again in CI and not in production.
2. **One folder per task**, named for what it checks, such as `keeps-the-api-stable`. It holds:
   - `prompt.md`: the request, in the words the person used, after a front matter block giving
     `max_turns`, `timeout_seconds` and `allowed_tools`. `allowed_tools` is the run's whole set of
     tools: one not listed is not there. List `Skill` if the task uses the project's skills, and
     `Agent` if it starts a subagent.
   - `graders/`: one file per check. Write a check for each thing that made the result acceptable:
     the outcome (the file holds the change), the behaviour kept (a test that passed is still
     there), the policy followed (the tests were run). Each check is a separate file, so a failure
     names what failed.
   - `scaffold.py`, if the task needs a starting state the project no longer holds, such as a bug
     that has since been fixed. It runs before the agent, in the run's copy of the project.
3. **Run each new case by hand three times** before it goes into CI. A case that passes only
   sometimes is either testing something the agent cannot do yet, or worded so that two right
   answers look different. Fix the wording before trusting the score.

The three checks the example uses:

| Type | Passes when |
|:--|:--|
| `regex` | `pattern` is found in its `target`: `trace` (everything the run did, the default), `files` (the paths the run created or changed, one per line, less any the project's `.gitignore` ignores, such as a test run's cache files), or `{source: file, path: <path>}` (one file the run left). `match: not_contains` passes when it is not found. `flags` holds any of `i` (ignore case), `s` (`.` matches a line break), `m` (`^` and `$` match at each line) |
| `file_exists` | the run left the file at `path` |
| `tool_used` | the run called `tool` between `min` (default 1) and `max` times, counting only calls whose input matches `input_match` when it is given |

A pattern is a Python regular expression. Write it in single quotes and double any single quote
inside it.

## Run them

From the project's root, with Claude Code installed and signed in:

```bash
python3 feature-run/tools/run_evals.py . --pass-rate 0.9
```

Each run copies the project into a scratch folder, without `.git` and without `evals/`, so the agent
never reads its own checks. It starts Claude Code there with the project's own settings and none of
yours, so the agent is set up the way the project is and not the way your machine is. Each case
runs three times. A case passes when every check passed in every run, and the pass rate is the
share of cases that pass. The script exits 1 when the pass rate is below `--pass-rate`.

Each run is a full agent session and costs what one costs; twenty cases at three runs each is sixty
sessions. `--case <folder name>` runs one case, `--runs 1` runs it once, and `--jobs 3` runs three
at a time. The traces and a `summary.json` go to `evals/results/`: add `evals/results/` to the
project's `.gitignore`.

A plugin the project enables in `.claude/settings.json` is loaded only where it is installed, so
CI installs it first (see the workflow).

## In CI

`templates/ci/evals.yml` in the framework is a GitHub Actions workflow that runs the suite when
`CLAUDE.md`, `.claude/`, `evals/`, or the flow's router, rules or copied tools in `feature-run/`
changes (not a run's own files, which change with every feature), and fails below the pass rate
set on its `EVAL_PASS_RATE` line. It needs one secret, `ANTHROPIC_API_KEY`, which the project adds
in its repository's settings; the file itself holds no secret. The team that owns the set-up
reviews any change that lowers the pass rate before it merges.

Keep the suite alive: as models improve, a case that every set-up passes stops telling you
anything. Replace it with a newer task that does.
