# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-reorganization`.

## Stages

| # | Stage | Commits (first..last) | Gate | Review | Approved |
|---|---|---|---|---|---|
| 01 | foundation | 51ec49d..(this row's commit) | PASS: `validate_repo.py` rc=0; `claude plugin validate --strict` rc=0 for `.`, brain, python, sdlc | | |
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
