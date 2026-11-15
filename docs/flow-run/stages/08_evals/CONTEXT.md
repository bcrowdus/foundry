# 08_evals — evals for the project's own agent setup

One job: phase 4 of the build order. Give a project the playbook's practice of evaluating its own
agent setup — real tasks, re-run whenever `CLAUDE.md`, a skill or a hook changes, with a pass rate
as a merge check (p.34–35) — and decide whether Foundry runs the same check on itself.

## Inputs

- `RUN.md` *Decisions*
- `docs/ai-native-sdlc.md`, *Build order*, phase 4; the playbook, p.34–35
- `plugins/foundry-flow/evals/` and each other plugin's `evals/` — working cases in this
  repository's own format
- `.github/` — the repository's existing CI

## Process

1. **`templates/evals/`**: one example case in the format `claude plugin eval` reads, and a
   `README.md` saying how a project writes twenty to fifty of its own from real tasks.
2. **`templates/ci/evals.yml`**: a CI workflow a project copies, which runs the project's evals
   when `CLAUDE.md`, `.claude/` or a skill changes, and fails below the pass rate the project sets.
   It names the secret it needs and never holds one.
3. **`init-feature-run`** offers both, last in the adoption order, because they need the other
   plays first (p.9).
4. **Foundry's own CI.** Whether `.github/workflows/` here runs `claude plugin eval` on a changed
   plugin costs money on every pull request and needs a secret in the repository. Write it as a
   question with a recommendation in `RUN.md` *Decisions*, and build it only on Brinn's yes.

## Outputs

- `plugins/foundry-flow/`: `templates/evals/`, `templates/ci/evals.yml`, the changed
  `init-feature-run`
- `.github/workflows/` change, only on Brinn's yes
- `RUN.md`, stage 08's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0; no eval case scores lower than in `evals/BASELINE.md`. Copy the template case
into a scratch project and run it with the same eval line; paste the result. Run the workflow
template's commands by hand in that scratch project, since a CI file cannot be run here.

## Human check

Brinn decides step 4.

## On stop

The template case cannot run outside this repository. The template is wrong; fix it until the
scratch run passes.
