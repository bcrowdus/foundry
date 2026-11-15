# 03_productivity — the new plugin, in the final layout from the start

One job: build `plugins/foundry-productivity/` as `docs/foundry-reorganization.md` Change 4
describes, with every procedure outside its skill.

## Inputs

- `docs/foundry-reorganization.md`, Changes 1 to 4
- `AGENTS.md` (repository root) and `shared/PRECEDENCE.md`, as stage 01 left them
- The sources it adapts, read only, in `/Users/bcrowdus/source/repos/dts7x-tooling`:
  `_shared/procedures/tooling-humanizer.md`, `issues/references/writing-rules.md`,
  `_shared/procedures/tooling-digest-summary.md`, `.claude/agents/tooling-summary-checker.md`,
  `_shared/procedures/session-handoff.md`, `scripts/session_handoff_hook.py`,
  `scripts/lint_summary.py`
- `plugins/foundry-sdlc/docs/sdlc/plain-language.md`

**Do not copy** anything specific to dts7x: card sections, Kanbn, ICM, Brinn's name as the reader.
The reader is "the person who approves" or "the reader", set by the project's `WRITING-RULES.md`.

## Process

1. **Shared sources.** Move `plain-language.md` to `shared/`. Write `shared/writing-rules.md` from
   dts7x's rules 5 to 29, made general. Copy the humanizer to `shared/humanizer.md` unchanged except
   its "Use in this repo" section, keeping the MIT notice. Add the three rows to
   `validate_repo.py`'s shared-copy table, and copy each into the plugins the table names. Leave a
   copy of `plain-language.md` in foundry-sdlc, since the table names it.
2. **The plugin.** `.claude-plugin/plugin.json` (name `foundry-productivity`, version 1.0.0),
   `RULES.md` with its locked rules marked, `PROCEDURES.md`, `procedures/`, and the skills, agent,
   hook, tool and template in Change 4. Each skill and agent is a pointer.
3. **The hook.** Standard-library Python, with a thin entry point for Claude Code's `SessionStart`.
   It prints nothing and exits 0 when there is no file, since a failing hook would block `/clear`.
4. **`tools/lint_text.py`.** Standard library only. Reads its plain-word table from
   `writing-rules.md`, so the words are listed once.
5. **`WRITING-RULES.md` and `init-writing`.** Every writing procedure reads the project's file first,
   then the plugin's copy. `init-writing` writes the `CLAUDE.md` declaration.
6. **Register.** Add the plugin to `.claude-plugin/marketplace.json` and to the converted list in
   `validate_repo.py`.
7. **Evals.** Two to four cases in `evals/`, run, results in `evals/BASELINE.md`.

## Outputs

- `plugins/foundry-productivity/`
- `shared/plain-language.md`, `shared/writing-rules.md`, `shared/humanizer.md`, and their copies
- `scripts/validate_repo.py`, `.claude-plugin/marketplace.json`
- `RUN.md`, stage 03's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-productivity; echo rc=$?
python3 plugins/foundry-productivity/tools/lint_text.py <a file with a known fault>; echo rc=$?
```

Validation exits 0; every eval case passes; the lint exits non-zero on the known fault and names it.

## Human check

Brinn reads `shared/writing-rules.md`: it is his rules made general, and he decides whether anything
general was lost or anything of his own leaked in.

## On stop

A dts7x rule only makes sense for dts7x cards. Leave it out and list it in `RUN.md` *Found along the
way*, so Brinn can decide whether it belongs in a project's `WRITING-RULES.md` instead.
