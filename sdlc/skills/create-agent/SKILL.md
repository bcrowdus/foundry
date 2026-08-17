---
name: create-agent
description: Generate a role-specific SDLC agent for the current project by composing a role definition, optional Python standards, and optional brain integration. Use when the user asks to create, generate, or regenerate an agent for a role such as architect, developer, code-reviewer, qa, or story-editor.
argument-hint: [role] [stack] [notes]
author: Brinn Crowdus
---

# Create Agent

Write one `.claude/agents/<role>.md` into the current project by filling in a role template.

You render the template yourself — there is no Jinja2 engine. The `.jinja2` files use Jinja syntax
because it is familiar, but you substitute `{{ var }}` and resolve `{% if %}` / `{% endif %}`
blocks by reading and writing text.

## Inputs

`$ARGUMENTS` is free-form. Read what the user gave and fill the gaps with `AskUserQuestion` — do
not guess a role.

| Input | Values | Default |
|-------|--------|---------|
| role | `architect`, `developer`, `code-reviewer`, `qa`, `story-editor` | required |
| stack | `python`, `generic` | `generic` |
| brain | yes / no | no |
| project context | free text: domain, constraints, testing approach | empty |

`has_python_standards` is true when stack is `python`. `has_brain_integration` is true when the
user asked for brain integration **and** `${CLAUDE_PLUGIN_ROOT}/brain/` exists.

## Procedure

1. **Resolve the role.** Reject anything outside the five. If the user named `high-risk-reviewer`,
   say it was retired: High-risk work goes through `code-reviewer` at greater depth, and anything
   needing a product decision routes to Product Owner Review. See
   [${CLAUDE_PLUGIN_ROOT}/sdlc/RULES.md](${CLAUDE_PLUGIN_ROOT}/sdlc/RULES.md) section 3.

2. **Check components.** Confirm `${CLAUDE_PLUGIN_ROOT}/python/` and
   `${CLAUDE_PLUGIN_ROOT}/brain/` before promising either section. A missing component is a
   warning and a skipped section, never an error.

3. **Read the template** at
   `${CLAUDE_PLUGIN_ROOT}/sdlc/skills/create-agent/templates/<role>-agent.md.jinja2`.
   `qa` uses `qa-agent.md.jinja2`.

4. **Render it.**
   - `{{ role_name }}` → the role slug, e.g. `code-reviewer`
   - `{{ role_display_name }}` → title case, e.g. `Code Reviewer`
   - `{{ project_context }}` → the context text, verbatim
   - Keep the body of each `{% if %}` block whose condition is true; delete the block and its
     markers otherwise. Delete every `{% ... %}` marker from the output — a leftover marker in a
     generated agent is a bug.
   - The frontmatter `skills:` list is inside conditionals too. Render it to a plain YAML list.

5. **Do not alter the frontmatter contract.** Every generated agent keeps `disallowedTools: Skill`
   and its `skills:` list. That is what stops an agent reaching for skills outside its role: its
   own role skill is preloaded into its context at startup, and the `Skill` tool is denied. Do not
   add `Skill` to `tools:`. Both halves are verified behavior — see
   [${CLAUDE_PLUGIN_ROOT}/FOUNDRY.md](${CLAUDE_PLUGIN_ROOT}/FOUNDRY.md), "Verified mechanics".

6. **Never write a Foundry file path into a generated agent.** `${CLAUDE_PLUGIN_ROOT}` is expanded
   by the skill loader, not by the agent loader — inside a project's `.claude/agents/` file it stays
   a literal string, so an `@`-import silently imports nothing and a path in the prose is unusable
   by the agent's own Read tool. This was measured, not assumed. The templates already handle it:
   the role card is inlined, and everything else the agent needs comes through its preloaded skills,
   whose text does carry resolved absolute paths. If you find yourself adding a path, you are
   reintroducing the bug.

7. **Write** to `.claude/agents/<role>.md` in the project. If the file exists, show what differs
   and ask before overwriting.

   A **headless session cannot write into `.claude/`** — no permission mode or allow rule covers it.
   Run this skill in an interactive session. If you are headless, render to a path outside `.claude/`
   and tell the user to move it; say plainly that this is what you did.

8. **Report** the path written, which optional sections were included, and which were skipped for
   a missing component.

## Examples

```
/create-agent architect
/create-agent code-reviewer python
/create-agent qa python "FastAPI service, PostgreSQL, 95th percentile under 200ms"
```

Arguments are positional and loose — ask rather than infer when the role is unclear.

## Adding a role

1. Write the role card at `${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/agent-roles/<role>.md`
2. Write the skill at `${CLAUDE_PLUGIN_ROOT}/sdlc/skills/<role>/SKILL.md`
3. Write the template at `templates/<role>-agent.md.jinja2`, carrying `disallowedTools: Skill`,
   a `skills:` list, and the role card's text inlined under `## Role` — the card cannot be reached
   by path from a generated agent, so the template carries a copy

**Maintenance duty that creates:** the role card and the template's `## Role` section are the same
text in two places. When you change a card, change its template in the same edit. The card remains
the source of truth — it is the tool-agnostic artifact another runtime would consume; the template
holds a copy because Claude Code cannot resolve the path to it.
4. Register it in `.claude-plugin/manifest.json` and in
   [${CLAUDE_PLUGIN_ROOT}/sdlc/RULES.md](${CLAUDE_PLUGIN_ROOT}/sdlc/RULES.md) section 1
