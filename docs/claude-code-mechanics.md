# Verified Claude Code mechanics

This file records how Claude Code behaved when tested. It came from `foundry-sdlc`, which has been
removed. No plugin reads it. The test transcripts and method are in git history, as
`docs/smoke-test-results.md`.

**Rephrase a row only with a new measurement.**

Measured 2026-08-16 against Claude Code 2.1.224, loaded with `--plugin-dir`. Until that date three
of these rows were asserted and never tested; one of them was wrong.

| Mechanic | Status |
|---|---|
| `skills:` frontmatter preloads the skill's full body into the agent | **Verified** |
| `disallowedTools: Skill` removes the Skill tool from the agent's schema | **Verified** — absent, not merely discouraged |
| Both survive a Workflow spawn via `agentType: '<role>'` | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside preloaded skill content | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside a generated `.claude/agents/*.md` | **False** — it does not |
| A `Grep` or `Glob` tool exists | **False** — 2.1.224 has neither, in any session |

## Agents and skills

The first two rows together keep an agent to the skills it is given: the listed skill is loaded at
startup, and the agent has no tool to call another. The third row says this holds when the agent is
started by a Workflow with `agentType`.

## The plugin-root variable

`${CLAUDE_PLUGIN_ROOT}` is expanded in a plugin's own skills and agent files. It is **not** expanded
in a project's own files: inside a project's `.claude/agents/*.md` file it stays a literal string, so an import or path written with it
finds nothing, without an error.

It is also **empty in a shell command**: `echo "[${CLAUDE_PLUGIN_ROOT}]"` prints `[]` in a Bash
session. A skill's text may name the variable; a shell block may not contain it.

Claude Code's
[plugins reference](https://code.claude.com/docs/en/plugins-reference.md) (read 2026-12-27) also
lists hook commands, monitor commands, and MCP and LSP server settings as places where it expands.

## Installed plugins and plugin.json

These were first written down on the dates shown. The Claude Code version was not recorded for them.

- An installed plugin is a copy of its own folder, checked against the install cache. No other
  plugin and no file from the top of the repository is there (2026-09-12).
- `${CLAUDE_PLUGIN_ROOT}` is not expanded inside a tool argument. A read of
  `"${CLAUDE_PLUGIN_ROOT}/RULES.md"` looks for a folder with that literal name (2026-08-17).
- In `plugin.json`, `skills` takes folders and `agents` takes file paths. A folder in `agents` fails
  `claude plugin validate --strict` (2026-08-16).
- `skills` adds to the default `skills/` scan. `agents` replaces the default (2026-08-16; the plugins
  reference says the same).
- A plugin's agent loads under the plugin's name, such as `foundry:python-auditor` under 1.x (2026-08-17).

## Reporting gaps that are not failures

Measured against an installed copy on 2026-08-17, rather than `--plugin-dir`: path expansion in
preloaded skill content still holds, resolving to the version-stamped install directory.

An agent declared by explicit file path loads and is spawnable, but `claude plugin details` reports
`Agents (0)` for it. That is a reporting gap in the CLI, not a load failure — confirmed by spawning
the agent.

## Still unmeasured, recorded rather than assumed

- **`disable-model-invocation: true` cannot be preloaded.** Not tested.
- **Whether `Grep`/`Glob` exist in other builds.** Measured only on 2.1.224. If a later build
  reintroduces them, the rows change with a new measurement; nothing depends on their absence.

## Change log

| Date | Change |
|---|---|
| 2026-12-27 | `FOUNDRY.md` was shortened. The facts about installed plugins and `plugin.json` moved here from it, and the link back for the test method was replaced. No row changed. |
| 2026-12-27 | Moved from `plugins/foundry-sdlc/MECHANICS.md` to `docs/` when `foundry-sdlc` was removed. The sections on generated role agents were cut to what holds for any agent. |
| 2026-09-12 | Created when Foundry split into three plugins. These rows previously lived only in the repository root's `FOUNDRY.md`, which `create-agent` read through `${CLAUDE_PLUGIN_ROOT}/FOUNDRY.md` — a path that resolved while Foundry was one plugin and resolves to nothing now that each plugin installs in isolation. The full `FOUNDRY.md` was deliberately not copied: its value is that its claims are dated and measured, and three shipped copies would be three things able to drift. |
