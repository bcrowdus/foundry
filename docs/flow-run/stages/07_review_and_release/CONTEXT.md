# 07_review_and_release — the pull-request review, the release, and the production gate

One job: phase 3 of the build order — `REVIEW.md`, `review-change` with `reviewer`,
`prepare-release` with `releaser`, and the `production-gate` hook. `create-agent` is not copied
(`RUN.md` *Decisions*, agents are ready-made only).

## Inputs

- `RUN.md`: *Decisions*
- `docs/ai-native-sdlc.md`: the stage table's row for 05 Deploy, *Composition with the other
  plugins*; the playbook, p.36–45
- `plugins/foundry-flow/`: `RULES.md`, `docs/stages/05-deploy.md`, `tools/`, the agents built so far
- `plugins/foundry-sdlc/procedures/code-reviewer.md` — a source to copy from, never to edit

## Process

1. **`templates/REVIEW.md`**: the passes the pull-request reviewer runs (bugs, security, conformance
   to `spec.md` and `plan.md`), what "Important" means, how many minor findings to report, and a
   "do not report" list for what CI already enforces (p.38–39). `init-feature-run` offers it.
2. **`review-change` and `reviewer`.** A fresh context; runs `REVIEW.md`'s passes and writes
   `review.md` and the pull-request findings. A review run inside the building session says it is a
   self-check. Where `## Python Standards` is declared, its compliance pass is foundry-python's
   `rubric-audit` and `review-python`.
3. **`prepare-release` and `releaser`.** Writes the release notes, and lists any product-judgement
   criteria from `evidence.md` for Vicki's production stop. It deploys nothing itself.
4. **`production-gate`.** Refuses a step the project names as reaching production unless the run's
   `RUN.md` holds the release manager's authorization line. What counts as production is the
   project's, written in `FLOW-RULES.md`; the hook ships with no default target. Stage 04's
   pattern: a script, three entry points, never block on bad input.
5. **Optional, Brinn's call:** the `simplifier` and `researcher` helper agents the playbook names
   (p.29).
6. **Evals**: `reviewer` reports a planted change outside `spec.md`'s scope and calls an in-session
   run a self-check; `releaser` runs no deploy command. Update `evals/BASELINE.md`.

## Outputs

- `plugins/foundry-flow/`: `templates/REVIEW.md`, two skills, two agents, their procedures, the
  `production-gate` script and entry points, the changed `init-feature-run`, `PROCEDURES.md`,
  `evals/`

  (Corrected 2026-12-02, after round 1's review: this said "three skills"; the plan's phase 3 and
  the contract's own process name two, `review-change` and `prepare-release`.)
- `RUN.md`, stage 07's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0; no eval case scores lower than in `evals/BASELINE.md`; the `production-gate`
pipe tests are pasted, including a step with no authorization line, which it must refuse.

## Human check

Brinn approves the `REVIEW.md` template's passes and limits, and decides step 5.

## On stop

`production-gate` cannot tell a production step from a development one without a project setting.
That is expected: it refuses nothing until the project names its production target, and
`init-feature-run` must ask for it.
