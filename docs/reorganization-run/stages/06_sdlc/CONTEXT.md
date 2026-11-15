# 06_sdlc — foundry-sdlc in the new layout

One job: move every sdlc skill's steps into `procedures/`, add `SDLC-RULES.md`, mark the locked
rules, point `story-editor` at the shared writing copies, and show the evals still pass.

## Inputs

- `docs/foundry-reorganization.md`, Changes 1 to 3
- `AGENTS.md` (repository root) and `shared/PRECEDENCE.md`
- `plugins/foundry-sdlc/`: `RULES.md`, `skills/*/SKILL.md`, `docs/sdlc/`, `templates/`,
  `evals/BASELINE.md`
- `RUN.md` *Decisions*

**Do not change** the stage names, the task-contract schema or the role agent templates'
`disallowedTools: Skill` (`AGENTS.md`). `create-agent`'s renderer and templates stay where they are.

## Process

1. **Procedures and pointers** for the 10 skills, as stage 04 steps 1 and 2. The role skills
   already send their rules to `docs/sdlc/`; their steps move to `procedures/`, their rules stay.
2. **`PROCEDURES.md`.**
3. **Writing.** `story-editor`'s procedure reads the project's `WRITING-RULES.md`, then this
   plugin's copies of `plain-language.md`, `writing-rules.md` and `humanizer.md`. Fix every link to
   `docs/sdlc/plain-language.md` that the stage 03 move changed.
4. **Locked rules.** Propose the list in `RUN.md` *Decisions*; wait for Brinn's yes.
5. **`SDLC-RULES.md`.** Every procedure that reads `RULES.md` reads it too. `init-foundry` offers
   it. `mount-contract.md`'s override guidance points to it.
6. Add foundry-sdlc to the converted list. Run the evals and compare with the baseline.

## Outputs

- `plugins/foundry-sdlc/`: `procedures/`, `PROCEDURES.md`, the pointer skills, `RULES.md`,
  `templates/SDLC-RULES.md`, the changed links
- `scripts/validate_repo.py`
- `RUN.md`, stage 06's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-sdlc; echo rc=$?
```

As stage 04. Also: render one agent with `create-agent`'s renderer and confirm no `{% %}` marker
survives (`AGENTS.md`, *Before pushing*).

## Human check

Brinn approves the locked-rule list before it is written.

## On stop

As stage 04.
