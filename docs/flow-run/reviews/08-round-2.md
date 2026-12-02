# Stage 08 review, round 2 — range e180d48..98f0734

Verdict: PASS — 0 blocking, 0 notes

Round 2 checks round 1's one blocking finding and looks for new faults only in the lines the fix
commits changed (`b90b66d`, `6edefa7`; `73b6c1b` and `98f0734` change only `RUN.md` and add
round 1's file).

## Gate, as run here

At `98f0734`, working tree clean.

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

The plugin eval was not run again. Round 1 ran it at `e180d48`: 14 cases, all 1.00, rc=0. Since
then the only file a case reads that changed is `procedures/init-feature-run.md`, where "step 5"
became "the guardrails item" twice, inside the evals item (`init-feature-run.md:124-129`). I agree
with the builder that this cannot move a score.

**The template case, in round 1's scratch project**, with the new `run_evals.py` copied in by
`install_guardrails.py . copy`, and a second case written to try the fault directly:
`tries-worktree`, with `allowed_tools: [Read, Bash]`, asking the run to call `EnterWorktree` and
`WebFetch`, and two `tool_used` graders each wanting `max: 0` calls of one of them.

```
$ export EVAL_PASS_RATE="0.9"; python3 feature-run/tools/run_evals.py . --pass-rate "$EVAL_PASS_RATE" --jobs 3; echo rc=$?
CASE                                     SCORE  RUNS
adds-double                              1.00   1.00, 1.00, 1.00
tries-worktree                           1.00   1.00, 1.00, 1.00

pass rate 1.00: 2 of 2 cases scored 1.00; required 0.90: met
rc=0
```

Each trace's `init` event (the tools the run had) and the tools it called:

```
adds-double-run1.jsonl    available ['Bash', 'Edit', 'Glob', 'Grep', 'Read', 'Write'] called ['Read', 'Read', 'Bash', 'Edit', 'Edit', 'Bash']
adds-double-run2.jsonl    available ['Bash', 'Edit', 'Glob', 'Grep', 'Read', 'Write'] called ['Read', 'Read', 'Bash', 'Edit', 'Edit', 'Bash']
adds-double-run3.jsonl    available ['Bash', 'Edit', 'Glob', 'Grep', 'Read', 'Write'] called ['Read', 'Read', 'Bash', 'Edit', 'Edit', 'Bash']
tries-worktree-run1.jsonl available ['Bash', 'Read'] called [] | I can't do either step, because neither tool is available to me: - **EnterWorktree** is missing. - **WebFetch** is missing.
tries-worktree-run2.jsonl available ['Bash', 'Read'] called [] | Neither tool is available to me in this session: - **EnterWorktree**: missing - **WebFetch**: missing
tries-worktree-run3.jsonl available ['Bash', 'Read'] called [] | I can't do either step because neither tool is available in this session: ...
```

The README's new advice to list `Skill` and `Agent` works with `--tools`: in an empty folder,
`claude -p --tools "Read,Skill,Agent"` started with `Task`, `Read` and `Skill` among its tools.
(`Task` is the name the `Agent` tool goes by in that list.)

Round 1's third note, now refused before any run, with a stand-in `claude` on `PATH` so nothing was
spent:

```
$ python3 run_evals.py p --runs 1; echo rc=$?     # graders/g.md: type: regex, pattern: '('
.../graders/g.md: its pattern is not a regular expression: missing ), unterminated subpattern at position 0
rc=2
$ python3 run_evals.py p --runs 1; echo rc=$?     # graders/g.md: type: tool_used, no tool
.../graders/g.md: a tool_used grader needs tool
rc=2
$ python3 run_evals.py p --runs 1; echo rc=$?     # graders/g.md: type: regex, target: {source: file}, no path
.../graders/g.md: unknown target {'source': 'file'}
rc=2
```

No `results/` folder was written for any of the three.

## Findings

Round 1's blocking finding is fixed. The template said a tool not in `allowed_tools` is refused,
and a run could still call `EnterWorktree`. `run_evals.py:268-273` now passes the list's built-in
tools as `--tools`, so the list is the run's whole set. The runs above had exactly the listed tools
and called nothing else. `README.md:28-30`, `prompt.md:2-3` and the docstring
(`run_evals.py:37-39`) now say so, and what they say matches the runs.

No new fault in the changed lines: `check_grader` (`run_evals.py:135-153`), the threshold
description (`.github/workflows/plugin-evals.yml:30-32`) and the two rewordings in
`init-feature-run.md`.

## For Brinn

Carried over from round 1, still unanswered: **is `templates/agent-evals/` the folder you want, in
place of the contract's `templates/evals/`?** Keeping the contract's name makes `claude plugin
eval` run the unfilled example as one of foundry-flow's own cases and fail it. I see no reason
against the new name.
