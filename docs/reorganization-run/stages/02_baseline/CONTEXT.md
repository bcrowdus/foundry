# 02_baseline — record what each skill does before anything moves

One job: write a small eval suite for each existing plugin and record its results, so stages 04 to
06 can show they kept each skill's behaviour.

## Inputs

- `claude plugin eval --help`: how a suite is laid out (`evals/` in each plugin, `case.yaml` or
  `prompt.md` with `graders/*.md`) and run
- Each plugin's `skills/*/SKILL.md` and `agents/*.md`, read for what each one must do, not changed
- `docs/smoke-test-results.md`: what was already tried by hand

**Do not change** any skill, agent, rule or template. This stage only adds `evals/`.

## Process

1. Run `claude plugin eval --help` and read it before writing a case. Do not guess the format.
2. For each of foundry-brain, foundry-python and foundry-sdlc, write **two to four cases per plugin**
   that cover its most-used skills: what a correct run produces, graded on things a grader can
   check (a file written, a section present, a rule cited), not on wording.
3. Run each suite. Record the score per case in `evals/BASELINE.md` inside the plugin, with the date
   and the command.
4. A case that fails on today's code is kept and marked *fails today*. It shows a defect that was
   there before the move, not one the move caused. Add it to `RUN.md` *Found along the way*.

## Outputs

- `plugins/<plugin>/evals/` for the three plugins, each with `BASELINE.md`
- `RUN.md`, stage 02's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
for p in foundry-brain foundry-python foundry-sdlc; do claude plugin eval plugins/$p --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish; echo "$p rc=$?"; done
```

*Changed 2026-11-15, by Brinn's decision recorded in `RUN.md`.* The eval line read
`claude plugin eval plugins/$p` with no flags. That form cannot run these cases: starting files need
`--scaffold`, a skill that writes needs `--allow-tools`, and a non-interactive run needs
`--trust-plugin`. `--ablation none` drops the comparison run without the plugin, and `--no-publish`
keeps the report on this machine.

The validation exit codes are 0. Every case ran, and each `BASELINE.md` records every result.
Passing is not required here; recording is.

## Human check

Brinn reads the case list: does it cover what each plugin is for?

## On stop

`claude plugin eval` cannot run a case without something this machine lacks, such as a network
service or a model setting. Write what it asked for in `RUN.md` *Decisions* and ask.
