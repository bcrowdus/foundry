# 04_guardrails — the first four hooks

One job: the guardrails phase 1 needs, as hooks that block or allow in code: `protect-paths`,
`lint-after-edit`, `no-secrets`, and `stage-gate`, which refuses to start a stage whose previous
stage has no approval line.

## Inputs

- `RUN.md` *Decisions*
- `docs/ai-native-sdlc.md`: *Mac and Windows*, and the hooks row of *What ships in the plugin*; the
  playbook, p.26–27 and p.40–41
- `plugins/foundry-productivity/hooks/` and `tools/session_handoff.py` — the model of a hook with a
  thin entry point and the work in a standard-library script
- `plugins/foundry-flow/RULES.md`, `tools/run_status.py`, and the `RUN.md` template's approval line
- `../dts7x-tooling/scripts/issue_test_guard_hook.py` — read for how a working hook asks rather
  than blocks; nothing specific to that project comes over

## Process

1. **One script per guardrail** in `tools/`, standard library only, paths built with `pathlib`:
   - `protect-paths`: refuses an edit to a path the project lists as protected in `FLOW-RULES.md`.
   - `lint-after-edit`: runs the project's declared formatter and linter after an edit, and reports
     what they print. It never installs one.
   - `no-secrets`: refuses a change that adds a credential pattern to the diff.
   - `stage-gate`: refuses a write into a run's stage folder when the previous stage's approval line
     is missing, by the tier rules. It reads approvals the way `run_status.py` does, from one shared
     function, so the two cannot disagree.
2. **Entry points.** For each script, a thin entry point for each place it runs: a Claude Code hook
   (`hooks/hooks.json`), a git `pre-commit` hook, and a CI step. A hook prints nothing and exits 0
   when it has nothing to do or cannot read its input; it never blocks a session on bad input.
3. **`init-feature-run`** gains the step that offers the hooks, in the adoption order, and writes
   the protected-paths list into the project's `FLOW-RULES.md` only with the person's answer.
4. **The procedures that write code** (`plan-build`) say what each hook does when it refuses, so an
   agent in another runtime, with no hooks, checks the same things by hand.

## Outputs

- `plugins/foundry-flow/`: four scripts in `tools/`, `hooks/hooks.json`, the git-hook and CI entry
  points, the changed `init-feature-run` and `plan-build` procedures
- `RUN.md`, stage 04's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0; no eval case scores lower than in `evals/BASELINE.md`. Then, for each hook,
pipe hook input into it and paste each run: a case it must block, a case it must allow, input that
is not JSON. Run the git `pre-commit` entry point in a scratch repository with one staged file that
holds a planted credential.

## Human check

Brinn decides whether to test on a Windows machine. If not, `RUN.md` records that the hooks were
not run on Windows.

## On stop

A hook blocks something it should allow in the pipe tests. Fix the script, never the test, and
re-run every case for that hook.
