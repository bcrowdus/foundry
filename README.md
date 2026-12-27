# Foundry

Four plugins in one repository: knowledge capture, Python standards, writing tools with session
handoff, and a change pipeline. Each installs on its own, versions on its own, and works without the others.

In the change pipeline, each change is called a **drop**. A drop moves through six stages: intent,
spec, plan, build, test and deploy.

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-python    # Python standards and rubrics
/plugin install foundry-brain     # knowledge capture
/plugin install foundry-productivity   # writing tools and session handoff
/plugin install foundry-flow      # changes as drops through six stages
```

Install any of them, or all four. A project that only wants a brain installs `foundry-brain`, runs
`/foundry-brain:init-brain`, and never sees the other plugins' commands.

> **Did you use `foundry-sdlc` or Foundry 1.x?** `foundry-sdlc` is gone. See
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

You don't need all of Foundry. Install only the plugins you want.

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

`foundry-sdlc` ran your work through roles and agents. It is gone, and `foundry-flow` replaces it.

**The plugin.** When your copy of the marketplace updates, Claude Code takes `foundry-sdlc` out of
your settings. It shows `Removed from the "foundry-marketplace" marketplace`, and the commands stop.
If your organization manages your settings, an administrator has to edit them.

**If you still have the old `foundry` 1.x plugin,** it goes too. It also held the brain and Python
commands, so you lose those until you install `foundry-brain` and `foundry-python`. Their commands
start with the new plugin name: `/foundry:query-brain` is now `/foundry-brain:query-brain`.

**Your project keeps its files.** Nothing deletes them for you:

| In your project | What to do |
|---|---|
| Files in `.claude/agents/` that list `foundry-sdlc:<role>` or `foundry:<role>` under `skills:` | Delete them. They can no longer load their steps |
| `SDLC-RULES.md` | Move the rules you still want to `pipelines/flow/FLOW-RULES.md` or `CLAUDE.md`. Then delete it |
| The `## Foundry Configuration` block in `CLAUDE.md`, and any tracker mapping there | Delete them |
| `.github/ISSUE_TEMPLATE/work-item.yml` | If you still use it, remove the mentions of the Architect. If not, delete it |

Then run `/plugin install foundry-flow` and `/foundry-flow:init-flow`. Work items in a tracker do not
move over, so start a drop for each one you still want. Your Python standards and brain files stay as
they are.

---

## Documentation

- [FOUNDRY.md](FOUNDRY.md) — how the pieces fit together
- [docs/claude-code-mechanics.md](docs/claude-code-mechanics.md) — how Claude Code behaved when tested
- [docs/adr/](docs/adr/) — why the larger choices were made
- [shared/PRECEDENCE.md](shared/PRECEDENCE.md) — precedence and ownership boundaries, copied into each plugin
- [docs/getting-started.md](docs/getting-started.md) — first project, start to finish
- [foundry-brain](plugins/foundry-brain/README.md) · [foundry-python](plugins/foundry-python/README.md) · [foundry-productivity](plugins/foundry-productivity/README.md) · [foundry-flow](plugins/foundry-flow/README.md) — per plugin

---

## Contributing

One repository, four independently versioned plugins. A plugin's rules belong in its own
`RULES.md`; `shared/PRECEDENCE.md` arbitrates between plugins. A shared document is never edited in
a plugin's copy — edit the source in `shared/` and re-copy, which `scripts/validate_repo.py`
checks. The rules for changing the repository are in [AGENTS.md](AGENTS.md).

Run these checks before pushing:

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
for t in . plugins/*; do claude plugin validate "$t" --strict; done
```

---

## License

[MIT](LICENSE). You may use, copy, change and share Foundry, free of charge. If you share a copy,
keep the copyright and license notice in it. Foundry comes with no warranty.

Parts of it build on other people's work. The plain-words steps are adapted from Matt Pocock's
`wait-what` skill and keep that MIT notice. [foundry-flow's credits](plugins/foundry-flow/README.md#credits)
list its sources.
