---
name: create-agent
author: Brinn Crowdus
---

# Create Agent

Generate a role-specific agent by composing SDLC roles, Python standards, and brain integration.

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `role` | enum | required | Agent role: `architect`, `developer`, `code-reviewer`, `qa-lead`, `story-editor`, `high-risk-reviewer` |
| `stack` | enum | `generic` | Project stack: `python`, `generic`, other |
| `include_brain` | bool | `false` | Integrate brain-kernel skills for knowledge capture |
| `include_python_standards` | bool | auto | Include Python standards (auto=true if stack=python) |
| `project_context` | string | "" | Domain, constraints, testing approach |

## How It Works

1. **Validate role** — must be one of the six SDLC roles
2. **Load role definition** — read `${FOUNDRY_SDLC}/docs/agent-roles/{role}.md`
3. **Load role skill** — read `${FOUNDRY_SDLC}/.claude/skills/{role}/SKILL.md`
4. **Build sections:**
   - Core: role definition + skill reference
   - If stack=python: Python standards section
   - If include_brain=true: brain integration section
   - If project_context: project-specific guidance
5. **Render template** — use `{role}-agent.md.jinja2`
6. **Write output** — `.claude/agents/{role}.md` in consuming project
7. **Report** — what was generated, where to find it, next steps

## Examples

**Architect for Python project with brain integration:**
```
/skill create-agent \
  --role architect \
  --stack python \
  --include-brain true \
  --project-context "FastAPI microservice, PostgreSQL backend, unit+integration tests required"
```

Output: `.claude/agents/architect.md` with Python standards + brain integration sections.

**Code reviewer for generic project:**
```
/skill create-agent --role code-reviewer --stack generic
```

Output: `.claude/agents/code-reviewer.md` with SDLC flow only.

**QA lead with custom context:**
```
/skill create-agent \
  --role qa-lead \
  --stack python \
  --project-context "Mobile backend, latency-sensitive, 99.5% uptime SLA"
```

Output: `.claude/agents/qa-lead.md` with Python standards + project context.

## Generated Agent Format

Each generated agent:
1. Includes front matter (name, description, model, tools)
2. References role documentation via `@${FOUNDRY_SDLC}/docs/agent-roles/{role}.md`
3. Includes role skill reference and how to invoke it
4. If Python: links to standards, which rubric layers apply
5. If brain: instructions for querying and capturing knowledge
6. If project_context: includes the context at the top for reference

## Graceful Degradation

If component is missing (e.g., `include-brain true` but brain-kernel not installed):
- Skill warns: "Brain Kernel component not found; skipping brain integration"
- Agent is still generated, brain sections omitted
- User sees clear message about what's missing

## Implementation Notes

- Templates use Jinja2 (standard template language)
- Substitution vars: `{{ role_name }}`, `{{ stack }}`, `{{ has_python }}`, `{{ has_brain }}`, `{{ project_context }}`
- All paths use environment variable resolution: `${FOUNDRY_ROOT}`, `${FOUNDRY_PYTHON}`, etc.
- Idempotent: running twice overwrites previous version (safe)
- No destructive operations: if agent already exists, prompt before overwriting
