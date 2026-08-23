# Foundry

One plugin holding three rulesets that used to be three repositories: knowledge capture, Python
standards, and an SDLC delivery flow. Install once, use whichever parts a project needs.

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry
```

That is the whole install. There is no per-component install, and no component is mandatory — a
project that only wants a brain runs `/init-brain` and ignores the rest.

---

## What is in it

| Component | Owns | Skills |
|---|---|---|
| **brain** | Durable knowledge: capture, query, digest, review | `init-brain`, `query-brain`, `brain-dump`, `interview-brain`, `digest-brain`, `review-brain`, `validate-brain`, `absorb-projects`, `upgrade-brain`, `consult-brain` |
| **python** | Python/FastAPI standards, guides, layered rubrics | `init-standards`, `architect-feature`, `rubric-audit`, `rubric-remediate`, `promote-finding`, `review-python` |
| **sdlc** | Delivery flow, roles, work-item contract, High-risk gates | `architect`, `developer`, `code-reviewer`, `qa`, `story-editor`, `re-explain`, `create-agent`, `init-tracker`, `init-foundry`, `foundry-doctor` |

Twenty-six skills and one agent (`python-auditor`). Every skill is invocable on its own — the
components compose, they do not depend on each other. A missing component degrades to a skipped
section and a warning, never an error.

---

## Starting a project

```
/init-foundry
```

It detects which components are installed, asks which roles you want and what stack you are on,
then delegates: `init-standards` sets up Python gate config, `init-brain` sets up the brain, and
`create-agent` writes one agent per role into `.claude/agents/`.

Nothing is copied into your project except what a tool has to execute — gate config, and the
agents themselves. Guidance stays in the plugin and is read from there through
`${CLAUDE_PLUGIN_ROOT}`.

To add a role later:

```
/create-agent architect python
```

---

## Generated agents are deliberately narrow

Each agent `create-agent` writes carries two frontmatter settings that work together:

```yaml
skills:
  - foundry:architect
disallowedTools: Skill
```

The role skill is **preloaded** — injected into the agent's context at startup rather than fetched
at runtime. The `Skill` tool is then denied, so the agent works from its own role and cannot go
shopping for others. Where a role legitimately needs a second skill it is preloaded too: a
code-reviewer on a Python project gets `rubric-audit` and `review-python` alongside its own.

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
to Product Owner Review. See [sdlc/RULES.md](sdlc/RULES.md).

---

## Using one component without the others

Nothing forces the whole stack on a project.

| You want | Run | Ignore |
|---|---|---|
| Knowledge capture only | `/init-brain`, then `/brain-dump`, `/query-brain`, `/digest-brain` | python, sdlc |
| Python standards only | `/init-standards`, then `/rubric-audit` | brain, sdlc |
| Delivery flow only | `/init-foundry`, decline the brain and pick `generic`; then `/init-tracker` | brain, python |
| All three | `/init-foundry` | — |

---

## Where the boundaries are

Three components can overlap, so the boundaries are stated once in [RULES.md](RULES.md) rather
than argued per project:

- **Knowledge capture belongs to brain.** The SDLC describes the trust boundary; brain does the
  storing. `query-brain` reads it back under `brain/RULES.md` rule 19 — wiki before raw, current
  before historical, qualifiers preserved.
- **Three review skills, three questions.** `code-reviewer` asks whether the change matches its
  packet. `review-python` suggests. `rubric-audit` gates Pass/Fail. None substitutes for another.
- **`architect` then `architect-feature`**, in that order. The first produces the packet; the
  second derives the blueprint and Layer 3 rubric from it.

Precedence runs **project > component > Foundry > skill default**. A project's own `CLAUDE.md`
always wins, and a component's numbered rules outrank Foundry's general ones.

---

## Documentation

- [FOUNDRY.md](FOUNDRY.md) — how the pieces fit together
- [RULES.md](RULES.md) — precedence and ownership boundaries
- [docs/getting-started.md](docs/getting-started.md) — first project, start to finish
- [brain/README.md](brain/README.md) · [python/README.md](python/README.md) · [sdlc/README.md](sdlc/README.md) — per component

---

## Contributing

One repository, one version. All three components release together; there is no per-component
pinning. Changes to a component's rules belong in that component's `RULES.md`, not the root one,
which arbitrates only.

MIT.
