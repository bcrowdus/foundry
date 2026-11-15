# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-reorganization`.

## Stages

| # | Stage | Commits (first..last) | Gate | Review | Approved |
|---|---|---|---|---|---|
| 01 | foundation | 51ec49d..eabf579 (this row recorded in the commit after) | PASS, every exit code 0; each new check shown failing and restored. Pasted under *Gate evidence*, stage 01 | 2 rounds: round 1 FAIL (1 blocking, 4 notes), round 2 PASS — `reviews/01-round-2.md` | 2026-11-15 |
| 02 | baseline | | | | |
| 03 | productivity | | | | |
| 04 | brain | | | | |
| 05 | python | | | | |
| 06 | sdlc | | | | |
| 07 | release | | | | |

*Gate*: PASS or FAIL, with the commands' exit codes. *Review*: rounds run and the last verdict, with
the review file. *Approved*: the date of Brinn's yes.

## Decisions

Each decision: the date, what was decided, who decided, and why.

- 2026-11-15 — Plugin for the new SDLC flow is named `foundry-flow`; `foundry-sdlc` stays as a
  second option, not retired. (Brinn)
- 2026-11-15 — A new plugin, `foundry-productivity`; `plain-language.md` moves to it. (Brinn)
- 2026-11-15 — Extension files are named `<NAME>-RULES.md`; some rules are locked against
  replacement. (Brinn)
- 2026-11-15 — Every plugin moves its procedures out of the skills in this run, not later. (Brinn)
- 2026-11-15 — The builder commits each stage before review without asking each time, for this run
  only; it pushes only after Brinn's yes. (Brinn)
- 2026-11-15 — The run stays on the branch the plan was written on, renamed
  `feature/foundry-reorganization`; no separate pull request for the plan. (Brinn)
- 2026-11-15 — At most three review rounds per stage, then Brinn decides. (Brinn)
- 2026-11-15 — Locked rules are listed in one place: a `## Locked rules` section in each plugin's
  `RULES.md`, a table naming each rule by its number or heading and why it is locked. Chosen over
  a `**Locked.**` marker on each rule because the three rulesets are laid out differently, so a
  table needs one check where a marker needs three. (Brinn)
- 2026-11-15 — A locked rule holds against the project's `CLAUDE.md` too, not only against an
  extension file; otherwise a project could switch one off by writing the change into `CLAUDE.md`.
  (Brinn)
- 2026-11-15 — The branch was renamed `feature/foundry-reorganization` by Brinn, after the
  builder's rename was blocked by the permission check. (Brinn)

## Found along the way

Things outside a stage's job, for Brinn to decide on.

- 2026-11-15 (stage 01) — `check_brain_invariants` in `scripts/validate_repo.py` reads phrases
  from `skills/query-brain/SKILL.md` and `skills/digest-brain/SKILL.md` directly. When stage 04
  moves those steps into `procedures/`, the check must read the procedures instead, or it fails on
  every converted skill (seen in a scratch copy: "query-brain/SKILL.md: no longer states its
  read-only contract"). Stage 04's job, recorded here so it is not missed.

## Gate evidence

Each stage's gate, pasted as run: the command, its output, its exit code.

### Stage 01 — run 2026-11-15, after review round 1

The breaks were made in the working tree, each restored from a backup before the next. The run
script lives outside the repository. In *one skill converted correctly*, `rc=1` comes from the other
five skills and the agent, still unconverted; the absence of a `review-python` line is the pass.
The final `git status` lists the round 1 fixes, uncommitted at the time of the run, and nothing the
breaks touched.

```text
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0

# Step 3, shared copies: add one line to a copy
✘ 1 problem(s):
  • plugins/foundry-python/PRECEDENCE.md: differs from shared/PRECEDENCE.md — edit the source and re-copy, never the copy
rc=1
# Step 3, shared copies: remove a copy (the other lines are older link checks catching the same file)
✘ 6 problem(s):
  • plugins/foundry-sdlc/RULES.md: broken relative link → PRECEDENCE.md
  • plugins/foundry-sdlc/RULES.md: broken relative link → PRECEDENCE.md
  • plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md: broken relative link → ../PRECEDENCE.md
  • plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md: broken relative link → ../PRECEDENCE.md
  • plugins/foundry-sdlc/skills/init-foundry/SKILL.md: ${CLAUDE_PLUGIN_ROOT}/PRECEDENCE.md does not exist in 'foundry-sdlc' — each plugin installs as an isolated copy of its own directory, so this resolves to nothing, and does so silently
  • plugins/foundry-sdlc/PRECEDENCE.md: missing — copy it from shared/PRECEDENCE.md
rc=1

# Step 4, adapters: CONVERTED_PLUGINS = ("foundry-python",), nothing moved
✘ 8 problem(s):
  • plugins/foundry-python/PROCEDURES.md: missing — a converted plugin lists its procedures
  • plugins/foundry-python/skills/architect-feature/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/init-standards/SKILL.md: holds 91 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/promote-finding/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/review-python/SKILL.md: holds 45 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/rubric-audit/SKILL.md: holds 124 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/rubric-remediate/SKILL.md: holds 48 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/agents/python-auditor.md: holds 47 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
rc=1
# Step 4: one skill converted correctly, with PROCEDURES.md and its procedure
rc=1
(no review-python line above: the converted skill passes)
# Step 4: the pointer names a procedure that does not exist
  • plugins/foundry-python/skills/review-python/SKILL.md: points at procedures/review-python.md, which does not exist
rc=1
# Step 4: a step left after the pointer
  • plugins/foundry-python/skills/review-python/SKILL.md: holds 2 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
rc=1

# Step 5, locked rules: a valid table in brain RULES.md (rule 1)
✔ repository structure checks passed
rc=0
# Step 5: a rule that does not exist, and a row with no reason
✘ 2 problem(s):
  • plugins/foundry-brain/RULES.md: '## Locked rules' names '999', which is not a rule in this file
  • plugins/foundry-brain/RULES.md: locked rule '2' gives no reason it is locked
rc=1
# Step 5: a heading that exists and one that does not, in python RULES.md
✘ 1 problem(s):
  • plugins/foundry-python/RULES.md: '## Locked rules' names 'Not A Heading', which is not a rule in this file
rc=1
# Step 5: the section written twice
✘ 1 problem(s):
  • plugins/foundry-python/RULES.md: '## Locked rules' appears 2 times — locked rules are listed in one place
rc=1

# Restored
$ git status --short
 M AGENTS.md
 M docs/reorganization-run/RUN.md
 M scripts/validate_repo.py
?? docs/reorganization-run/reviews/01-round-1.md
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
```
