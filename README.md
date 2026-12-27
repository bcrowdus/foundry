# Foundry

Four plugins in one repository: knowledge capture, Python standards, writing tools with session
handoff, and a change pipeline. Each installs on its own, versions on its own, and works without the others.

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-python    # Python standards and rubrics
/plugin install foundry-brain     # knowledge capture
/plugin install foundry-productivity   # writing tools and session handoff
/plugin install foundry-flow      # changes as drops through six stages
```

Install any of them, or all four. A project that only wants a brain installs `foundry-brain`, runs
`/foundry-brain:init-brain`, and never sees the other plugins' commands.

> **Had `foundry-sdlc`, or Foundry 1.x?** `foundry-sdlc` has been removed. See
> [Moving off foundry-sdlc](#moving-off-foundry-sdlc).

---

## What is in it

| Plugin | Owns | Skills |
|---|---|---|
| **foundry-brain** | Durable knowledge: capture, query, digest, review | `init-brain`, `query-brain`, `brain-dump`, `interview-brain`, `digest-brain`, `review-brain`, `validate-brain`, `absorb-projects`, `upgrade-brain`, `consult-brain` |
| **foundry-python** | Python/FastAPI standards, guides, layered rubrics | `init-standards`, `architect-feature`, `rubric-audit`, `rubric-remediate`, `promote-finding`, `review-python` |
| **foundry-productivity** | Plain words, session handoff | `in-laymans-terms`, `session-handoff`, `session-handoff-resume`, `init-writing` |
| **foundry-flow** | Drops, stages, the drop check and proof | `init-flow`, `start-drop`, `work-drop`, `playbook-audit`, `post-office` |

Twenty-five skills and one agent (`python-auditor`), across four installs. The plugins compose; none
depends on another. A missing plugin degrades to a skipped section and a warning, never an error.

---

## Starting a project

[Getting started](docs/getting-started.md) takes a project from nothing to its first change through
`foundry-flow`.

---

## Using one plugin without the others

Nothing forces the whole stack on a project, and now nothing installs it either.

| You want | Install | Run |
|---|---|---|
| Knowledge capture only | `foundry-brain` | `/foundry-brain:init-brain`, then `brain-dump`, `query-brain`, `digest-brain` |
| Python standards only | `foundry-python` | `/foundry-python:init-standards`, then `rubric-audit` |
| Writing tools only | `foundry-productivity` | `/foundry-productivity:init-writing`, then `in-laymans-terms`, `session-handoff` |
| The change pipeline only | `foundry-flow` | `/foundry-flow:init-flow`, then `start-drop` |
| Everything | all four | `/foundry-flow:init-flow`, which can run the other setups for you |

---

## Where the boundaries are

Four plugins can overlap, so the boundaries are stated once in
[shared/PRECEDENCE.md](shared/PRECEDENCE.md) rather than argued per project:

- **Knowledge capture belongs to foundry-brain.** `query-brain` reads it back under rule 19 of `foundry-brain`'s own `RULES.md` — wiki
  before raw, current before historical, qualifiers preserved.
- **Two review skills, two questions.** `review-python` suggests. `rubric-audit` gates Pass/Fail.
  Neither substitutes for the other.
- **Plain words and session handoff belong to foundry-productivity.**
- **The change pipeline belongs to foundry-flow.**

Precedence runs **project > plugin > Foundry > skill default**. A project's own `CLAUDE.md` and
extension files win, except over a locked rule, and a plugin's numbered rules outrank Foundry's
general ones.

---

## Extending a plugin from your project

Each plugin reads one file your project owns, after its own `RULES.md`:

| Plugin | Your file | Default location |
|---|---|---|
| foundry-brain | `BRAIN-RULES.md` | the brain root |
| foundry-python | `PYTHON-RULES.md` | the project root |
| foundry-productivity | `WRITING-RULES.md` | the project root |
| foundry-flow | `FLOW-RULES.md` | `pipelines/flow/` |

It has two sections: `## Added` for your own rules, numbered "Local rule 1", "Local rule 2", and
`## Changed` for a plugin rule you replace, by number, with why and who decided. Your file wins
where the two disagree, except over a **locked** rule: each plugin lists a few in a
`## Locked rules` table in its `RULES.md`, and you may make one stricter but never replace it. Each
plugin ships the file as a template in its `templates/` folder.

**No plugin may read another's files.** Each installs as an isolated copy of its own directory, so a
path reaching a sibling finds nothing — silently. A plugin detects a sibling by what the consuming
project declares in its `CLAUDE.md`, never by a filesystem path. `scripts/validate_repo.py` enforces
this, and also proves each shared document's copies are byte-identical to the source in `shared/`.

**A skill's steps live in a procedure.** Each plugin has a `procedures/` folder and a
`PROCEDURES.md` index; a skill or agent file holds only its settings and one line pointing at its
procedure. The procedures name actions, not Claude Code tools, so another agent tool can follow
them.

---

## Moving off foundry-sdlc

`foundry-sdlc`, the role-and-agent delivery flow, was removed. `foundry-flow` is the delivery flow
now. A 1.x `foundry` install pointed at `foundry-sdlc`, so this covers it too.

**The installed plugin.** Once your copy of the marketplace updates, Claude Code drops
`foundry-sdlc` from your settings and says `Removed from the "foundry-marketplace" marketplace`, and
its commands stop. Settings managed by an organization have to be edited by their administrator.

**A project that was set up with it** keeps its files, and nothing deletes them:

| In your project | What to do |
|---|---|
| `.claude/agents/` files that list `foundry-sdlc:<role>` under `skills:` | Delete them. Their procedure can no longer load |
| `SDLC-RULES.md` | Move any rule you still want into `pipelines/flow/FLOW-RULES.md` or `CLAUDE.md`, then delete it |
| The `## Foundry Configuration` block in `CLAUDE.md`, and a tracker mapping recorded there | Delete them |
| `.github/ISSUE_TEMPLATE/work-item.yml` | Keep it if you still use it, but take out the mentions of the Architect |

Then run `/plugin install foundry-flow` and `/foundry-flow:init-flow`. Work items in a tracker are
not converted: start a drop for each one you still want. Python standards and brain setups are
unaffected.

---

## Documentation

- [FOUNDRY.md](FOUNDRY.md) — how the pieces fit together, and the measured Claude Code mechanics
- [shared/PRECEDENCE.md](shared/PRECEDENCE.md) — precedence and ownership boundaries, copied into each plugin
- [docs/getting-started.md](docs/getting-started.md) — first project, start to finish
- [foundry-brain](plugins/foundry-brain/README.md) · [foundry-python](plugins/foundry-python/README.md) · [foundry-productivity](plugins/foundry-productivity/README.md) · [foundry-flow](plugins/foundry-flow/README.md) — per plugin

---

## Contributing

One repository, four independently versioned plugins. A plugin's rules belong in its own
`RULES.md`; `shared/PRECEDENCE.md` arbitrates between plugins. A shared document is never edited in
a plugin's copy — edit the source in `shared/` and re-copy, which `scripts/validate_repo.py`
checks. The rules for changing the repository are in [AGENTS.md](AGENTS.md).

Run both gates before pushing:

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
for t in . plugins/*; do claude plugin validate "$t" --strict; done
```

MIT.
