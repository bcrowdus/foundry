# Python Patterns & Practices

**The ruleset moved to [RULES.md](RULES.md) on 2026-08-16.** This file is now a pointer, kept so
projects that consume these standards as a **git submodule** keep working unchanged.

@RULES.md

---

## Which mechanism are you using?

**Foundry plugin (recommended).** These standards are a component of the `foundry` plugin. Install
Foundry once and the ruleset, guides, rubrics, skills, and the `python-auditor` agent all arrive
together — nothing is vendored into your repository except gate config. Start with
[FRAMEWORK.md](FRAMEWORK.md), then run the `init-standards` skill in your project.

Skills reach this component's content through `${CLAUDE_PLUGIN_ROOT}/python/`.

**Submodule (legacy, frozen).** The `@.standards/python/CLAUDE.md` import in your project's root
`CLAUDE.md` still works and resolves through this file to [RULES.md](RULES.md). You get the guides
and rubrics as files in your tree; you do **not** get the skills or the agent, since those are
plugin components.

That path points at the standalone `python-pattern-practices` repository, which is frozen — it
receives no further changes and will be retired once Foundry is proven on a real project. New
projects should use the plugin. See [README.md](README.md#adding-to-a-project) for the full
trade-off, including what happens to per-project version pinning.

Everything either mechanism governs is the same content. Only delivery differs.
