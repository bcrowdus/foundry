# Foundry: Agent Factory Platform

Complete unified platform for agentic SDLC. Consolidates knowledge management, Python standards, and delivery flow into one plugin with one discovery mechanism.

**Install once. Generate role-based agents that compose all three domains. Update one place, propagate everywhere.**

---

## Three Components in One Plugin

| Component | Purpose | Skills |
|-----------|---------|--------|
| **Brain Kernel** | Capture, review, digest, and archive project decisions | `init-brain`, `brain-dump`, `brain-review`, `brain-digest`, `brain-archive`, `brain-query` |
| **Python Patterns** | Standards, guides, and layered rubrics for Python/FastAPI | `init-standards`, `architect-feature`, `rubric-audit`, `rubric-remediate`, `promote-finding`, `review-python` |
| **SDLC** | Six-stage delivery flow, agent roles, work-item contracts, high-risk gates | `architect`, `developer`, `code-reviewer`, `qa-lead`, `story-editor`, `high-risk-reviewer`, `create-agent`, `init-foundry` |

---

## Quick Start

### Install Foundry

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry
```

### Bootstrap Your Project

```bash
/skill init-foundry
```

This interactive skill will:
1. Ask which SDLC roles you want (architect, developer, code-reviewer, qa-lead, story-editor, high-risk-reviewer)
2. Ask your stack (generic, python)
3. Ask if you want brain integration
4. Generate tailored agents for your project
5. Set up SDLC docs and brain directories
6. Merge configuration into `.claude/CLAUDE.md`

### Start the SDLC Flow

```bash
/skill story-editor --backlog "your-tracker"
```

Or jump to architecture:

```bash
/skill architect --issue-id ITEM-123
```

---

## Core Concepts

### Agent Factory

Foundry generates role-specific agents on demand by composing:
- SDLC role definition + responsibility
- Optional Python standards (if stack=python)
- Optional brain integration (for knowledge capture)
- Optional project context (domain, constraints, testing approach)

Call the `create-agent` skill to generate a custom agent:

```bash
/skill create-agent \
  --role architect \
  --stack python \
  --include-brain true \
  --project-context "Microservice backend, PostgreSQL, async/await"
```

### Unified Discovery

All components share a single discovery mechanism:
- `.claude-plugin/manifest.json` — skill registry and dependencies
- Environment variables — `${FOUNDRY_ROOT}`, `${FOUNDRY_BRAIN}`, `${FOUNDRY_PYTHON}`, `${FOUNDRY_SDLC}`
- Cross-component references — skills call other skills, agents reference documentation

### Single Point of Change

Update any component (new SDLC role, new Python rubric, new brain skill) and changes propagate everywhere:
- Users' projects automatically see the update on next session
- No per-project version pinning needed
- All consuming projects use the same rules

---

## Documentation

- **[FOUNDRY.md](FOUNDRY.md)** — Core principles, philosophy, how it all works
- **[brain/README.md](brain/README.md)** — Knowledge capture and management
- **[python/README.md](python/README.md)** — Python standards, guides, and rubrics
- **[sdlc/README.md](sdlc/README.md)** — Delivery flow, agent roles, work-item contract

### Getting Started

- **[docs/getting-started.md](docs/getting-started.md)** — Your first Foundry project
- **[docs/agent-factory-guide.md](docs/agent-factory-guide.md)** — Creating custom agents
- **[docs/architecture.md](docs/architecture.md)** — How components interact

### Examples

- **[sdlc/examples/python-fastapi-project.md](sdlc/examples/python-fastapi-project.md)** — Walkthrough for Python backend
- **[sdlc/examples/generic-project.md](sdlc/examples/generic-project.md)** — Walkthrough for non-Python projects

---

## The Six SDLC Roles

Foundry provides six specialized agents that orchestrate delivery:

| Role | Responsibility | Key Skills |
|------|-----------------|-----------|
| **Architect** | Analyze backlog, propose architecture, create work-item contract | Issue analysis, design proposal, risk escalation |
| **Developer** | Implement to spec, write tests, commit with reasoning | Code writing, test implementation, knowledge capture |
| **Code Reviewer** | Merge gate verification, rubric audit, advisory feedback | Standards audit (if Python), design review, escalation |
| **QA Lead** | Testing strategy, test execution, quality gate | Test design, coverage verification, SLA validation |
| **Story Editor** | Backlog curation, story refinement, prioritization | Story refinement, prioritization, context integration |
| **High-Risk Reviewer** | Security, compliance, data integrity, architecture escalation | Threat review, compliance check, risk assessment |

Each role is implemented as a skill and generated as an agent tailored to your project.

---

## Component Highlights

### Brain Kernel
**For:** Capturing architectural decisions, implementation patterns, test insights, and team knowledge.

- `brain-dump` — Raw capture (thoughts, decisions, findings)
- `brain-review` — Refine raw captures into decisions
- `brain-digest` — Convert reviewed items into wiki entries
- `brain-archive` — Archive old knowledge for reference
- `brain-query` — Search and retrieve decisions

Workflow: Raw → Review → Wiki. Archive when superseded.

### Python Patterns & Practices
**For:** Python/FastAPI projects with auditable standards.

**Guides:** 15 detailed guides covering style, SOLID, patterns, data access, DI/IoC, async, testing, FastAPI, messaging, code review, tooling, HTTP clients, SQL.

**Rubrics:** Four-layer model:
- **L0** (universal): secrets, timeouts, idempotency, money, cleanup — 17 items
- **L1** (Python/FastAPI): type hints, async safety, structured errors — 25 items
- **L2** (integration): project-specific integration patterns
- **L3** (feature): per-feature requirements

Pass/fail compliance auditing via `rubric-audit` skill.

### SDLC
**For:** Structured delivery with six stages and agent orchestration.

**Stages:**
1. Backlog curation (story-editor)
2. Architecture (architect)
3. Development (developer)
4. Code review (code-reviewer)
5. QA (qa-lead)
6. High-risk gate (high-risk-reviewer if escalated)

**Work-Item Contract:** Specification, test names, acceptance criteria, implementation notes.

**High-Risk Escalation:** Automatic gate for security, data loss, compliance, architecture, performance.

---

## Use Cases

### Complete Agentic SDLC
Install all three components. Bootstrap with `init-foundry`. Run the full six-stage flow with agents orchestrating each role.

### Knowledge + Standards
Install brain-kernel + python-patterns. Use for decision tracking + Python standards audit.

### Standards Only
Install python-patterns for Python audits and code review guidance without SDLC structure.

### Knowledge Only
Install brain-kernel for personal knowledge management and decision tracking.

### Custom Roles
Use `create-agent` to customize agents for your team's specific context.

---

## Contributing

This is a unified monorepo. All changes to any component (brain, python, sdlc) are committed together and released as a single version.

**Before contributing:**
- Read the component's contributing guidelines
- Ensure changes include documentation and examples
- Tag a release when standards or structure change

---

## License

MIT

---

## Questions?

See [docs/faq.md](docs/faq.md) or the README in any component (brain, python, sdlc).

**Next:** Run `/skill init-foundry` to bootstrap your first project.
