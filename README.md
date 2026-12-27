# Foundry

Five plugins in one repository: knowledge capture, Python standards, an SDLC delivery flow, writing
tools with session handoff, and a change pipeline. Each installs on its own, versions on its own, and works without the others.

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-sdlc      # role agents and delivery flow
/plugin install foundry-python    # Python standards and rubrics
/plugin install foundry-brain     # knowledge capture
/plugin install foundry-productivity   # writing tools and session handoff
/plugin install foundry-flow      # changes as drops through six stages
```

Install any of them, or all five. A project that only wants a brain installs `foundry-brain`, runs
`/foundry-brain:init-brain`, and never sees the other twenty-four commands.

> **Upgrading from Foundry 1.x?** The single `foundry` plugin became three plugins at 2.0.0, and the
> command prefix moved with it: `/foundry:query-brain` is now `/foundry-brain:query-brain`. Skill
> *names* did not change — only the plugin in front of the colon. Agents generated before 2.0.0 name
> the old prefix in their frontmatter and must be regenerated with `/foundry-sdlc:create-agent`. See
> [Upgrading](#upgrading-from-1x).

---

## What is in it

| Plugin | Owns | Skills |
|---|---|---|
| **foundry-brain** | Durable knowledge: capture, query, digest, review | `init-brain`, `query-brain`, `brain-dump`, `interview-brain`, `digest-brain`, `review-brain`, `validate-brain`, `absorb-projects`, `upgrade-brain`, `consult-brain` |
| **foundry-python** | Python/FastAPI standards, guides, layered rubrics | `init-standards`, `architect-feature`, `rubric-audit`, `rubric-remediate`, `promote-finding`, `review-python` |
| **foundry-sdlc** | Delivery flow, roles, work-item contract, High-risk gates | `architect`, `developer`, `code-reviewer`, `qa`, `story-editor`, `re-explain`, `create-agent`, `init-tracker`, `init-foundry`, `foundry-doctor` |
| **foundry-productivity** | Plain words, session handoff | `in-laymans-terms`, `session-handoff`, `session-handoff-resume`, `init-writing` |
| **foundry-flow** | Drops, stages, the drop check and proof | `init-flow`, `start-drop`, `work-drop`, `playbook-audit`, `post-office` |

Thirty-four skills and one agent (`python-auditor`), across five installs. The plugins compose; none
depends on another. A missing plugin degrades to a skipped section and a warning, never an error.

---

## Starting a project

```
/foundry-sdlc:init-foundry
```

It detects which of the other plugins your project uses, asks which roles you want and what stack you are
on, then delegates: `init-standards` sets up Python gate config, `init-brain` sets up the brain, and
`create-agent` writes one agent per role into `.claude/agents/`. Where a plugin is missing it names
it and gives the install command rather than dropping the option silently.

Nothing is copied into your project except what a tool has to execute — gate config, and the agents
themselves. Guidance stays in the plugin and is read from there through `${CLAUDE_PLUGIN_ROOT}`.

To add a role later:

```
/foundry-sdlc:create-agent architect python
```

---

## Generated agents are deliberately narrow

Each agent `create-agent` writes carries two frontmatter settings that work together:

```yaml
skills:
  - foundry-sdlc:architect
disallowedTools: Skill
```

The role skill is **preloaded** — injected into the agent's context at startup rather than fetched
at runtime. The `Skill` tool is then denied, so the agent works from its own role and cannot go
shopping for others. Where a role legitimately needs a second skill it is preloaded too: a
code-reviewer on a Python project gets `foundry-python:rubric-audit` and `foundry-python:review-python`
alongside its own.

This narrowing applies to the five SDLC role agents and nothing else. Skills themselves are
unrestricted, and the `python-auditor` agent deliberately keeps `Skill` in its tools, because
orchestrating the audit-remediate-promote cycle is its whole job.

---

## The SDLC roles

| Role | Owns | Handoff |
|---|---|---|
| **story-editor** | The Story's plain language, nothing else | Polished Story, or a question |
| **architect** | Turning a backlog item into a buildable packet | Issue packet, or a decision request |
| **developer** | Implementing an approved packet | Change, evidence, durable handoff |
| **code-reviewer** | Whether the change delivers its packet | Approval or actionable findings |
| **qa** | Whether acceptance criteria have evidence | Complete, or return to the stage that can fix it |

Stages run backlog → architecture → development → code review → QA → complete.

There is no separate high-risk reviewer. High-risk work gets the same review at greater depth,
from a context outside the one that built the change; anything needing a product decision routes
to Product Owner Review. See [foundry-sdlc/RULES.md](plugins/foundry-sdlc/RULES.md).

---

## Using one plugin without the others

Nothing forces the whole stack on a project, and now nothing installs it either.

| You want | Install | Run |
|---|---|---|
| Knowledge capture only | `foundry-brain` | `/foundry-brain:init-brain`, then `brain-dump`, `query-brain`, `digest-brain` |
| Python standards only | `foundry-python` | `/foundry-python:init-standards`, then `rubric-audit` |
| Delivery flow only | `foundry-sdlc` | `/foundry-sdlc:init-foundry`, decline the brain and pick `generic`; then `init-tracker` |
| Writing tools only | `foundry-productivity` | `/foundry-productivity:init-writing`, then `in-laymans-terms`, `session-handoff` |
| The change pipeline only | `foundry-flow` | `/foundry-flow:init-flow`, then `start-drop` |
| The delivery flow with everything | `foundry-sdlc`, `foundry-brain`, `foundry-python`, `foundry-productivity` | `/foundry-sdlc:init-foundry`, then `/foundry-productivity:init-writing` |

---

## Where the boundaries are

Five plugins can overlap, so the boundaries are stated once in
[shared/PRECEDENCE.md](shared/PRECEDENCE.md) rather than argued per project:

- **Knowledge capture belongs to foundry-brain.** The SDLC describes the trust boundary; brain does
  the storing. `query-brain` reads it back under rule 19 of `foundry-brain`'s own `RULES.md` — wiki
  before raw, current before historical, qualifiers preserved.
- **Three review skills, three questions.** `code-reviewer` asks whether the change matches its
  packet. `review-python` suggests. `rubric-audit` gates Pass/Fail. None substitutes for another.
- **`architect` then `architect-feature`**, in that order. The first produces the packet; the
  second derives the blueprint and Layer 3 rubric from it.
- **Plain words and session handoff belong to foundry-productivity.** `story-editor` keeps its own
  copies of the writing rules in foundry-sdlc.
- **The change pipeline belongs to foundry-flow.** A piece of work goes through it or through the
  `foundry-sdlc` delivery flow, not both.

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
| foundry-sdlc | `SDLC-RULES.md` | the project root |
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

## Upgrading from 1.x

| What changed | What to do |
|---|---|
| One `foundry` plugin became three | `/plugin install` the ones you want. The marketplace redirects the old `foundry` name to `foundry-sdlc`. |
| Command prefixes moved | `/foundry:X` → `/foundry-brain:X`, `/foundry-python:X`, or `/foundry-sdlc:X`, per the table above. Skill names are unchanged. |
| Generated agents name the old prefix | Regenerate each with `/foundry-sdlc:create-agent <role>`. An agent whose `skills:` list names `foundry:…` resolves to nothing. |
| `init-foundry` no longer path-tests for siblings | Nothing, unless your project uses a brain or Python standards and never declared it in `CLAUDE.md`. Run `/foundry-sdlc:foundry-doctor` to check. |

Versions diverge from 2.0.0 onward: a fix to one plugin no longer forces a release of the others.

---

## Documentation

- [FOUNDRY.md](FOUNDRY.md) — how the pieces fit together, and the measured Claude Code mechanics
- [shared/PRECEDENCE.md](shared/PRECEDENCE.md) — precedence and ownership boundaries, copied into each plugin
- [docs/getting-started.md](docs/getting-started.md) — first project, start to finish
- [foundry-brain](plugins/foundry-brain/README.md) · [foundry-python](plugins/foundry-python/README.md) · [foundry-sdlc](plugins/foundry-sdlc/README.md) · [foundry-productivity](plugins/foundry-productivity/README.md) · [foundry-flow](plugins/foundry-flow/README.md) — per plugin

---

## Contributing

One repository, five independently versioned plugins. A plugin's rules belong in its own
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
