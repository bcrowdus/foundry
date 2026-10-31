# Verified Claude Code mechanics — foundry-brain

Measured behavior that this plugin's skills depend on. Every row was tested, not assumed, and
carries the date and build it was measured against. The repository's `FOUNDRY.md` holds the full
record across all three plugins and the method behind it; this file carries only the rows
`foundry-brain`'s own skills cite, because a plugin cannot read the repository root.

**Rephrase a row only with a new measurement.** A claim here is load-bearing: `query-brain` chooses
which tool to search with based on the row below.

| Mechanic | Status | Measured |
|---|---|---|
| A `Grep` or `Glob` tool exists | **False** — Claude Code 2.1.224 has neither, in any session | 2026-08-16 |
| `${CLAUDE_PLUGIN_ROOT}` expands inside preloaded skill content | **Verified** | 2026-08-16, re-confirmed 2026-08-17 against an installed copy |

## What the first row means for a skill

Search with `Bash` — `rg -i '<pattern>' <dir>/`, or `grep -ri` where ripgrep is unavailable. Do not
reach for a `Grep` or `Glob` tool: it is absent from the schema, not merely discouraged, and a role
agent's tools are narrowed further by its own frontmatter.

Measured only on 2.1.224. If a later build reintroduces them, this row changes with a new
measurement and the skills can use them; nothing depends on their staying absent.

## What the second row means for a skill

A `${CLAUDE_PLUGIN_ROOT}` path written in a skill's instructions arrives with the path already
resolved, so `Read` on it succeeds. Re-measured 2026-08-17 against a plugin installed from GitHub
rather than loaded with `--plugin-dir`: expansion still holds, resolving to the version-stamped
install directory. That the path is version-stamped is only a problem for anything that hardcodes
it, which is why nothing does.

Two limits on that row, both of which this plugin observes:

- **It does not expand in a generated `.claude/agents/*.md` file.** That is the agent loader, not
  the skill loader. `foundry-brain` generates no agents, so nothing here is exposed to it.
- **It is empty in a shell command.** `echo "[${CLAUDE_PLUGIN_ROOT}]"` prints `[]` in a Bash
  session, so a command built from it runs against a path starting `/`. A skill's instructions may
  name the variable freely; a shell fence may not contain it.

## Change log

| Date | Change |
|---|---|
| 2026-09-12 | Created when Foundry split into three plugins. These rows previously lived only in the repository root's `FOUNDRY.md`, which `query-brain` read through `${CLAUDE_PLUGIN_ROOT}/FOUNDRY.md` — a path that resolved while Foundry was one plugin and resolves to nothing now that each plugin installs in isolation. The full `FOUNDRY.md` was deliberately not copied: its value is that its claims are dated and measured, and three shipped copies would be three things able to drift. |
