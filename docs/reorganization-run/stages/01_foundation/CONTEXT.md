# 01_foundation — the repository rules every later stage is checked against

One job: write the rules and checks for the new layout, before any plugin moves into it.

## Inputs

- `docs/foundry-reorganization.md`, Changes 1 to 3 and *The other gaps*
- `AGENTS.md` (repository root)
- `shared/PRECEDENCE.md`
- `scripts/validate_repo.py`: `check_portability`, `check_plugin_isolation`, `check_skills`, and the
  `PRECEDENCE_SOURCE` and `PRECEDENCE_COPIES` constants

**Do not load** any plugin's skills: no plugin changes in this stage.

## Process

0. **Branch.** If the current branch is `feature/ai-native-sdlc-plan`, rename it
   `feature/foundry-reorganization` (`git branch -m`). Commit the plan files first, by explicit
   path: `docs/foundry-reorganization.md`, `docs/ai-native-sdlc.md`,
   `docs/AI-Native-SDLC-Playbook.pdf`, and `docs/reorganization-run/`.
1. **`AGENTS.md`.** Add `procedures/` and `PROCEDURES.md` to the portable tier for every plugin. Add
   the rule that an adapter file holds settings and a pointer only, and that a procedure names an
   action, never a tool. Add the shared-copy rule: edit the source in `shared/`, never a copy.
2. **`shared/PRECEDENCE.md`.** Add the extension file to the project level of the precedence
   chain: `<NAME>-RULES.md`, where it lives, its *Added* and *Changed* sections, local rule
   numbering, and that a project copy of a template replaces the plugin's. Add locked rules: an
   extension file may add to a locked rule, never replace it. Date the change in its change log
   and state what the old text said. Leave the list of plugins alone; stage 07 updates it.
3. **`validate_repo.py`, shared copies.** Replace the one-file precedence check with a table of
   shared files and the plugins that carry each. Start it with `PRECEDENCE.md` only; stages 03
   and 06 add rows as the files arrive.
4. **`validate_repo.py`, adapters.** Add a check that a `SKILL.md` or agent file in a plugin listed
   as converted holds only frontmatter and a pointer, and that the procedure it points at exists.
   The list of converted plugins starts empty; stages 03 to 06 each add theirs.
5. **`validate_repo.py`, extension files.** Add a check, run against every plugin's `RULES.md`, that
   each rule marked locked is marked in one agreed way, so later stages can find them.
6. Copy `shared/PRECEDENCE.md` to all three plugins.

## Outputs

- `AGENTS.md`, `shared/PRECEDENCE.md` and its three copies, `scripts/validate_repo.py`
- `RUN.md`, stage 01's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
```

Every exit code is 0. The new checks are proven, not assumed: for each check from steps 3 to 5,
break a file on purpose, show the check fail, then restore the file. Paste each run.

## Human check

Brinn reads the new `PRECEDENCE.md` sections and the `AGENTS.md` rules. Every later stage is checked
against them.

## On stop

How a locked rule is marked (step 5) is a choice the plan did not make. Propose two ways with a
recommendation in `RUN.md` *Decisions*, and ask before writing the check.
