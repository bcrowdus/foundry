# Releasing Foundry

Cutting a release is four steps in a fixed order. The order is the whole point: three separate
incidents have come from doing them out of order or skipping one.

**Since 2.0.0 you release one plugin at a time.** Foundry publishes five plugins from this
repository — `foundry-brain`, `foundry-python`, `foundry-sdlc`, since 2026-11-15
`foundry-productivity`, and `foundry-flow` — and each has its own version. A fix
to one does not require touching the others. Everything below is per plugin; `<plugin>` means the one
you are shipping.

> **Corrected 2026-09-12.** This document previously described a single `foundry` plugin: one
> `version` field in `.claude-plugin/plugin.json`, bumped together with `marketplace.json`, which
> `validate_repo.py` cross-checked for agreement. That root `plugin.json` no longer exists and the
> agreement check has been **removed deliberately** — under independent versioning the plugins are
> supposed to disagree, so a check demanding they match would block every normal release.

## What actually invalidates an installed copy

**The `version` field in `plugins/<plugin>/.claude-plugin/plugin.json`, and nothing else.** Claude
caches an installed plugin at `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`. A reinstall
that still reads the same version can legitimately keep the directory it already has — so shipping
changes without bumping the version leaves every existing machine on the old code while `git log` says
otherwise.

`marketplace.json`'s own `version` describes **the marketplace**, not any plugin. Bump it when the set
of published plugins changes — one added, removed, or renamed — not on an ordinary plugin release.

A **git tag does not invalidate anything.** Tags exist for people: to diff two releases, to check out
what a machine is actually running, and to answer "what was in 1.3.0?" a year later. Both are worth
doing, for different reasons — do not treat the tag as the cache-busting step.

## The checklist

1. **Bump the one plugin you are shipping.** Edit `plugins/<plugin>/.claude-plugin/plugin.json`.
   Leave the others alone, and leave `marketplace.json` alone unless the published set changed.
   - **Patch** — wording, a doc fix, a check with no behaviour change.
   - **Minor** — a new skill, a new rubric item, a changed verify mode, a new declaration block a
     project is expected to write.
   - **Major** — a change that makes an existing consuming project wrong until it is edited. A changed
     plugin *name* is always major: the name is the slash-command prefix, so every generated agent
     naming the old one silently resolves to nothing.

   **If the change touches a document in `shared/`, it is a release of every plugin that carries
   it.** `PRECEDENCE.md` is in all five; `plain-language.md`, `writing-rules.md` and `humanizer.md`
   are in `foundry-sdlc`; `tools/glossary_terms.py` and `procedures/in-laymans-terms.md` are in `foundry-productivity` and
   `foundry-flow`. Edit the source in `shared/`, re-copy it into
   each plugin that carries it, and bump each of them — the copies must stay byte-identical, and
   `validate_repo.py` fails the build if they drift.

2. **Run both validators, and read the output.**

   ```bash
   python3 scripts/validate_repo.py
   python3 -m unittest discover -s tests
   for target in . plugins/*; do claude plugin validate "$target" --strict; done
   ```

   **Validating `.` checks the marketplace manifest only** — it opens no `plugin.json` at all, so a
   plugin manifest can be broken while the root passes. Each plugin is validated separately, and CI
   does the same with a matrix.

3. **Commit, then tag the commit that carries the bump.**

   ```bash
   git push
   cd plugins/<plugin> && claude plugin tag --push -m "<plugin> %s"
   ```

   `claude plugin tag` reads the version from the `plugin.json` it finds and creates
   `<plugin>--v<version>` — the convention the tooling expects. Prefer it to a hand-written `git tag`.

   Tag the bump commit itself, not a later one. A tag pointing at a tree whose manifest reads a
   different version is worse than no tag.

   One consequence of per-plugin versions: **tags no longer describe the repository**, only a plugin.
   `foundry-brain--v2.1.0` says nothing about which `foundry-sdlc` was current beside it. Where that
   matters, record it in the release notes rather than inferring it from the tag graph.

4. **Update the installed copy, then diff it against the working tree.**

   ```bash
   claude plugin marketplace update foundry-marketplace
   claude plugin update <plugin>@foundry-marketplace     # restart Claude Code afterwards
   diff -rq ~/.claude/plugins/cache/foundry-marketplace/<plugin>/<version>/ plugins/<plugin>/
   ```

   **Use the qualified `<plugin>@foundry-marketplace` id.** A bare `claude plugin update <plugin>`
   fails with *"Plugin not found"* even though `claude plugin list` shows it and only one marketplace
   carries it — measured on CLI 2.1.224. Updating beats uninstall/reinstall; version directories live
   side by side in the cache, so the old one simply stops being used (`claude plugin prune` removes
   it).

   The diff now compares whole plugin directories, which is stricter than the old
   single-component spot-check. Expect two legitimate differences and nothing else:
   `.claude-plugin/` metadata the installer rewrites, and any `__pycache__` the working tree picked up
   from a local run. Anything else means the install did not take, and the fix is never to edit the
   cache — it is to find out why the version did not change.

## Why each step is here

| # | Step | The incident behind it |
|---:|---|---|
| 1 | Bump before shipping changes | Commits `a5d18da` and `e43976f` made runtime safety corrections while still declaring `1.3.0`, so an installed 1.3.0 and a working-tree 1.3.0 were different software |
| 1 | Bump every carrier for a shared-document change | The copies are the only way a plugin reads shared rules, and a drifted copy means two plugins arbitrating between themselves under different text |
| 2 | Validate each plugin, not just `.` | The root validate reads the marketplace manifest and never opens a `plugin.json`; before 2.0.0 there was one manifest at the root and `.` covered it |
| 3 | Tag the release | No `v1.2.0` or `v1.3.0` tag exists, so neither can be checked out or diffed |
| 4 | Diff the cache | Measured 2026-08-23: an installed `1.3.0` differed from the working tree in 10 files, including **both rubrics**. An audit run from that cache graded against superseded items while citing IDs that read as current |
| 4 | Qualified plugin id | A bare name fails with "Plugin not found"; the error names nothing useful, so the sequence is written out rather than left to be rediscovered |

## The 1.x to 2.0.0 migration

The split itself was a single coordinated release: all three plugins went out at `2.0.0` together, and
`marketplace.json` carries `renames: { "foundry": "foundry-sdlc" }` so a machine on the old `foundry`
plugin is redirected rather than orphaned. **That rename entry is permanent** — delete it and every
1.x install loses its upgrade path.

Versions diverge from 2.0.0 onward. There is no plan to re-synchronize them, and a matching set of
three version numbers is a coincidence rather than a state to maintain.

## On backfilling old tags

`v1.2.0` and `v1.3.0` are deliberately **not** created retroactively. The `1.3.0` label was carried
by three different trees (`4155541`, `a5d18da`, `e43976f`), so any tag would have to pick one and
imply a precision that never existed. The gap is recorded here instead, which is honest; a tag
inventing a release boundary after the fact is not.
