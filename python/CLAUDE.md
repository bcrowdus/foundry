# Python Patterns & Practices

**The ruleset moved to [RULES.md](RULES.md) on 2026-08-16.** This file is now a pointer, kept so
projects that consume these standards as a **git submodule** keep working unchanged.

@RULES.md

---

## Which mechanism are you using?

**Plugin (recommended).** Install `python-pattern-practices` and the ruleset, guides, rubrics, and
skills arrive together — nothing is vendored into your repository except gate config. Start with
[FRAMEWORK.md](FRAMEWORK.md), then run the `init-standards` skill in your project.

**Submodule (legacy).** The `@.standards/python/CLAUDE.md` import in your project's root `CLAUDE.md`
still works and resolves through this file to [RULES.md](RULES.md). You get the guides and rubrics
as files in your tree; you do **not** get the skills or the agent, since those are plugin
components. See [README.md](README.md#adding-to-a-project) for the trade-off, including what
happens to per-project version pinning.

Everything either mechanism governs is the same content. Only delivery differs.
