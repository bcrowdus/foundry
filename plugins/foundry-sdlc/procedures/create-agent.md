# Create Agent

Write one `.claude/agents/<role>.md` into the current project by filling in a role template.

Read [RULES.md](../RULES.md), then `SDLC-RULES.md` where it exists — at the project root, unless the
project's `CLAUDE.md` names another place: the project's own rules, added to the framework's. Where
it changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the report says so (*Locked rules* in [RULES.md](../RULES.md)).

**Render with the packaged renderer, not by hand.**
[skills/create-agent/scripts/render_agent.py](../skills/create-agent/scripts/render_agent.py) is standard-library Python that substitutes
`{{ var }}` and resolves `{% if %}` / `{% else %}` / `{% endif %}` deterministically. Rendering by
hand produces a slightly different agent on each run and in each project, which is the opposite of
what a standards framework is for.

```bash
python3 "<plugin-root>/skills/create-agent/scripts/render_agent.py" \
  "<plugin-root>/skills/create-agent/templates/<role>-agent.md.jinja2" \
  --json '{"role_name":"...","role_display_name":"...","has_python_standards":true,
           "has_brain_integration":false,"project_context":"...","model":"opus"}'
```

**Substitute the real absolute path yourself; the shell will not.** `<plugin-root>` is the folder
that holds this file's `procedures/` folder. Take it from the absolute path you read this file
from. Under Claude Code, `CLAUDE_PLUGIN_ROOT` is an environment variable *only inside the skill
loader* — it is empty in a Bash session, verified directly (`echo "[${CLAUDE_PLUGIN_ROOT}]"` prints
`[]`). Passing it in a command therefore yields `/skills/...`, which does not exist. The skill that
pointed you here named this file by its resolved path, which the loader has already expanded for
you; write that root into the command.

**Before running, check the command you built.** If it still contains the literal text
`CLAUDE_PLUGIN_ROOT`, the loader did not expand that occurrence — do not run it, and use the
by-hand fallback instead, saying so.

It fails loudly on an undefined variable, an unknown directive, or an unbalanced block rather than
emitting a half-rendered agent. **Where `python3` is unavailable**, fall back to rendering the text
yourself by the rules in step 4 and say in your report that you did — the output is then unverified
against the renderer.

## Inputs

The text the request came with is free-form. Read what the user gave and ask the user to fill the
gaps — do not guess a role.

| Input | Values | Default |
|-------|--------|---------|
| role | `architect`, `developer`, `code-reviewer`, `qa`, `story-editor` | required |
| stack | `python`, `generic` | `generic` |
| brain | yes / no | no |
| project context | free text: domain, constraints, testing approach | empty |
| model | `inherit`, `opus`, `sonnet`, `haiku`, a full model ID, or none | the project default, else ask |

`has_python_standards` is true when stack is `python`. `has_brain_integration` is true when the
user asked for brain integration **and** the project declares a brain — see step 2 for what that
means and why it is not a filesystem check.

## Procedure

1. **Resolve the role.** Reject anything outside the five. If the user named `high-risk-reviewer`,
   say it was retired: High-risk work goes through `code-reviewer` at greater depth, and anything
   needing a product decision routes to Product Owner Review. See
   [RULES.md](../RULES.md) section 3.

2. **Check the sibling plugins by the project's declaration, not by a path.** Read the consuming
   project's `CLAUDE.md` before promising either section:

   | Section | Render it when `CLAUDE.md` has |
   |---|---|
   | Brain integration | a `<brain-root>` declaration, in its `## Brain` block |
   | Python standards | a `## Python Standards` block |

   An absent declaration is a **warning and a skipped section, never an error** — say which section
   you skipped and what the project would need to declare to get it.

   **Never test for a sibling plugin's directory.** `${CLAUDE_PLUGIN_ROOT}` resolves to *this*
   plugin's install directory, so `foundry-brain`'s and `foundry-python`'s files are not visible from
   here and a path test finds nothing however they are installed. It also asks the wrong question: a
   path proves a plugin is installed, while the declaration proves this project actually uses it. A
   project can have `foundry-brain` installed and no brain ever initialized, and an agent wired to
   `query-brain` against a brain that does not exist is worse than one with no brain section.

3. **Read the template** at
   `skills/create-agent/templates/<role>-agent.md.jinja2`, under the plugin root.
   `qa` uses `qa-agent.md.jinja2`.

4. **Resolve the model before rendering.** In this order, stopping at the first that applies:

   1. A model named in the text the request came with.
   2. `Default agent model:` in the project's `## Foundry` block, written by `init-foundry`.
   3. Ask the user, offering: **the project default** (only where one is recorded),
      **`inherit`** — match whatever model the session is running, **`opus`** — the framework's
      recommendation for judgement-heavy roles, and **`sonnet`** — cheaper for mechanical roles.

   **An omitted `model:` line is not the same as `inherit`.** Claude Code 2.1.224 documents
   `inherit` as an explicit value meaning "match the parent conversation"; with no line at all the
   model comes from the subagent-model setting (`CLAUDE_CODE_SUBAGENT_MODEL`), which is a different
   thing. Write `model: inherit` when inheritance is what the project wants, and pass an empty
   `model` only when the project deliberately wants the line absent.

   **A model is not independence.** Code Review's independence comes from running in a context
   separate from Development. Two agents on the same model in separate contexts are independent;
   two agents on different models in one context are not.

5. **Render it** by passing these variables to the renderer:
   - `role_name` → the role slug, e.g. `code-reviewer`
   - `role_display_name` → title case, e.g. `Code Reviewer`
   - `project_context` → the context text, verbatim
   - `has_python_standards`, `has_brain_integration` → booleans from the inputs table
   - `model` → the resolved value, or `""` to omit the line entirely

   Rendering by hand is the fallback only. If you do, keep the body of each `{% if %}` block whose
   condition is true, delete the block and its markers otherwise, and render the `skills:` list to
   plain YAML. A leftover `{% ... %}` marker in a generated agent is a bug.

6. **Do not alter the frontmatter contract.** Every generated agent keeps `disallowedTools: Skill`
   and its `skills:` list. That is what stops an agent reaching for skills outside its role: its
   own role skill is preloaded into its context at startup, and the `Skill` tool is denied. Do not
   add `Skill` to `tools:`. Both halves are verified behavior — see
   [MECHANICS.md](../MECHANICS.md).

7. **Never write a Foundry file path into a generated agent.** `${CLAUDE_PLUGIN_ROOT}` is expanded
   by the skill loader, not by the agent loader — inside a project's `.claude/agents/` file it stays
   a literal string, so an `@`-import silently imports nothing and a path in the prose is unusable
   by the agent's own Read tool. This was measured, not assumed. The templates already handle it:
   the role card is inlined, and everything else the agent needs comes through its preloaded skills,
   whose text does carry resolved absolute paths. If you find yourself adding a path, you are
   reintroducing the bug.

8. **Write** to `.claude/agents/<role>.md` in the project. If the file exists, show what differs
   and ask before overwriting.

   A **headless session cannot write into `.claude/`** — no permission mode or allow rule covers it.
   Run this skill in an interactive session. If you are headless, render to a path outside `.claude/`
   and tell the user to move it; say plainly that this is what you did.

9. **Report** the path written, which optional sections were included, and which were skipped for
   a missing component.

## Examples

```
/create-agent architect
/create-agent code-reviewer python
/create-agent qa python "FastAPI service, PostgreSQL, 95th percentile under 200ms"
```

Arguments are positional and loose — ask rather than infer when the role is unclear.

## Adding a role

1. Write the role card at `docs/sdlc/agent-roles/<role>.md`
2. Write the procedure at `procedures/<role>.md`, list it in [PROCEDURES.md](../PROCEDURES.md), and
   write the skill at `skills/<role>/SKILL.md` as a pointer to it
3. Write the template at `templates/<role>-agent.md.jinja2`, carrying `disallowedTools: Skill`,
   a `skills:` list, and the role card's text inlined under `## Role` — the card cannot be reached
   by path from a generated agent, so the template carries a copy

**Maintenance duty that creates:** the role card and the template's `## Role` section are the same
text in two places. When you change a card, change its template in the same edit. The card remains
the source of truth — it is the tool-agnostic artifact another runtime would consume; the template
holds a copy because Claude Code cannot resolve the path to it.
4. Register it in `.claude-plugin/manifest.json` and in
   [RULES.md](../RULES.md) section 1
