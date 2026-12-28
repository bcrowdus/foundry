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
2. The check finds the points to compare with, as `spec.md` says under *The rule*. If git cannot find
   them, the check fails in CI and prints a note elsewhere.
3. The check finds the changed plugins and the removed plugins, as `spec.md` says under *The rule*.
4. A changed plugin fails when its version is not higher than on `origin/main`. The message names the
   plugin, the two versions and its `plugin.json`. If there is no version on `origin/main`, or the
   version there is not valid, there is nothing to compare with, and the plugin passes.
5. The check prints one line with the `origin/main` commit that it compared the versions with.

## Order

1. Download the full history in the `structure` job.
2. Add the check and its tests.
3. Describe the check in `docs/releasing.md` and `AGENTS.md`.
4. Replace the code that finds changed files with the rule in `spec.md`. Add a test for each row of the
   table in the spec that has none.
5. Remove the comment from the `git fetch origin` line in `README.md`.

Steps 1 to 3 are built. Steps 4 and 5 were added on 2026-12-27, after the second round of reviews.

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
- Step 4: the new tests, by row of the table in `spec.md`. A test with * must fail before the change and
  pass after it.

  | Row | Test |
  | --- | --- |
  | 1 | `test_renamed_or_deleted_file_is_a_change`, with `test_uncommitted_change_is_seen` |
  | 2 * | `test_removed_from_git_but_kept_on_disk` |
  | 3 * | `test_staged_change_put_back_on_disk` |
  | 4, 5, 7, 12 | Tests that exist: `test_merging_main_passes`, `test_merging_main_passes_when_main_has_moved_again`, `test_merge_that_undoes_main_fails`, `test_ignored_file_is_not_a_change` |
  | 6 * | `test_merging_several_branches_passes` |
  | 8 | `test_squash_of_main_passes` |
  | 9 * | `test_main_and_branch_merged_into_each_other`, with `test_branch_behind_main_passes` |
  | 10 * | `test_new_link_that_is_already_on_main_is_not_a_change`, with `test_new_file_that_is_already_on_main_is_not_a_change` |
  | 11 * | `test_executable_bit_is_a_change` |
  | 13 | `test_file_in_conflict_is_a_change` |

  There are three more tests. `test_nothing_is_written_in_git` makes sure that the check writes nothing in
  `.git`. `test_open_merge_keeps_own_change` makes sure that an open merge does not hide the branch's own
  change. `test_open_merge_of_an_older_branch_passes` fails when `MERGE_HEAD` replaces `HEAD`. It was added
  during Build, because the second test was meant to show that and does not.
- Step 5: its command in `intent.md`.
- Step 3: `python3 scripts/validate_repo.py`, which checks the links.
- The setting: its command in `intent.md`.

**Riskiest step: 4.** If the check is wrong about what "changed" means, it refuses correct commits, also
in this pipeline's gate. The rule was tried with a prototype on every row of the table. The tests that
exist now stay as they are.

## Risks

- On a person's machine, the result depends on the last fetch. The gate also does not run again on
  content that it has already passed. So a commit can pass against an old `main`. CI compares with the
  current `main`, and the setting stops the merge.
- If someone renames the `Repository structure` job later, the required check never reports, and nothing
  can merge. A comment beside the name in the workflow file will say so.
- Step 4 runs `git add`. It uses temporary folders, so it does not touch what the person has staged. A test
  compares `.git` before and after.
- A broken check could lock out the owner. The owner can turn the setting off.

## Options turned down

- Compare only with the point where the branch started: this misses a version that another branch has
  taken.
- Compare only with `origin/main`: this fails every branch that is behind.
- Fetch inside the script: a check that uses the network fails offline, and makes each commit slower.
- Add one more case to the code for each bug: round 1 did that, and round 2 found two more bugs.
- A separate script: the gate, CI and the documents already run `validate_repo.py`.
