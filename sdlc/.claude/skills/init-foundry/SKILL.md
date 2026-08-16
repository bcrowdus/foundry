---
name: init-foundry
author: Brinn Crowdus
---

# Initialize Foundry

One-time bootstrap for a new project or upgrade existing project to Foundry.

## What It Does

1. **Copy SDLC documentation** to `.claude/sdlc/` in the project
2. **Merge CLAUDE.md** configuration block that declares Foundry location
3. **Ask about setup** (which roles, stack, integrations)
4. **Generate agents** for selected roles
5. **Set up brain** (if requested) with `brain/raw/`, `brain/wiki/`, `brain/archive/`
6. **Report** what was created and next steps

## Parameters

None required; the skill is interactive.

## Example Session

```
/skill init-foundry

✓ Foundry plugin found at ~/.claude/plugins/foundry

Which agent roles do you want? (select all that apply)
  ☐ architect
  ☐ developer
  ☐ code-reviewer
  ☐ qa-lead
  ☐ story-editor
  ☐ high-risk-reviewer

> [selected: architect, developer, code-reviewer, qa-lead]

What's your primary stack?
  ○ generic
  ○ python
  ○ other

> python

Integrate brain-kernel for knowledge management?
  ○ yes
  ○ no

> yes

Project context (domain, constraints, testing approach):
> Microservice backend, PostgreSQL, async/await, 95th percentile latency <200ms

✓ Copying SDLC docs to .claude/sdlc/
✓ Generating architect agent with Python standards + brain integration
✓ Generating developer agent with Python standards + brain integration
✓ Generating code-reviewer agent with Python standards
✓ Generating qa-lead agent with Python standards + brain integration
✓ Setting up brain directories: brain/{raw,wiki,archive}/
✓ Merging configuration into .claude/CLAUDE.md

Next steps:
1. Review generated agents in .claude/agents/
2. Customize project context if needed: edit .claude/CLAUDE.md
3. Start with story-editor: /skill story-editor --backlog "your-tracker"
4. Or jump to architect: /skill architect --issue-id ITEM-1

Created:
  .claude/agents/architect.md
  .claude/agents/developer.md
  .claude/agents/code-reviewer.md
  .claude/agents/qa-lead.md
  .claude/sdlc/docs/...
  brain/raw/
  brain/wiki/
  brain/archive/

Updated:
  .claude/CLAUDE.md (added Foundry config block)
```

## Implementation

1. Check if Foundry is installed (by looking for manifest.json)
2. Prompt for role selection (checkboxes for architect, developer, code-reviewer, qa-lead, story-editor, high-risk-reviewer)
3. Prompt for stack (radio: generic, python)
4. Prompt for brain integration (yes/no)
5. Prompt for project context (free text)
6. For each selected role: call `create-agent` with parameters
7. If brain=yes: create directories and run `init-brain` skill
8. If stack=python: call `init-standards` from python component (if available)
9. Merge CLAUDE.md config block (see template below)
10. Report what was done

## CLAUDE.md Config Block

Added to `.claude/CLAUDE.md` by init-foundry:

```markdown
## Foundry Configuration

This project uses Foundry for agentic SDLC.

**Foundry Location:** ~/.claude/plugins/foundry

**Stack:** python

**Agents:** architect, developer, code-reviewer, qa-lead, story-editor (custom), high-risk-reviewer

**Integrations:** brain-kernel, python-standards

**Context:** {{ project_context }}

See `.claude/agents/` for generated agents.

To regenerate an agent or add a new role:
```
/skill create-agent --role {role} --stack python --include-brain true
```

To add new findings to brain:
```
/skill brain-dump --decision "..."
```
```

This block lets users and future sessions know:
- Project uses Foundry
- Which agents are available
- How to regenerate or extend
