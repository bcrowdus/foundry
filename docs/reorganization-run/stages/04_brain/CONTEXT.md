# 04_brain — foundry-brain in the new layout

One job: move every brain skill's steps into `procedures/`, add `BRAIN-RULES.md`, mark the locked
rules, and show the evals still pass.

## Inputs

- `docs/foundry-reorganization.md`, Changes 1 and 2
- `AGENTS.md` (repository root) and `shared/PRECEDENCE.md`, as stage 01 left them
- `plugins/foundry-brain/`: `RULES.md`, `skills/*/SKILL.md`, `prompts/digest.md`,
  `templates/consuming-CLAUDE.md`, `migrations/`, `evals/BASELINE.md`

**Do not change** what any skill does. A step that looks wrong is listed in `RUN.md` *Found along
the way*, not fixed here.

## Process

1. **Procedures.** For each of the 10 skills, move its steps into `procedures/<name>.md`, word for
   word except for `${CLAUDE_PLUGIN_ROOT}` paths, which become plugin-relative, and tool names,
   which become actions. `prompts/digest.md` stays where it is; its procedure points at it.
2. **Pointers.** Each `SKILL.md` keeps its frontmatter and one pointer line.
3. **`PROCEDURES.md`**: each procedure and when to use it.
4. **Locked rules.** Mark the rules in `RULES.md` a project must not replace, the way stage 01
   agreed. Propose the list in `RUN.md` *Decisions* first and wait for Brinn's yes.
5. **`BRAIN-RULES.md`.** Every procedure that reads `RULES.md` also reads `<brain-root>/BRAIN-RULES.md`
   when it exists. Move the "Local rules on top of the kernel" section from
   `templates/consuming-CLAUDE.md` into a new `templates/BRAIN-RULES.md`. `init-brain` offers it.
   `validate-brain` checks that each `## Changed` entry names a rule that exists and is not locked.
6. **Brain schema.** Decide under `RULES.md` rule 24 whether step 5 is a schema change. If it is,
   bump the schema and write the migration. Either way, write the reason in `RUN.md` *Decisions*.
7. Add foundry-brain to the converted list in `validate_repo.py`.
8. Run the evals and compare with `evals/BASELINE.md`.

## Outputs

- `plugins/foundry-brain/`: `procedures/`, `PROCEDURES.md`, the 10 pointer skills, `RULES.md`,
  `templates/BRAIN-RULES.md`, and any migration
- `scripts/validate_repo.py`
- `RUN.md`, stage 04's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-brain; echo rc=$?
```

Validation exits 0. Every eval case scores as it did in `BASELINE.md` or better; a case marked
*fails today* may still fail.

## Human check

Brinn approves the locked-rule list (step 4) before it is written, and the schema decision (step 6).

## On stop

An eval case scores worse than its baseline. Compare the old `SKILL.md` with the new procedure,
find the lost or changed step, and fix the procedure. Do not change the case.
