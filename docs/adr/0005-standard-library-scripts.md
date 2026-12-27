---
status: proposed
---

# Shipped scripts use only the Python standard library

**Date.** Decided 2026-08-23. Written 2026-12-26.

**Context.** Foundry is mostly instructions, and some checks and rendering have to give the same result every time.

**Decision.** Executable code may ship if it uses only the standard library and the written instructions still work where it cannot run.

**Why.** Found in AGENTS.md and the commit messages: a script runs under any agent tool, and a plugin has no install step that could fetch a package.

**Turned down.** Shipping Jinja2, for the agent templates in `foundry-sdlc`. It applied only to that plugin, which has since been removed (record 9).

**Consequences.** `foundry-sdlc` kept a small purpose-built renderer in place of the library, and it was removed with the plugin.

**Sources.** [b8d1bed](https://github.com/bcrowdus/foundry/commit/b8d1bed); [cecc868](https://github.com/bcrowdus/foundry/commit/cecc868); AGENTS.md.
