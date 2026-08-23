# Releasing Foundry

Cutting a release is four steps in a fixed order. The order is the whole point: three separate
incidents have come from doing them out of order or skipping one.

## What actually invalidates an installed copy

**The `version` field in `.claude-plugin/plugin.json`, and nothing else.** Claude caches an
installed plugin at `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`. A reinstall that
still reads the same version can legitimately keep the directory it already has — so shipping
changes without bumping the version leaves every existing machine on the old code while `git log`
says otherwise.

A **git tag does not invalidate anything.** Tags exist for people: to diff two releases, to check out
what a machine is actually running, and to answer "what was in 1.3.0?" a year later. Both are worth
doing, for different reasons — do not treat the tag as the cache-busting step.

## The checklist

1. **Bump both manifests together.** `.claude-plugin/plugin.json` and
   `.claude-plugin/marketplace.json` must agree; `validate_repo.py` fails the build if they drift.
   - **Patch** — wording, a doc fix, a check with no behaviour change.
   - **Minor** — a new skill, a new rubric item, a changed verify mode, a new declaration block a
     project is expected to write.
   - **Major** — a change that makes an existing consuming project wrong until it is edited.

2. **Run both validators, and read the output.**

   ```bash
   python3 scripts/validate_repo.py
   claude plugin validate . --strict
   ```

3. **Commit, then tag the commit that carries the bump.**

   ```bash
   git push
   claude plugin tag --push -m "foundry %s"
   ```

   `claude plugin tag` reads the version from `plugin.json`, **validates that the marketplace entry
   agrees**, and creates `foundry--v<version>` — the convention the tooling expects. Prefer it to a
   hand-written `git tag`: it performs the cross-check that v1.0.0 shipped without.

   Tag the bump commit itself, not a later one. A tag pointing at a tree whose manifests read a
   different version is worse than no tag.

4. **Update the installed copy, then diff it against the working tree.**

   ```bash
   claude plugin marketplace update foundry-marketplace
   claude plugin update foundry@foundry-marketplace     # restart Claude Code afterwards
   diff -rq ~/.claude/plugins/cache/foundry-marketplace/foundry/<version>/python python/
   ```

   **Use the qualified `foundry@foundry-marketplace` id.** A bare `claude plugin update foundry`
   fails with *"Plugin not found"* even though `claude plugin list` shows it and only one
   marketplace carries it — measured on CLI 2.1.224. Updating beats uninstall/reinstall; version
   directories live side by side in the cache, so the old one simply stops being used
   (`claude plugin prune` removes it).

   Empty output is the pass condition. Anything else means the install did not take, and the fix is
   never to edit the cache — it is to find out why the version did not change.

## Why each step is here

| # | Step | The incident behind it |
|---:|---|---|
| 1 | Bump both manifests | v1.0.0 shipped with the manifests disagreeing |
| 1 | Bump before shipping changes | Commits `a5d18da` and `e43976f` made runtime safety corrections while still declaring `1.3.0`, so an installed 1.3.0 and a working-tree 1.3.0 were different software |
| 3 | Tag the release | No `v1.2.0` or `v1.3.0` tag exists, so neither can be checked out or diffed |
| 4 | Diff the cache | Measured 2026-08-23: an installed `1.3.0` differed from the working tree in 10 files, including **both rubrics**. An audit run from that cache graded against superseded items while citing IDs that read as current |
| 3 | Use `claude plugin tag` | It cross-checks `plugin.json` against the marketplace entry — the disagreement that shipped in v1.0.0 |
| 4 | Qualified plugin id | A bare name fails with "Plugin not found"; the error names nothing useful, so the sequence is written out rather than left to be rediscovered |

## On backfilling old tags

`v1.2.0` and `v1.3.0` are deliberately **not** created retroactively. The `1.3.0` label was carried
by three different trees (`4155541`, `a5d18da`, `e43976f`), so any tag would have to pick one and
imply a precision that never existed. The gap is recorded here instead, which is honest; a tag
inventing a release boundary after the fact is not.
