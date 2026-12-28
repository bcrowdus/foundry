---
status: Testing
type: feature
adr: 0015
audit: yes
---

# The repository check requires a new version for a changed plugin

## Problem

Claude Code keeps an installed plugin in a folder named for its version, so a change that reaches
`main` without a new version may never reach an installed copy. `docs/releasing.md` requires a new
version for any changed file in `plugins/<plugin>/`, but nothing checks it.

Two branches can also both go from 1.9.1 to 1.9.2. Git sees the same edit twice and reports no
conflict, so the second one to merge ships different content under a version already released.

## Outcome

The repository check fails when a branch changes a plugin and its version is not higher than that
plugin's version on `main`. The message names the plugin, both versions and the file to edit.

GitHub refuses to merge a pull request into `main` until the `Repository structure` check has passed
on a branch that is up to date with `main`, so two branches cannot both release the same version.

## Valid input

The `version` in each `plugins/<plugin>/.claude-plugin/plugin.json`: three whole numbers joined by
dots, written only with the digits 0 to 9, with no leading zeros (a single 0 is fine) and nothing before
or after, such as `1.10.0`. Compared as numbers, so 1.10.0 is higher than 1.9.1. Anything else fails with a message that names the file.

## Affected

- `scripts/validate_repo.py`, and new tests in `tests/`
- `.github/workflows/`: the checkout does not fetch `main` or its history today
- `docs/releasing.md`, and `AGENTS.md` and `README.md` where they describe the checks
- The commit gate in `pipelines/flow/flow.json` runs the same script, so it checks commits
  as well as pull requests
- The branch settings of `main` on GitHub, which has no protection today

No file in `plugins/` changes, so no plugin needs a release for this drop.

## Constraints

- What counts as changed: any file in `plugins/<plugin>/` that differs from where the branch left
  `main`, uncommitted work included, files git ignores excluded. A branch that is only behind `main`
  has changed nothing. A file that is the same as on `main` is not a change either, so merging `main`
  into a branch does not count as changing the plugins that `main` changed. While a merge is not
  committed, the commit being merged already counts as part of the branch.
- The version is compared with the newest `main` that has been fetched, not with where the branch
  started. This is what catches a version another branch has already used.
- No file is exempt, copies of `shared/` files included (`docs/releasing.md`).
- A plugin that is not on `main` yet has nothing to be higher than and passes. A removed plugin is
  not checked.
- In CI, not being able to read `main` is a failure, never a silent pass. On a person's machine it
  prints a note that versions were not compared, and the other checks still count. A run is in CI when
  the environment variable `CI` is set to anything but `false`.
- Standard library only (`docs/adr/0005-standard-library-scripts.md`). The check does not use the
  network itself: it reads what git has already fetched.
- The check uses plain git and nothing that belongs to one hosting service, so it also works where the
  repository is hosted on Gitea.
- The GitHub setting is a live change outside the repository. The agent makes it only after the person
  approves that step, and not before this drop's check is on its pull request.
- The check does not judge whether the step should be patch, minor or major. That stays with the
  audit.

## Terms and decisions

- Decided: a GitHub setting on `main` stops a second branch from releasing a version already used. It
  requires the check to pass and the branch to be up to date. Turned down: running the check on `main`
  after each merge, which finds the problem only once it is released. Possible decision record.
- Decided: the setting also binds the repository's owner, who could otherwise bypass it.
- Decided: the check runs at each commit and on each pull request. The first commit that changes a
  plugin also raises its version.

## Open questions

None.

## Done when

- [ ] A changed plugin with the same version as `main` fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_changed_without_new_version_fails`
- [ ] A changed plugin with a lower version fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_lower_version_fails`
- [ ] A changed plugin with a higher version passes, 1.9.1 to 1.10.0 included: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_higher_version_passes`
- [ ] A version that `main` has taken since the branch started fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_version_taken_on_main_fails`
- [ ] A branch that is behind `main` and changed no plugin passes: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_branch_behind_main_passes`
- [ ] Merging `main` into a branch that changed no plugin passes before the merge is committed: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_merging_main_passes`
- [ ] A change that is not committed yet is seen: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_uncommitted_change_is_seen`
- [ ] A new plugin passes and a removed one is not checked: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_new_and_removed_plugins`
- [ ] A version that is not three whole numbers fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_malformed_version_fails`
- [ ] When `main` cannot be read, CI fails and a person's machine prints a note: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_main_cannot_be_read`
- [ ] GitHub requires the check and an up-to-date branch on `main`, for the owner too: `gh api repos/bcrowdus/foundry/branches/main/protection --jq '.required_status_checks.strict and (.required_status_checks.contexts | index("Repository structure") != null) and .enforce_admins.enabled' | grep -qx true`
- [ ] The whole gate passes: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
- [ ] manual: on this drop's pull request, the agent reads the `Repository structure` log and sees that versions were compared with `main`
