# Foundry Rules and Precedence

This document defines the precedence chain for configuration and how Foundry resolves conflicts between rules at different levels.

## Precedence Chain (High to Low)

1. **Project-level** (`.claude/CLAUDE.md` in consuming project)
   - Highest priority: project-specific overrides
   - Examples: custom agent definitions, project-specific standards, testing requirements

2. **Foundry-level** (`RULES.md` at Foundry root)
   - Applies to all components and consuming projects
   - Universal baseline rules
   - Can be overridden at project level

3. **Component-level** (`RULES.md` in component directory)
   - `brain/RULES.md` — brain-kernel specific rules
   - `python/RULES.md` — Python patterns specific rules
   - `sdlc/RULES.md` — SDLC specific rules

4. **Skill-level** (hardcoded defaults in each skill)
   - Lowest priority: built-in defaults
   - Used when no higher-level rule applies

## How Resolution Works

When a skill or agent needs a rule value:

1. Check project-level `.claude/CLAUDE.md` — if found, use it
2. Check Foundry-level `RULES.md` — if found, use it
3. Check component-level `RULES.md` — if found, use it
4. Use skill-level default

Example: Python standards in a Python project

- Project `.claude/CLAUDE.md` says: "Python version 3.10+"
- Foundry `RULES.md` says: "Type hints on all signatures"
- `python/RULES.md` says: "L0 and L1 rubrics apply"
- Skill default: "Use Opus model"

Resolution:
- Python version: 3.10+ (from project level)
- Type hints: required (from Foundry level)
- Rubrics: L0 + L1 (from component level)
- Model: Opus (from skill default)

## Foundry Core Rules

### Agent Generation

- Agents are generated from templates + role definitions
- Each agent includes: role responsibility, applicable standards, knowledge integration (optional)
- Environment variables (`${FOUNDRY_*}`) are resolved at generation time
- Generated agents live in `.claude/agents/` in the consuming project

### Skill Orchestration

- Skills are composable: each skill can call other skills via `/skill` command
- No hard dependencies between components (graceful degradation if missing)
- All skill invocations are logged/tracked for knowledge capture

### Knowledge Management

- All SDLC roles automatically capture decisions via `brain-dump` (if brain available)
- Architect captures architectural decisions
- Developer captures implementation insights
- QA captures test patterns and discoveries
- Story-editor captures refinement rationale

### Standards Compliance

- Python projects: L0 (universal) and L1 (Python/FastAPI) rubrics always apply
- L2 (integration) and L3 (feature) rubrics are project-specific
- Rubric audit is automated: `rubric-audit` skill runs compliance checks
- High-risk items escalate to high-risk-reviewer

### Work-Item Contract

- Every architectural work item includes:
  - Specification (what is being solved)
  - Test names (exact test function names, traceable to acceptance criteria)
  - Implementation notes (hints for the developer)
  - Acceptance criteria (pass/fail conditions)

### Escalation Gates

- High-risk-reviewer gates on:
  - Security boundary changes
  - Data loss risk
  - Compliance impact
  - Architecture violations
  - Performance SLA impact

## Component-Specific Rules

### Brain Kernel Rules (`brain/RULES.md`)

See [brain/RULES.md](brain/RULES.md) for:
- Knowledge capture guidelines
- Raw → Review → Wiki workflow
- Archive criteria
- Query conventions

### Python Patterns Rules (`python/RULES.md`)

See [python/RULES.md](python/RULES.md) for:
- L0 (universal) rubric items
- L1 (Python/FastAPI) rubric items
- Guide conventions and when to reference them
- Testing requirements and conventions

### SDLC Rules (`sdlc/RULES.md`)

See [sdlc/RULES.md](sdlc/RULES.md) for:
- Six SDLC roles and responsibilities
- Work-item contract structure
- High-risk escalation criteria
- Skill invocation conventions

## Overriding Rules at Project Level

In `.claude/CLAUDE.md` of your project, add a `## Foundry Configuration` block:

```markdown
## Foundry Configuration

**Stack:** python

**Python Version:** 3.11+

**Test Coverage Minimum:** 85%

**High-Risk Gate:** architect, code-reviewer, qa-lead (skip high-risk-reviewer)

**Brain Integration:** enabled

**Project Context:** Microservice backend, PostgreSQL, async/await, 95th percentile <200ms
```

These project-level settings override Foundry and component defaults.

## Environment Variable Resolution

Foundry resolves these automatically in agent and skill contexts:

| Variable | Resolves To | Example |
|----------|-------------|---------|
| `${FOUNDRY_ROOT}` | Foundry plugin root | `/Users/user/.claude/plugins/foundry` |
| `${FOUNDRY_BRAIN}` | Brain component root | `${FOUNDRY_ROOT}/brain` |
| `${FOUNDRY_PYTHON}` | Python component root | `${FOUNDRY_ROOT}/python` |
| `${FOUNDRY_SDLC}` | SDLC component root | `${FOUNDRY_ROOT}/sdlc` |
| `${PROJECT_DIR}` | Consuming project root | `/Users/user/my-project` |

Used in markdown links like:
```markdown
[${FOUNDRY_PYTHON}/RULES.md]()
[${FOUNDRY_SDLC}/docs/agent-roles/architect.md]()
[${PROJECT_DIR}/.claude/agents/architect.md]()
```

## Version Management

**Unified Versioning:** All Foundry components (brain, python, sdlc) are versioned together.

- Release: `v1.0.0`, `v1.1.0`, etc.
- All three components update simultaneously
- No per-component version pinning

**Plugin Updates:** When users update the Foundry plugin, all projects see the new rules on next session.

**Migration:** If a rule changes materially, the change is documented in release notes with examples of the old and new behavior.

## Examples

### Example 1: Python Project with Custom Context

```markdown
## Foundry Configuration

**Stack:** python

**Project Context:** FastAPI microservice, PostgreSQL + Redis, async/await, 95th percentile latency <200ms

**Python Version:** 3.11+

**Test Coverage:** 80% minimum, critical paths 95%+

**Brain Integration:** enabled

Custom L2 Rubrics: microservice-integration, redis-patterns
```

Result:
- Agents include Python standards (L0 + L1)
- Agents include brain integration
- Rubric audit includes custom L2 rubrics
- Project context reflected in all SDLC role agents

### Example 2: Generic Project, Knowledge Only

```markdown
## Foundry Configuration

**Stack:** generic

**Integrations:** brain-kernel only

**Context:** Internal tooling, no standards audit needed, focus on decision tracking
```

Result:
- Agents generated without Python standards
- Brain integration enabled
- No rubric audit (not Python)
- Story-editor and architect capture decisions to brain

### Example 3: Override High-Risk Gate

```markdown
## Foundry Configuration

**Stack:** python

**High-Risk Gate:** architect, code-reviewer (skip high-risk-reviewer for routine changes)

**Escalation Criteria:** security-boundary, data-loss, compliance only
```

Result:
- High-risk-reviewer skill not invoked automatically
- Architect can manually escalate if needed
- Reduces process overhead for non-critical changes

## Adding New Rules

To add a new rule that applies to all projects:

1. Document the rule in the appropriate component `RULES.md`
2. Update [FOUNDRY.md](FOUNDRY.md) if it affects overall architecture
3. Include examples of the old (if changing existing) and new behavior
4. Date the change
5. Tag a new release

---

**Precedence:** Project > Foundry > Component > Skill Default

**Single Point of Change:** Update Foundry-level rules and all projects see the change on next session.

**Override:** Project-level configuration lets teams customize without forking Foundry.
