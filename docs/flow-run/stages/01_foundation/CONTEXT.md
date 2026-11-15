# 01_foundation — the plugin's folder, its rules, and its place in the repository

One job: create `plugins/foundry-flow/` in the final layout with its rules and stage documents, and
register it everywhere the repository lists its plugins. No skill, agent or hook yet.

## Inputs

- `RUN.md` *Decisions*: the tiers and who stops the flow, the agents, the run folders
- `docs/ai-native-sdlc.md`: *What the plugin is built from*, *The stages, as the plugin runs them*,
  *What ships in the plugin*
- `AGENTS.md` (repository root), `shared/PRECEDENCE.md`, `scripts/validate_repo.py`
- `plugins/foundry-productivity/`: `.claude-plugin/plugin.json`, `RULES.md`, `PROCEDURES.md` — the
  model of a plugin built in the final layout from the start
- `plugins/foundry-sdlc/RULES.md` and `docs/sdlc/agentic-flow.md`, `work-items.md`,
  `quality-and-risk.md`, `knowledge-capture.md` — the sources for the rules this plugin copies
- `../dts7x-tooling/issues/references/triage-rubric.md` and `choice-rubric.md`, and
  `../dts7x-tooling/issues/CONTEXT.md` *Tiers* — read for their shape only. Nothing specific to
  that project comes over (the reorganization run's decision of 2026-11-15)

**Do not change** anything under `plugins/foundry-sdlc/`.

## Process

1. **The plugin folder.** `plugins/foundry-flow/.claude-plugin/plugin.json`, named `foundry-flow`,
   with the version `RUN.md` *Decisions* sets (0.1.0 unless Brinn decided otherwise), a
   `README.md`, and an empty `PROCEDURES.md` index with its heading.
2. **`RULES.md`.** Numbered rules, from the plan's list: one file per stage; no stage starts until
   the previous stage's approval line is recorded in the run's `RUN.md`; the Normal / High-risk test
   and its three questions, copied from foundry-sdlc; the tiers and the approvals each keeps, as
   `RUN.md` *Decisions* sets them (Vicki before production; Brinn at the spec, the plan and the
   merge, by tier); objective and product-judgement criteria; the decision request; staging by
   explicit path; review independence ("a property of the context, not the skill"); each finding
   marked observed, reproduced or reasoned, and only a shown finding blocks. Each rule copied from
   foundry-sdlc names its source in the change log.
3. **Locked rules.** Propose the list in `RUN.md` *Decisions* first, as a question with a
   recommendation, and wait for Brinn's yes. Then write the `## Locked rules` table the way the
   other four plugins do. Vicki's approval before production is already decided as locked
   (`RUN.md` *Decisions*); the others are proposed.
4. **The two rubrics**, in `docs/`: `triage-rubric.md` (ordered rows that set a tier S, M or L) and
   `choice-rubric.md` (a scored choice that decides when its lead is clear, else asks). General
   wording, no tracker or project names.
5. **The stage documents**, `docs/stages/01-plan.md` to `06-maintain.md`: each stage's purpose,
   who does what, the file it writes, and its gate, from the plan's stage table, citing the
   playbook's pages.
6. **`templates/FLOW-RULES.md`**, the extension file, shaped like the other four (`## Added`,
   `## Changed`), default location `feature-run/`.
7. **Shared copies.** Copy `PRECEDENCE.md`, `plain-language.md`, `writing-rules.md` and
   `humanizer.md` from `shared/` into the plugin root.
8. **`shared/PRECEDENCE.md`.** Add foundry-flow: the plugin list, the extension-file table
   (`FLOW-RULES.md`, `feature-run/`), the contents table, and an ownership boundary saying
   foundry-sdlc and foundry-flow are alternatives a project chooses between, never both. Add its
   declaration to the detection table; the block's name is a decision the plan did not make, so
   propose one in `RUN.md` *Decisions* and wait. Date the change in the change log. Copy to every
   plugin.
9. **The repository's own lists.** In `scripts/validate_repo.py`: the plugin names, the shared-copy
   table, and the converted list. `.claude-plugin/marketplace.json` and `manifest.json`: a
   foundry-flow entry. `AGENTS.md`: the tier table names foundry-flow's portable folders, and the
   rule that `disallowedTools: Skill` belongs "to the five SDLC role agent templates only" names
   foundry-flow's stage agents too.

## Outputs

- `plugins/foundry-flow/`: `.claude-plugin/plugin.json`, `README.md`, `RULES.md`, `PROCEDURES.md`,
  `docs/triage-rubric.md`, `docs/choice-rubric.md`, `docs/stages/`, `templates/FLOW-RULES.md`, the
  four shared copies
- `shared/PRECEDENCE.md` and its copy in every plugin
- `scripts/validate_repo.py`, `.claude-plugin/marketplace.json`, `.claude-plugin/manifest.json`,
  `AGENTS.md`
- `RUN.md`, stage 01's row, and the decisions above

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
```

Both exit 0. Then show the new checks catch a fault, as the reorganization's stage 01 did: break a
foundry-flow shared copy by one line, then name a locked rule that does not exist; paste each
failing run and restore.

## Human check

Brinn approves the locked-rule list (step 3), the two rubrics (step 4), and the declaration block's
name (step 8) before each is written.

## On stop

`validate_repo.py` or `claude plugin validate` refuses a plugin with no skills. Record the exact
message in `RUN.md` *Found along the way* and ask Brinn; do not loosen a check to pass it.
