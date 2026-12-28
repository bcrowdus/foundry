# Releasing Foundry

Each plugin has its own version, and you release one plugin at a time. A change reaches users when
its pull request merges to `main`, because the marketplace is read from there.

## The version is what updates an installed copy

Claude Code keeps an installed plugin under
`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`. While the version stays the same, it
can keep the copy it already has. So **any change to a file in `plugins/<plugin>/` needs a new
`version` in `plugins/<plugin>/.claude-plugin/plugin.json`**, in the same pull request.

A change outside `plugins/`, such as to this file or the README, needs no new version.

| Change | Bump |
|---|---|
| Wording, a doc fix, a check with no change in behaviour | Patch |
| A new skill or rubric item, a new or changed verify mode, or a new block a project is expected to write | Minor |
| Anything that makes an existing project wrong until it is edited, including a new plugin name | Major |

**Shared documents.** A change to a file in `shared/` is a release of every plugin that carries it.
Edit the source, copy it to each of those plugins, and bump each one. `SHARED_COPIES` in
`scripts/validate_repo.py` lists who carries what, and the check fails when a copy differs.

**The marketplace's own version**, in `.claude-plugin/marketplace.json`, changes only when a plugin
is added, removed or renamed.

## The version check

`scripts/validate_repo.py` fails when a branch changes a plugin and its version is not higher than the
one on `main`. It runs in the commit gate and on every pull request. So **the first commit that changes a
plugin also raises its version**. Later commits on the branch need no further bump.

It compares with the `origin/main` you last fetched, so run `git fetch origin` first. A version is three
whole numbers, such as `1.10.0`. The check does not judge whether the step should be patch, minor or
major.

**When another branch has released your version.** Merge `main` into your branch and raise the version
above the one now on `main`. Git reports no conflict on the version, because both branches made the same
edit. The check is what finds it.

**The GitHub setting.** A check's result is not run again when `main` changes, so an old pass could still
be merged. Branch protection on `main` prevents that. A pull request merges only when the
`Repository structure` check has passed and the branch is up to date with `main`, for the repository's
owner too. The setting is stored on GitHub and not in this repository: a copy hosted elsewhere needs the
same setting on that host. The reasons are in
[decision record 0015](adr/0015-a-changed-plugin-needs-a-higher-version.md).

## Steps

1. **Bump the version** in the first commit that changes the plugin.
2. **Run the checks** under *Before pushing* in [AGENTS.md](../AGENTS.md).
3. **Open a pull request.** Someone who did not write it audits it with
   [the audit procedure](../procedures/audit-pr.md). Merge when the audit passes and the checks are
   green.
4. **Update your installed copy:**

   ```bash
   claude plugin marketplace update foundry-marketplace
   claude plugin update <plugin>@foundry-marketplace
   ```

   Use the full `<plugin>@foundry-marketplace` name, then restart Claude Code. To check the update
   took, compare the installed folder with an up-to-date `main`:

   ```bash
   diff -rq ~/.claude/plugins/cache/foundry-marketplace/<plugin>/<version>/ plugins/<plugin>/
   ```

   Installer metadata in `.claude-plugin/` and `__pycache__` folders may differ. If anything else
   does, do not edit the cache. Find out why the update did not take.

5. **After a `foundry-flow` release, update the pipeline that runs in this repository.** Do step 4
   first. Then run `/foundry-flow:init-flow` at the top of the repository, and merge what it changes
   as its own pull request. Until then, this repository runs the earlier release.

## Tags (optional)

A tag marks a release so you can compare two versions later. It does not update any installed
copy. To make one, check out the `main` commit that carries the version, then:

```bash
cd plugins/<plugin>
claude plugin tag --push -m "<plugin> %s"
```

This creates `<plugin>--v<version>` from the version in `plugin.json`.
