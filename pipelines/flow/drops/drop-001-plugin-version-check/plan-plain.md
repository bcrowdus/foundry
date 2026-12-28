# Plan: the repository check requires a new version for a changed plugin

## Files

- `.github/workflows/validate.yml`: the `structure` job downloads the full history
  (`fetch-depth: 0`), so that it has `origin/main` and its history. `origin/main` is git's local record
  of `main` on the server. A comment beside the job's name says that the GitHub setting depends on it.
  The `plugin-manifest` job does not change.
- `scripts/validate_repo.py`: gets a new function, `check_plugin_versions()`, which `main()` calls. Small
  helper functions run git and read a version. There is no new file here and no new dependency.
- `tests/test_plugin_versions.py`: a new file. It loads the script, points it at a temporary repository
  that has its own `origin`, and runs the new check there.
- `docs/releasing.md`: describes the check, what to do when another branch has taken the version, and
  the GitHub setting. It says that the first commit that changes a plugin also raises its version, and
  that another host needs the same setting.
- `AGENTS.md`: *Before pushing* will say that the check compares with the last `main` you fetched, so
  you fetch first.
- `README.md`: gets the same step in its list of checks.
- `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md`: the decision record. It stays `proposed`
  until Deploy.

## How the check decides

1. The version of every plugin, changed or not, must follow *Valid input* in `intent.md`. The pattern
   uses `[0-9]`. Python's usual digit pattern, `\d`, also accepts digits from other alphabets. When a
   version does not follow the rule, the message names its `plugin.json`.
2. The check reads `origin/main` and finds the point where the branch left it
   (`git merge-base origin/main HEAD`). While a merge is not committed, the commit that is being merged
   (`MERGE_HEAD`) counts as part of the branch. If it cannot read one of them, it fails when the environment
   variable `CI` has any value except `false`. If not, it prints a note. GitHub sets it to `true`, and
   other programs that run automated checks set it too.
3. A plugin is changed when a file in it is different from **both** that point and `origin/main`. A
   file that is the same as on `main` releases nothing new. The check looks at the files on disk, and
   includes new files that git does not ignore.
   A plugin with no files left was removed, and is not checked. Files that git ignores do not count.
4. A changed plugin fails when its version is not higher than on `origin/main`. The message names the
   plugin, the two versions and its `plugin.json`. If there is no version on `origin/main`, or the
   version there is not valid, there is nothing to compare with, and the plugin passes.
5. The check prints one line with the `origin/main` commit that it compared the versions with.

## Order

1. Download the full history in the `structure` job.
2. Add the check and its tests.
3. Describe the check in `docs/releasing.md` and `AGENTS.md`.

## The GitHub setting

This is not a commit. It is a live change, so it waits for the person's yes. It is made during the Test
stage, after the pull request is open, its `Repository structure` check is green and the reviews are
done. It is made before the proof, because the proof reads it. The agent shows this first:

- **Set on `main`:** the `Repository structure` check must pass, and the branch must be up to date. This
  applies to the owner too (`enforce_admins`). No approving review is required.
- **What also follows:** GitHub refuses a direct push to `main` of a commit that is not checked. It also
  refuses a force push to `main` and the deletion of `main`.
- **To undo it:** `gh api -X DELETE repos/bcrowdus/foundry/branches/main/protection`. There is no
  protection today, so this returns `main` to how it was.

## Tests that prove it

- Step 1: `grep -q "fetch-depth: 0" .github/workflows/validate.yml`, and the log of the pull request.
- Step 2: the ten tests that `intent.md` names. A test covers each part of the version pattern.
  - `test_lower_version_fails` makes sure that the message names the plugin, the two versions and the
    file. The two versions are different in this test, so it can see if one is missing.
  - `test_malformed_version_fails` makes sure that the message names the file. It refuses `1.9.1٢` (an
    Arabic digit), `01.9.2`, `1.9`, `v1.9.2`, `1.9.2-rc1`, an empty value, and `1.9.2` with a line break
    after it.
  - `test_new_and_removed_plugins` leaves an ignored file in the folder of the removed plugin. It also
    makes sure that a plugin that lost only its `plugin.json` still fails.
- Step 3: `python3 scripts/validate_repo.py`, which checks the links.
- The setting: its command in `intent.md`.

**Riskiest step: 2.** If the check is wrong about what "changed" means, it refuses correct commits, also
in this pipeline's gate. Three tests cover this: a branch behind `main`, a merge that is not finished,
and work that is not committed.

## Risks

- On a person's machine, the result depends on the last fetch. The gate also does not run again on
  content that it has already passed. So a commit can pass against an old `main`. CI compares with the
  current `main`, and the setting stops the merge.
- If someone renames the `Repository structure` job later, the required check never reports, and nothing
  can merge. A comment beside the name in the workflow file will say so.
- A broken check could lock out the owner. The owner can turn the setting off.

## Options turned down

- Compare only with the point where the branch started: this misses a version that another branch has
  taken.
- Compare only with `origin/main`: this fails every branch that is behind.
- Fetch inside the script: a check that uses the network fails offline, and makes each commit slower.
- A separate script: the gate, CI and the documents already run `validate_repo.py`.
