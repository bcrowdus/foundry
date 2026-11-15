# 02_workspace — the feature-run workspace and the three skills that manage it

One job: ship the `feature-run/` workspace as templates, and the skills that install it, start a
run in it, and report where each run stands.

## Inputs

- `RUN.md` *Decisions*
- `docs/ai-native-sdlc.md`: *From reo's ICM workspaces* (the workspace drawing) and *From
  dts7x-tooling*
- `plugins/foundry-flow/`: `RULES.md`, `docs/stages/`, `docs/triage-rubric.md`, as stage 01 left them
- `docs/flow-run/` itself — this run is the model of a staged run, but the templates must say
  nothing about Foundry
- `plugins/foundry-productivity/` `procedures/`, `skills/` and `evals/` — the model of a pointer
  skill, its procedure, and an eval case

## Process

1. **`templates/feature-run/`.** The router (`CLAUDE.md`: run order, the rules every stage obeys,
   how to resume), one `stages/NN_<name>/CONTEXT.md` per stage with *Inputs*, *Process*,
   *Outputs*, *Gate*, *Human check* and *On stop*, and a run's `RUN.md` template. The `RUN.md`
   template fixes the shape of an approval line, which a script reads: who approved, which stage,
   the date, and how it is recorded (a merge, or a review closed). **The stage contracts are read
   from the plugin, never copied** (Brinn, 2026-11-15, `RUN.md` *Stage 02 decisions*): a project
   gets the router, `FLOW-RULES.md` and `runs/`, and a project's own copy of a contract, at
   `feature-run/stages/NN_<name>/CONTEXT.md`, replaces the plugin's. Stage 00 Verify has a contract
   too, so there are seven.
2. **The stage-file templates**: `verify.md`, `intent.md` (Problem, Proposed outcome, Affected users and
   systems, Constraints, Open questions; p.13), `spec.md`, `plan.md` (Files that change, Order of
   work, Risks, Proof; p.20), `evidence.md`. And `templates/verifying-your-work.md`, the section
   `init-feature-run` adds to a project's `CLAUDE.md` (p.33).
3. **`tools/run_status.py`**, standard library only. It lists each run, each stage's file, and
   whether its approval line is recorded. **A file that exists is never reported as approved**
   (the bpo-run lesson). It exits 0 when it can read the runs, and 1 on a malformed approval line.
4. **Three skills, each a pointer to its procedure:**
   - `init-feature-run`: copies the router, `FLOW-RULES.md` and an empty `runs/` into a project
     (corrected 2026-11-15: this said "copies the workspace"; the stage contracts stay in the
     plugin), adds the *Verifying your work*
     section, and offers the plays in the playbook's adoption order (p.9), each one asked, not
     installed by default. It offers only what exists so far; later stages add their steps.
   - `start-feature`: makes `feature-run/runs/<date>-<name>/` from a one-line request or a tracker
     link, and writes its `RUN.md` with the tier left for stage 02 of the run to set.
   - `feature-status`: runs `tools/run_status.py`, or, where Python cannot run, reads the same
     files by hand by the same rules.
5. **`PROCEDURES.md`** lists the three. Each procedure reads `RULES.md`, then the project's
   `FLOW-RULES.md`.
6. **Evals** in `evals/`: `init-feature-run` writes the workspace and the `CLAUDE.md` section and
   keeps the text already there; `start-feature` writes a run folder and its `RUN.md`;
   `feature-status` reports a stage whose file exists without an approval line as not approved.
   Write `evals/BASELINE.md` from the first run.

## Outputs

- `plugins/foundry-flow/`: `templates/feature-run/`, the stage-file templates,
  `templates/verifying-your-work.md`, `tools/run_status.py`, three skills and their procedures,
  `PROCEDURES.md`, `evals/`
- `RUN.md`, stage 02's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0 and every eval case runs. Then run `tools/run_status.py` on a scratch run folder
with three stages: one approved, one with a file and no approval line, one with a malformed line.
Paste the output and exit code.

## Human check

Brinn reads the router and one stage `CONTEXT.md` template before the other five are written.

## On stop

An eval case cannot pass because the harness refuses a write the skill must make (the
reorganization run found it refuses writes under `.claude/`). Record the message in `RUN.md`, and
change the case, not the skill, only with Brinn's yes.
