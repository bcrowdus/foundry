# 09_maintain — closing the loop from production back to a new intent

One job: phase 5 of the build order — `close-loop` with `monitor`, the bands file, and the
scheduled check that starts the monitor.

## Inputs

- `RUN.md` *Decisions*
- `docs/ai-native-sdlc.md`: the stage table's row for 06 Maintain; the playbook, p.47–52
- `plugins/foundry-flow/`: `RULES.md`, `docs/stages/06-maintain.md`, `tools/`, the `intent.md`
  template

## Process

1. **The bands file.** The plan names `bands.yaml`, but a standard-library script cannot read YAML.
   Write the choice in `RUN.md` *Decisions* as a question with a recommendation (a JSON file, or a
   small fixed subset of YAML the script parses itself) and wait for Brinn's answer.
2. **`tools/check_bands.py`**, standard library only: reads a metric and its bands and says which
   band it is in — inside 1σ, past 1σ (log), past 2σ (diagnose), past 3σ (propose a fix). It is the
   deterministic check; it never starts an agent itself.
3. **`close-loop` and `monitor`.** Started by the check, never by a person (p.47). Past 1σ it logs.
   Past 2σ it writes a diagnosis with read-only tools. Past 3σ it proposes a fix through the normal
   review gate, or runs a runbook the project has pre-approved. Every finding writes an `intent.md`
   for a new run, so it re-enters the flow at 01 Plan (p.50).
4. **The scheduled check.** A CI schedule template and a cron line, both calling the script. A
   project chooses one.
5. **`init-feature-run`** offers Maintain last, and only to a project that has deployed.
6. **Evals**: `monitor` past 2σ edits no file outside the run folder and writes a diagnosis and an
   `intent.md`. Update `evals/BASELINE.md`.

## Outputs

- `plugins/foundry-flow/`: `templates/` bands file, `tools/check_bands.py`, the schedule templates,
  one skill, one agent, their procedure, the changed `init-feature-run`, `PROCEDURES.md`, `evals/`
- `RUN.md`, stage 09's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0; no eval case scores lower than in `evals/BASELINE.md`. Run
`tools/check_bands.py` on four planted metric values, one in each band, and paste each result and
exit code.

## Human check

Brinn decides the bands file's format (step 1).

## On stop

`monitor` past 2σ changes a file in an eval run. Its tools are wrong; fix the agent's settings.
