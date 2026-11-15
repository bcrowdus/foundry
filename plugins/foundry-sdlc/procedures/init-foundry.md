# Initialize Foundry

One-time setup for a project. Interactive by default — ask, then act, then report exactly what
changed on disk.

Read [PRECEDENCE.md](../PRECEDENCE.md) first for the
precedence chain and the ownership boundaries between the three plugins.

Read [RULES.md](../RULES.md), then `SDLC-RULES.md` where it exists — at the project root, unless the
project's `CLAUDE.md` names another place: the project's own rules, added to the framework's. Where
it changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the report says so (*Locked rules* in [RULES.md](../RULES.md)).

## 1. Detect what is available

Foundry is three plugins that install separately, and this skill ships in only one of them. Offer a
section only where the plugin that performs it is present. A missing plugin is skipped with a note,
never an error.

**Detect a sibling plugin by whether its skills are available to you in this session** — not by a
filesystem path. `${CLAUDE_PLUGIN_ROOT}` resolves to `foundry-sdlc`'s own install directory, so a
sibling's files are never visible from here whatever the user has installed.

| Available skill | Enables | Install |
|---|---|---|
| *(this plugin)* | Role agents, tracker mapping | — |
| `foundry-python:init-standards` | Python standards and gate config | The `foundry-python` plugin, from the `foundry-marketplace` marketplace |
| `foundry-brain:init-brain` | Knowledge capture | The `foundry-brain` plugin, from the `foundry-marketplace` marketplace |

Where one is absent, name it and say how to install it in the runtime in use, rather than silently dropping the option.
The user may well want it; they just do not have it yet.

Then read the project: is there a `CLAUDE.md`, a `.claude/agents/` directory, a `pyproject.toml`,
an existing brain? Use what you find to set the defaults you offer, and say what you inferred.

## 2. Ask

Ask the user. Do not ask about a component that is not installed.

- **Roles** (multi-select): `architect`, `developer`, `code-reviewer`, `qa`, `story-editor`.
  Default to architect, developer, code-reviewer, qa.
- **Stack** (single): `python`, `generic`. Default to `python` when the project has a
  `pyproject.toml` or `requirements.txt`.
- **Brain** (single): set up knowledge capture, or not.
- **Project context** (free text): domain, constraints, testing approach. Skip if the user already
  supplied it in the text the request came with.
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
5. **Tracker** — mention the `init-tracker` procedure in the report if the project uses a GitHub Project board.
   Do not invoke it: it writes to a live board and is the user's call.
6. **The project's own rules** — offer `SDLC-RULES.md` at the project root: say that it holds
   rules added to the plugin's `RULES.md`, or that replace one, and offer to write it from
   [templates/SDLC-RULES.md](../templates/SDLC-RULES.md). Write it only on a yes, with only the
   rules the user gives; never invent one.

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
  are reached through the plugin's `docs/sdlc/`. A project that genuinely needs its
  own pinned copy should follow
  [docs/sdlc/mount-contract.md](../docs/sdlc/mount-contract.md).
