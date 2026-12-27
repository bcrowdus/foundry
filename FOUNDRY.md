# How Foundry fits together

Foundry is four plugins published from one repository:

| Plugin | What it does |
|---|---|
| `foundry-brain` | Captures a project's knowledge and answers questions from it |
| `foundry-python` | Python standards and Pass/Fail rubrics |
| `foundry-productivity` | Plain words and session handoff |
| `foundry-flow` | The change pipeline |

This file explains how they connect and why. It is for people who maintain Foundry. No installed
plugin can read it, so anything a skill needs lives inside that skill's own plugin.

To set up a project, see [Getting started](docs/getting-started.md). For who owns what, and who wins
when two rules disagree, see [shared/PRECEDENCE.md](shared/PRECEDENCE.md). The reasons behind the
larger choices are recorded in [docs/adr/](docs/adr/).

## Why separate plugins out of one repository

One repository means a shared idea changes in one place, and one set of checks covers everything.
Separate plugins mean a project installs only what it wants, and each plugin has its own version.

The cost is that each command starts with its plugin's name, such as
`/foundry-brain:query-brain`. Renaming a plugin renames all its commands.

## What an installed plugin can reach

A plugin installs as a copy of its own folder and nothing else:

```
~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/
```

The other plugins and the files at the top of the repository are not there. A path that points at
them fails **silently**: the skill carries on as though it had read the file.

Foundry uses two variables that Claude Code fills in:

- `${CLAUDE_PLUGIN_ROOT}` is the folder of the plugin whose skill is running.
- `${CLAUDE_PROJECT_DIR}` is the project that is using the plugin.

Claude Code fills them in inside a plugin's own skills and agent files, and in its hook and server
settings. It does **not** fill them in inside a project's own `.claude/agents/` files.
[AGENTS.md](AGENTS.md) says which files may use them.
`scripts/validate_repo.py` rejects a `${CLAUDE_PLUGIN_ROOT}` path that does not exist in the plugin
that wrote it.

So plugins connect in only two ways, and neither is a file path:

| Need | How it is met |
|---|---|
| Two plugins need the same document or script | Each gets an identical copy (see below) |
| A plugin wants to know whether another is in use | It reads the project's `CLAUDE.md` for that plugin's block, such as `<brain-root>` or `## Writing` |

A plugin may be missing. A procedure then says so and carries on. No plugin depends on another, and
plugins refer to each other only by skill name.

## Procedures, extension files and shared copies

Every plugin follows the same three patterns.

**A skill's steps live in a procedure.** Each plugin has a `procedures/` folder, and a
`PROCEDURES.md` that says when to use each one. A `SKILL.md` or agent file holds only its settings
and one line pointing at the procedure. Procedures name actions, not Claude Code tools, so another
agent tool can follow them.

**A project adds its own rules in its own file.** Each plugin reads one file that the project owns,
such as `FLOW-RULES.md`, after the plugin's `RULES.md`. The project's file wins, except over a few
**locked** rules, which a project may only make stricter.
[PRECEDENCE.md](shared/PRECEDENCE.md) has the full rules.

**A shared file is copied into each plugin that needs it.** Edit only the source in `shared/`, then
copy it again. `scripts/validate_repo.py` fails when a copy is missing or differs by a single byte.

| Source in `shared/` | Copied into |
|---|---|
| `PRECEDENCE.md` | every plugin |
| `tools/glossary_terms.py` | `foundry-productivity`, `foundry-flow` |
| `procedures/in-laymans-terms.md` | `foundry-productivity`, `foundry-flow` |

Each plugin also carries a copy of the [LICENSE](LICENSE) file from the top of the repository, so an
installed plugin keeps the notice. The same script checks those copies.

## How Claude Code finds everything

| File | What it does |
|---|---|
| `.claude-plugin/marketplace.json` | Claude Code reads this. It lists the four plugins by their folder, and its `renames` map moves an old plugin name to a new one, or marks it removed |
| `plugins/<plugin>/.claude-plugin/plugin.json` | Gives the plugin's name and version, and where its skills and agents are |
| `.claude-plugin/manifest.json` | A list for maintainers. Claude Code does not read it |

Three things to know when you edit a `plugin.json`:

- Its `name` is the command prefix, and it must match the folder name.
- `skills` takes folders. `agents` takes file paths, and a folder there fails validation.
- Paths start at the plugin's folder, not at the repository's.

## Adding to Foundry

- **A skill:** write the procedure in the plugin's `procedures/`, list it in `PROCEDURES.md`, and
  add `skills/<name>/SKILL.md` with its settings and the pointer line. Then update the plugin's
  `README.md` and `.claude-plugin/manifest.json`.
- **A Python rubric:** add `plugins/foundry-python/rubrics/L2-<name>.md`, and link it from that
  plugin's [RULES.md](plugins/foundry-python/RULES.md).

Before you push, follow *Before pushing* in [AGENTS.md](AGENTS.md). To publish a change, follow
[Releasing](docs/releasing.md).

## Verified mechanics

Some of this design rests on how Claude Code behaves. Those facts were tested, not assumed. See
[Verified Claude Code mechanics](docs/claude-code-mechanics.md). It gives the date and the Claude
Code version where those were recorded.
