---
name: init-foundry
description: "Bootstrap Foundry into a project: pick SDLC roles, generate their agents, and optionally set up Python standards and a brain. Use when the user asks to initialize, set up, adopt, or add Foundry to a project."
argument-hint: [optional notes about the project]
author: Brinn Crowdus
---

# Initialize Foundry

One-time setup for a project. Interactive by default — ask, then act, then report exactly what
changed on disk.

Read [${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md) first for the precedence
chain and the ownership boundaries between components.

## 1. Detect what is available

Check each component directory before offering it. A missing one is skipped with a note, never an
error.

| Check | Enables |
|-------|---------|
| `${CLAUDE_PLUGIN_ROOT}/sdlc/` | Role agents |
| `${CLAUDE_PLUGIN_ROOT}/python/` | Python standards and gate config |
| `${CLAUDE_PLUGIN_ROOT}/brain/` | Knowledge capture |

Then read the project: is there a `CLAUDE.md`, a `.claude/agents/` directory, a `pyproject.toml`,
an existing brain? Use what you find to set the defaults you offer, and say what you inferred.

## 2. Ask

Use `AskUserQuestion`. Do not ask about a component that is not installed.

- **Roles** (multi-select): `architect`, `developer`, `code-reviewer`, `qa`, `story-editor`.
  Default to architect, developer, code-reviewer, qa.
- **Stack** (single): `python`, `generic`. Default to `python` when the project has a
  `pyproject.toml` or `requirements.txt`.
- **Brain** (single): set up knowledge capture, or not.
- **Project context** (free text): domain, constraints, testing approach. Skip if the user already
  supplied it in `$ARGUMENTS`.
- **Default agent model** (single): `opus` — the framework's recommendation, and the right default
  for judgement-heavy roles; `inherit` — every agent matches whatever model the session runs;
  `sonnet` — cheaper, reasonable for mechanical roles; or **decide per agent**, which records no
  default and makes `create-agent` ask each time. This is a default, not a lock: `create-agent`
  takes a model per agent, and any generated file can be edited afterwards.

## 3. Act, in this order

1. **Python standards**, if stack is `python` and the component exists — invoke `init-standards`.
   It owns gate config and the rubric directories; do not vendor those yourself.
2. **Brain**, if requested and the component exists — invoke `init-brain`. It owns the folders,
   the gitignore line, and the `CLAUDE.md` brain-root declaration; do not create `raw/`, `wiki/`,
   or `archive/` by hand.
3. **Agents** — invoke `create-agent` once per selected role, passing the stack, the brain choice,
   the project context, and the default model where one was chosen. Where the user chose *decide
   per agent*, pass nothing and let `create-agent` ask.
4. **Project configuration** — merge the block below into the project's `CLAUDE.md`. Merge; never
   overwrite a file that already has content.
5. **Tracker** — mention `/init-tracker` in the report if the project uses a GitHub Project board.
   Do not invoke it: it writes to a live board and is the user's call.

## 4. The configuration block

```markdown
## Foundry Configuration

This project uses Foundry for agentic SDLC.

**Stack:** <stack>

**Agents:** <roles generated>

**Integrations:** <brain and/or python-standards, or none>

**Project context:** <context>

**Default agent model:** <model, or "per agent" where the user chose to decide each time>

Precedence: this file outranks Foundry's own rules. See `RULES.md` in the plugin for how the
brain, python, and sdlc components arbitrate between themselves.

Generated agents are in `.claude/agents/`. Each has its role skill preloaded and the `Skill` tool
denied, so an agent follows its own role and cannot reach for another.

The model on each agent is a project decision and can be edited in the file. Code Review's
independence comes from running in a **separate context**, not from a different model — two agents
on the same model in separate contexts are independent; two on different models in one context are
not.

To regenerate an agent or add a role: `/create-agent <role> <stack>`
```

## 5. Report

State plainly:

- every file created or modified, by path
- every component skipped, and why
- what to run next

Do not report success for a step that did not run. If `init-standards` or `init-brain` was
unavailable, say so rather than describing what it would have done.

## Notes

- Skills take a single free-form argument string. There are no `--flags`.
- Running this again is safe: it re-asks, and `create-agent` prompts before overwriting an
  existing agent.
- This skill does not copy SDLC documentation into the project. The docs live in the plugin and
  are reached through `${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/`. A project that genuinely needs its
  own pinned copy should follow
  [${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/mount-contract.md](${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/mount-contract.md).
