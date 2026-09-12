# Python Patterns & Practices — delivery mechanisms

**The ruleset is [RULES.md](RULES.md); it moved there on 2026-08-16.** This file explains the two
ways a project can consume these standards, and which one you are using.

**Renamed from `CLAUDE.md` on 2026-09-12.** It was named that so a git-submodule consumer's
`@.standards/python/CLAUDE.md` import would resolve through it, and it carried an `@RULES.md`
import to re-export the ruleset. Neither works here any more: a `CLAUDE.md` at a plugin root is
not loaded as project context — `claude plugin validate --strict` reports it as inert — and the
submodule path resolves against the frozen standalone `python-pattern-practices` repository, not
against Foundry. The submodule mechanism is unaffected by this rename; it never read this copy.

---

## Which mechanism are you using?

**Foundry plugin (recommended).** These standards are a component of the `foundry` plugin. Install
Foundry once and the ruleset, guides, rubrics, skills, and the `python-auditor` agent all arrive
together — nothing is vendored into your repository except gate config. Start with
[FRAMEWORK.md](FRAMEWORK.md), then run the `init-standards` skill in your project.

Skills reach this component's content through `${CLAUDE_PLUGIN_ROOT}/`.

**Submodule (legacy, frozen).** The `@.standards/python/CLAUDE.md` import in your project's root
`CLAUDE.md` still works and resolves through this file to [RULES.md](RULES.md). You get the guides
and rubrics as files in your tree; you do **not** get the skills or the agent, since those are
plugin components.

That path points at the standalone `python-pattern-practices` repository, which is frozen — it
receives no further changes and will be retired once Foundry is proven on a real project. New
projects should use the plugin. See [README.md](README.md#adding-to-a-project) for the full
trade-off, including what happens to per-project version pinning.

Everything either mechanism governs is the same content. Only delivery differs.
