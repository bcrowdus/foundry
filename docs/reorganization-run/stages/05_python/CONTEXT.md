# 05_python — foundry-python in the new layout

One job: move every python skill's steps and the `python-auditor` agent's steps into `procedures/`,
add `PYTHON-RULES.md`, mark the locked rules, and show the evals still pass.

## Inputs

- `docs/foundry-reorganization.md`, Changes 1 and 2
- `AGENTS.md` (repository root) and `shared/PRECEDENCE.md`
- `plugins/foundry-python/`: `RULES.md`, `skills/*/SKILL.md`, `agents/python-auditor.md`,
  `evals/BASELINE.md`
- `RUN.md` *Decisions*: how stage 01 marks locked rules, and what stage 04 settled

**Do not change** the guides, the rubrics or what any skill does.

## Process

1. **Procedures and pointers** for the 6 skills and `python-auditor`, as stage 04 steps 1 and 2.
   `python-auditor` keeps `Skill` in its tools (`AGENTS.md`).
2. **`PROCEDURES.md`.**
3. **Locked rules.** Propose the list in `RUN.md` *Decisions*; wait for Brinn's yes.
4. **`PYTHON-RULES.md`.** The `## Python Standards` block in the project's `CLAUDE.md` stays the
   declaration and holds the settings `init-standards` writes. `PYTHON-RULES.md` holds the project's
   own added and changed rules. Every procedure that reads `RULES.md` reads it too. `init-standards`
   offers it.
5. Add foundry-python to the converted list. Run the evals and compare with the baseline.

## Outputs

- `plugins/foundry-python/`: `procedures/`, `PROCEDURES.md`, the pointer skills and agent,
  `RULES.md`, `templates/PYTHON-RULES.md`
- `scripts/validate_repo.py`
- `RUN.md`, stage 05's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-python; echo rc=$?
```

As stage 04: validation exits 0, and no eval case scores worse than its baseline.

## Human check

Brinn approves the locked-rule list before it is written.

## On stop

As stage 04: an eval case that scores worse sends the builder back to the procedure, not the case.
