# Foundry: Core Principles and Architecture

Foundry is a unified agent factory platform that consolidates three complementary systems into a single plugin with one discovery mechanism and one point of change.

## Philosophy

1. **Single Point of Change:** Updates to SDLC, Python standards, or brain skills propagate everywhere at once.
2. **Graceful Composition:** Components are optional; missing plugins degrade gracefully rather than break.
3. **Agent Factory as First-Class:** Agent generation is a skill, not a side effect. Agents are templates + composition, not monolithic.
4. **Skill-Driven Workflows:** Every action is a skill invocation, enabling reuse and introspection.
5. **Knowledge Integration:** SDLC flows automatically integrate knowledge capture, standards compliance, and decision tracking.

## How It Works

### 1. Installation

User installs Foundry once at their Claude Code user scope:
```
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry
```

All three components (brain, python, sdlc) are installed together. No separate marketplaces, no separate plugin system.

### 2. Project Setup

User invokes `init-foundry` skill in their project:
```
/skill init-foundry
```

This skill:
- Copies SDLC documentation to `.claude/sdlc/`
- Sets up brain directories if requested (`brain/raw/`, `brain/wiki/`, `brain/archive/`)
- Asks which agent roles to generate
- Asks about stack (generic, python, etc.)
- Asks whether to integrate brain or python standards
- Calls `create-agent` for each selected role
- Reports what was created and next steps

### 3. Agent Generation

When a project invokes `create-agent` skill (or it's called by `init-foundry`):
```
/skill create-agent --role architect --stack python --include-brain true
```

The skill:
- Loads the architect role definition from `sdlc/docs/agent-roles/architect.md`
- Loads the architect skill from `sdlc/.claude/skills/architect/SKILL.md`
- If stack=python: includes Python standards section pointing to `python/RULES.md`
- If include-brain=true: includes brain integration section
- Renders Jinja2 template `architect-agent.md.jinja2` with substitutions
- Writes to `.claude/agents/architect.md` in the consuming project
- Reports what was generated

### 4. Generated Agent Example

A generated architect agent (`.claude/agents/architect.md`) includes:

```markdown
---
name: architect
description: "Architect: turn backlog items into buildable issue packets"
model: opus
tools: Read, Bash, Edit, Write, Skill, AskUserQuestion
---

# Architect

@${FOUNDRY_SDLC}/docs/agent-roles/architect.md

## Python Standards (if stack=python)

When reviewing architecture, ensure L0 (universal) and L1 (Python/FastAPI) compliance:
[${FOUNDRY_PYTHON}/RULES.md]()

## Knowledge Integration (if include-brain=true)

Before proposing an architecture:
- Query existing decisions: `/skill brain-query --query "..."`
- After deciding: capture reasoning: `/skill brain-dump --decision "..."`

## Your Role

See attached role documentation. You are responsible for:
1. Analyzing the backlog item and treating it as a hypothesis
2. Inspecting existing code and product
3. Proposing the smallest change that meets the stated need
4. Ensuring Python standards compliance (if applicable)
5. Creating the Architect's packet...
```

### 5. Skill Orchestration

SDLC roles are implemented as skills that orchestrate the flow:

- **Architect skill:** calls `brain-query`, analyzes, calls `create-agent` if new role needed, produces work-item
- **Developer skill:** calls `brain-query` for context, implements, calls `brain-dump` with decisions
- **Code-reviewer skill:** calls `rubric-audit` (if Python), reads code, gate decision
- **QA skill:** runs tests, calls `brain-dump` with test results
- **Story-editor skill:** calls `brain-query` to understand context, curates backlog
- **High-risk-reviewer skill:** calls `rubric-audit`, checks against high-risk gates, escalates or approves

Each skill is independent but can invoke others via `/skill` commands.

## Precedence Chain

Configuration is resolved with this precedence (highest to lowest):

1. **Project-level:** `.claude/CLAUDE.md` in consuming project (overrides everything)
2. **Foundry-level:** `RULES.md` at Foundry root (applies to all components)
3. **Component-level:** `brain/RULES.md`, `python/RULES.md`, `sdlc/RULES.md` (component-specific)
4. **Skill-level:** Defaults baked into each skill

This allows teams to override Foundry defaults without maintaining forks.

## Discovery Mechanism

Foundry provides three ways for skills and agents to find and reference content:

### Environment Variable Resolution

Foundry resolves these automatically:
- `${FOUNDRY_ROOT}` → foundry plugin root
- `${FOUNDRY_BRAIN}` → brain component
- `${FOUNDRY_PYTHON}` → python component
- `${FOUNDRY_SDLC}` → sdlc component
- `${PROJECT_DIR}` → consuming project root

Used in markdown like: `[${FOUNDRY_PYTHON}/RULES.md]()`

### Manifest Registry

The `.claude-plugin/manifest.json` file maintains:
- Which skills belong to which component
- Dependencies between skills
- Documentation and rules for each component
- Where role definitions and agent templates live

Skills can query this registry to compose with other components.

### Cross-Plugin References

Skills reference other components' content like:
```
Read the Python standards: [${FOUNDRY_PYTHON}/RULES.md]()
Query decisions: /skill brain-query --query "..."
Audit code: /skill rubric-audit --path src/
```

If a component is missing, the reference degrades gracefully (link is dead, skill invocation warns "not installed").

## Components

### Brain Kernel

Captures, reviews, digests, and archives project decisions and knowledge.

**Skills:**
- `init-brain` — set up brain directories
- `brain-dump` — raw capture
- `brain-review` — refine captures
- `brain-digest` — convert to wiki
- `brain-archive` — archive old knowledge
- `brain-query` — search and retrieve

**Integrated by:** Architect, Developer, Story-editor skills (via optional integration)

### Python Patterns & Practices

Standards, guides, and rubrics for Python/FastAPI projects. Four-layer model: L0 (universal), L1 (Python/FastAPI), L2 (integration), L3 (feature).

**Skills:**
- `init-standards` — bootstrap project with gate config
- `architect-feature` — design feature with Layer 3 rubric
- `rubric-audit` — pass/fail compliance check
- `rubric-remediate` — fix audit failures
- `promote-finding` — turn recurring findings into rules
- `review-python` — advisory code review

**Integrated by:** Generated agents (if stack=python), code-reviewer skill

### SDLC

Six-stage delivery flow (backlog → architecture → development → code-review → QA → deploy), six agent roles, work-item contract, high-risk gates.

**Skills:**
- Six role skills: architect, developer, code-reviewer, qa-lead, story-editor, high-risk-reviewer
- `create-agent` — generate role-based agents
- `init-foundry` — bootstrap entire system

**Integrated by:** All agents call SDLC roles and skills

## Extending Foundry

### Adding a New Python Rubric

1. Create `python/rubrics/L2-{name}.md` or `L3-{name}.md`
2. Update `python/RULES.md` to reference it
3. Update `python/agents/python-auditor.md` if behavior changes
4. Users' projects auto-pick up the new rubric on next session (plugin is updated)

### Adding a New SDLC Role

1. Create `sdlc/docs/agent-roles/{role}.md` (role definition)
2. Create `sdlc/.claude/skills/{role}/SKILL.md` (skill implementation)
3. Create `sdlc/.claude/skills/create-agent/templates/{role}-agent.md.jinja2` (agent template)
4. Update `.claude-plugin/plugin.json` to list the new skill
5. Update `.claude-plugin/manifest.json` to register it
6. Users can now `create-agent --role {role}` or `init-foundry` will offer it

### Adding a New Brain Skill

1. Create `brain/.claude/skills/{skill}/SKILL.md`
2. Update `.claude-plugin/plugin.json` to list it
3. Update `.claude-plugin/manifest.json`
4. Document in `brain/README.md`

## When to Use Each Component Standalone

**Brain Kernel only:** Personal knowledge management, decision tracking, without SDLC or standards.

**Python Patterns only:** Mature team with existing SDLC, adding standards audit.

**SDLC only:** Team that wants delivery flow and role structure, no standards or knowledge integration.

**All three:** Complete agentic workflow with standardized delivery, compliance gates, and decision tracking.

Components auto-detect what's available and degrade gracefully if missing.
