# Verified Claude Code mechanics — foundry-sdlc

Measured behavior that this plugin's skills depend on. Every row was tested, not assumed, and
carries the date and build it was measured against. The repository's `FOUNDRY.md` holds the full
record across all three plugins and the method behind it; this file carries only the rows
`foundry-sdlc`'s own skills cite, because a plugin cannot read the repository root.

**Rephrase a row only with a new measurement.** These rows are load-bearing: `create-agent` writes
a frontmatter contract that is only sound if they hold.

Measured 2026-08-16 against Claude Code 2.1.224, loaded with `--plugin-dir`. Until that date the
three rows marked below were asserted and never tested; one of them was wrong.

| Mechanic | Status |
|---|---|
| `skills:` frontmatter preloads the skill's full body into the agent | **Verified** |
| `disallowedTools: Skill` removes the Skill tool from the agent's schema | **Verified** — absent, not merely discouraged |
| Both survive a Workflow spawn via `agentType: '<role>'` | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside preloaded skill content | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside a generated `.claude/agents/*.md` | **False** — it does not |
| A `Grep` or `Glob` tool exists | **False** — 2.1.224 has neither, in any session |

## What the frontmatter contract rests on

The first two rows are why every generated agent keeps `disallowedTools: Skill` alongside its
`skills:` list. The role skill is preloaded into the agent's context at startup, and the `Skill`
tool is then absent from its schema — so the agent cannot reach for a skill outside its role. Both
halves are required: preloading without the denial leaves the agent free to call anything, and
denial without preloading leaves it without its own role.

The third row means the contract is not an artifact of how the agent was started. It holds when the
agent is spawned through a Workflow with `agentType`.

## The row that bites

`${CLAUDE_PLUGIN_ROOT}` is expanded by the **skill** loader, not the **agent** loader. Inside a
project's `.claude/agents/*.md` file it stays a literal string: an `@${CLAUDE_PLUGIN_ROOT}/…` import
pulls in nothing, and any such path in the agent's prose is unusable by the agent's own `Read` tool.
Role agents generated before this was found ran **without their role card**, silently.

The remedy, which the templates already implement: a generated agent carries no plugin paths at all.
What an agent must reach, it reaches through a preloaded skill; the one thing no skill carries — the
role card — is inlined at generation time.

A related limit on the same variable: it is **empty in a shell command**. `echo
"[${CLAUDE_PLUGIN_ROOT}]"` prints `[]` in a Bash session. Skill prose may name the variable freely;
a shell fence may not contain it.

## Reporting gaps that are not failures

Measured against an installed copy on 2026-08-17, rather than `--plugin-dir`: path expansion in
preloaded skill content still holds, resolving to the version-stamped install directory.

An agent declared by explicit file path loads and is spawnable, but `claude plugin details` reports
`Agents (0)` for it. That is a reporting gap in the CLI, not a load failure — confirmed by spawning
the agent.

## Still unmeasured, recorded rather than assumed

- **`disable-model-invocation: true` cannot be preloaded.** Not tested. No role skill sets it, so
  nothing currently depends on it.
- **Whether `Grep`/`Glob` exist in other builds.** Measured only on 2.1.224. If a later build
  reintroduces them the templates can add them back; nothing depends on their absence.

## Change log

| Date | Change |
|---|---|
| 2026-09-12 | Created when Foundry split into three plugins. These rows previously lived only in the repository root's `FOUNDRY.md`, which `create-agent` read through `${CLAUDE_PLUGIN_ROOT}/FOUNDRY.md` — a path that resolved while Foundry was one plugin and resolves to nothing now that each plugin installs in isolation. The full `FOUNDRY.md` was deliberately not copied: its value is that its claims are dated and measured, and three shipped copies would be three things able to drift. |
