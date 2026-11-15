# Agentic SDLC

A lean, product- and technology-agnostic delivery flow for one Product Owner directing agents. It is designed for a small agent team, not for reproducing a large company's ceremony.

## The flow

```text
Backlog → Architecture & Design → Development → Code Review → QA → Complete
                         ↘ Product Owner Review
```

Agents perform the normal work. The Product Owner enters only when a change is High-risk, needs a product judgement, or would do something irreversible.

1. Capture a short idea in the backlog.
2. The Architect turns it into a concise, buildable issue.
3. A Story Editor makes the reader-facing story plain English without changing its meaning.
4. Development, Code Review, and QA agents hand the work forward with evidence.
5. The item completes when its criteria pass. A High-risk item waits for the Product Owner at its required decision points.

The default is **Normal** work. High-risk describes an agent action or decision with a real-world effect, sensitive access, an unbounded recovery path, or a missing Product Owner decision—not merely an application that handles money, data, or accounts. [agentic-flow.md](docs/sdlc/agentic-flow.md) defines the boundary and escalation path.

## Reading path

**Before your first issue:**

1. [agentic-flow.md](docs/sdlc/agentic-flow.md) — The six-stage flow and when the Product Owner enters (5 min)
2. [work-items.md](docs/sdlc/work-items.md) — What the Architect delivers in each issue (10 min)
3. [quality-and-risk.md](docs/sdlc/quality-and-risk.md) — How work is verified and completed (10 min)

**When assigned a role:**

- [agent-roles/architect.md](docs/sdlc/agent-roles/architect.md)
- [agent-roles/story-editor.md](docs/sdlc/agent-roles/story-editor.md)
- [agent-roles/developer.md](docs/sdlc/agent-roles/developer.md)
- [agent-roles/code-reviewer.md](docs/sdlc/agent-roles/code-reviewer.md)
- [agent-roles/qa.md](docs/sdlc/agent-roles/qa.md)

**When the Story needs refinement:**

- [plain-language.md](plain-language.md) — Standards for clear, reader-facing issue text
- [writing-rules.md](writing-rules.md) and [humanizer.md](humanizer.md) — the writing rules and
  patterns `story-editor` applies

These three are shared documents: their home is `foundry-productivity`, and this plugin carries a
byte-identical copy of each, so it needs no other plugin installed. Where the project has a
`WRITING-RULES.md`, `story-editor` reads it first.

**Quick lookup by concern:**

| Document | Owns |
|---|---|
| [agentic-flow.md](docs/sdlc/agentic-flow.md) | Board stages, role handoffs, and the Product Owner exception path |
| [work-items.md](docs/sdlc/work-items.md) | The Architect's issue packet, plain-English story, scope, and acceptance criteria |
| [plain-language.md](plain-language.md) | The Story Editor's standard for readable Product Owner-facing issue text |
| [quality-and-risk.md](docs/sdlc/quality-and-risk.md) | Self-check, code review, QA, completion evidence, and High-risk gates |
| [agent-roles/](docs/sdlc/agent-roles/) | Small, tool-agnostic role templates for the agents in this flow |
| [PROCEDURES.md](PROCEDURES.md) | Every skill's steps, one file each in [procedures/](procedures/), with one line on when to use each |
| [RULES.md](RULES.md) | This plugin's rules, and its locked rules |

## Procedures

Each skill's steps live in [procedures/](procedures/), one file per skill, listed in
[PROCEDURES.md](PROCEDURES.md). A `SKILL.md` holds only its settings and one line pointing at its
procedure. The procedures name the action, not a Claude Code tool, so a runtime that is not Claude
Code can follow them from the index.

## The project's own rules

A project adds to [RULES.md](RULES.md), or replaces one of its rules, in `SDLC-RULES.md` at the
project root, from [the template](templates/SDLC-RULES.md): new rules under `## Added`, replaced
ones under `## Changed` with the reason. Two rules are locked and may be made stricter but never
replaced: *Commit only what the work item owns*, and section 3, *High-risk*. `foundry-doctor`
reports a `## Changed` entry that names one.

## Keep the board small

The board shows work and handoffs, not every internal event. A normal item moves through the six main stages. **Product Owner Review** is an exception stage; it is not a routine approval queue. Keep the story, plan, acceptance criteria, decisions, and evidence in the issue and pull request rather than creating a Project field for each one.

[tracker-adapter.md](docs/sdlc/tracker-adapter.md) gives a GitHub Projects-friendly mapping while keeping the core flow tracker-agnostic.

## Adopting this in a project

### Setup (30 minutes)

**The ordinary path is `/init-foundry`.** It generates the role agents into `.claude/agents/` and
leaves these documents where they are — the agents reach them in place, so there is nothing to keep
in sync. Configure the board with the stages in [agentic-flow.md](docs/sdlc/agentic-flow.md), and
choose the actual models, tools, test commands, and deployment rules in the project—not here.

**The pinned alternative**, for a project that must hold its own copy of the process (an audit
requirement, a runtime that is not Claude Code, or a deliberate version pin):

1. Copy or mount `docs/sdlc/` wherever the project keeps shared process documentation.
2. Tell agents where these documents live in the project's instruction file.
3. Accept the maintenance duty a copy creates — it does not follow this repository's changes.

[mount-contract.md](docs/sdlc/mount-contract.md) defines that copy's obligations.

### First issue

Start with one normal issue and adjust only what repeatedly proves necessary. The template intentionally does not prescribe a tracker, framework, agent runtime, model, or board automation.

## Extensions

The core SDLC does not require an orchestrator, a knowledge base, sandboxing, or a specific agent runtime. **Read [extensions.md](docs/sdlc/extensions.md) only if your project uses one of these.** If you're using task orchestration (like Claude Code or Railway) or a runtime that requires sandboxing, return to this after your first issue is complete. Otherwise, skip it.

[mount-contract.md](docs/sdlc/mount-contract.md) and [task-contract.md](docs/sdlc/task-contract.md) are technical references for orchestrators and runtimes that need structured work specs. They are not part of the core template.
