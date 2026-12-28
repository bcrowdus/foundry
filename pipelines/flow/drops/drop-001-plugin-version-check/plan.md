# Plan: the repository check requires a new version for a changed plugin

## Files

- `.github/workflows/validate.yml`: the `structure` job checks out with `fetch-depth: 0`, so that
  `origin/main` and its history are there. A comment beside the job's name says that the GitHub setting
  depends on it. The `plugin-manifest` job does not change.
- `scripts/validate_repo.py`: a new `check_plugin_versions()`, called from `main()`, with small helpers
  to run git and to read a version. No new file and no new dependency.
- `tests/test_plugin_versions.py`: new. Loads the script, points its folder settings at a throwaway
  repository with its own `origin`, and runs the new check there.
- `docs/releasing.md`: the check, that the first commit that changes a plugin also raises its version,
  what to do when another branch has taken the version, and the GitHub setting with the same setting on
  another host.
- `AGENTS.md`: under *Before pushing*, that the check compares with the last fetched `main`, so fetch
  first.
- `README.md`: the same step in its list of checks.
- `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md`: the decision, `proposed` until Deploy.

## How the check decides

1. First, and without git, the version in every `plugin.json` on disk, changed or not, must match
   `## Valid input` in `intent.md`. The pattern uses `[0-9]`, not `\d`, which also accepts digits from
   other alphabets. The message for one that does not match names its `plugin.json`.
2. Find the points to compare with, as `spec.md` *The rule* says. Where git cannot say: fail in CI,
   otherwise print a note.
3. Find the changed and the removed plugins, as `spec.md` *The rule* says.
4. A changed plugin whose version is not higher than on `origin/main` fails, with a message that names
   the plugin, both versions and its `plugin.json`. With no version there, or
   one that is not valid, there is nothing to compare with and it passes.
5. Print one line naming the `origin/main` commit the versions were compared with.
6. A failure in steps 2 to 5 is reported as `spec.md` *When something cannot be read* says, and never ends
   the script.

## Order

1. Fetch the full history in the `structure` job.
2. Add the check, with its tests.
3. Describe it in `docs/releasing.md` and `AGENTS.md`.
4. Replace the code that finds changed files with the rule in `spec.md`, with a test for each row of its
   table that has none.
5. Take the comment off the `git fetch origin` line in `README.md`.
6. Build *When something cannot be read* from `spec.md`, with its tests.
   - `check_plugin_versions()` checks the form of the versions, then calls the comparison, and turns a
     `GitError` or `OSError` from it into one failure.
   - `git()` picks the reason as the spec says and reads UTF-8. A byte that is not text stays usable in a
     path, and is shown as `?` in any message, because printing it would end the script.
   - A `plugin.json` on `main` that is JSON but not an object, such as `[]`, counts as having no version.
     So does one that holds a bare number too long for Python to read.
   - On disk, `load_json()` reports a file that is not a JSON object, or not UTF-8 text, as a failure that names
     it, and returns `None`, as it does for invalid JSON. A bare number too long for Python to read is
     reported the same way.
   - `version_numbers()` compares each number by how many digits it has, then by the digits themselves, and
     never turns it into a Python number, which has a limit of 4,300 digits.
   - `MERGE_HEAD` is read the same way as git's output, and an argument that git cannot be given, such as one
     with a zero byte, is a `GitError`. So a damaged `MERGE_HEAD` counts as git not finding the points. Build
     added this: the test for a byte that is not text found it.
   - The line in `alternates` is written as bytes.
   - The comparison function gets a docstring, the one on `GitError` is corrected, and the clock in the
     tests is set in `setUp()`.
7. Take out the code for submodules and for folders that cannot be opened, which `spec.md` now puts out of
   scope. One commit, with no new code.
   - `git()` fails only on git's exit code. The search of its messages for a closed folder goes.
   - `changed_plugin_files()` no longer passes `--ignore-submodules=none`.
   - `test_submodule_that_git_is_told_to_ignore_is_a_change` and `test_folder_that_cannot_be_opened` go.
     `test_version_file_that_cannot_be_opened` keeps the file and loses the part that closes its folder.

Steps 1 to 7 are built. Steps 4 and 5 were added on 2026-12-27, after review round 2, step 6 on
2026-12-28, after round 2 of the second pass, and step 7 the same day, after round 2 of the third.

## The GitHub setting

Not a commit, and live, so it waits for the person's yes. It is made during Test, once the pull request
is open, its `Repository structure` check is green and the reviews are done, and before the proof,
which reads it. The agent shows this first:

- **Set on `main`:** `Repository structure` is a required check, the branch must be up to date, and the
  owner is bound too (`enforce_admins`). No approving review is required.
- **Also follows:** GitHub refuses a direct push of an unchecked commit to `main`, a force push to it,
  and its deletion.
- **To undo:** `gh api -X DELETE repos/bcrowdus/foundry/branches/main/protection`. There is no
  protection today, so removing it restores what was there.

## Tests that prove it

- Step 1: `grep -q "fetch-depth: 0" .github/workflows/validate.yml`, and the pull request's log.
- Step 2: the ten tests named in `intent.md`. Each part of the version pattern is watched by a test.
  `test_lower_version_fails` checks that the message names all four, because the two versions differ
  there. `test_malformed_version_fails` checks that the message names the file, and refuses `1.9.1٢`
  (an Arabic digit), `01.9.2`, `1.9`, `v1.9.2`, `1.9.2-rc1`, an empty value and `1.9.2` with a line
  break after it. `test_new_and_removed_plugins` leaves an ignored file in the removed plugin's folder,
  and checks that a plugin that lost only its `plugin.json` still fails.
- Step 4: the new tests, by row of the first table in `spec.md`. Those marked * fail before the change.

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

  Three more: `test_nothing_is_written_in_git`, `test_open_merge_keeps_own_change`, and
  `test_open_merge_of_an_older_branch_passes`, which fails when `MERGE_HEAD` replaces `HEAD`. Build added
  the last one: the second was meant to show that, and does not.
- Step 5: its command in `intent.md`.
- Step 6: by row of the second table in `spec.md`. Those marked * were seen to fail on today's code.

  | Row | Test |
  | --- | --- |
  | 1 | Tests that exist: `test_main_cannot_be_read`, `test_git_is_not_installed` |
  | 2 * | `test_index_cannot_be_read`: missing, damaged (passes today), and closed to the reader |
  | 3 * | `test_reason_is_the_error_and_not_a_warning` |
  | 4 * | `test_bad_version_is_reported_with_a_git_failure`: with a damaged index, and with no `main` in CI |
  | 5 | A test that exists: `test_a_git_failure_is_reported_and_does_not_stop_the_script` |
  | 6 | `test_file_name_outside_ascii` |
  | 7 | `test_version_file_that_cannot_be_opened`, added at Test |

  Also `test_reason_with_a_byte_that_is_not_text` * (a damaged `MERGE_HEAD`),
  `test_which_lines_are_the_reason` *, `test_file_git_was_told_not_to_look_at`,
  `test_very_long_version` *, `test_unusable_file_on_disk_is_reported` * (`[]`, a byte that is not UTF-8,
  and a bare number of 5,000 digits), and `[]` * and the same bare number * on `main` in
  `test_unusable_version_on_main_passes`. The parts that close a file to its reader are skipped when the
  tests run as root, which can open every file. No test here shows that git on Windows reads `alternates`.
- Step 7: nothing new to prove. The tests that stay pass without a change, which was tried in a throwaway
  clone on 2026-12-28.
- Step 3: `python3 scripts/validate_repo.py`, which checks the links.
- The setting: its command in `intent.md`.

**Riskiest step: 4**, now built. A wrong idea of "changed" refuses honest commits, in this pipeline's gate
too. The rule was tried with a prototype on every row of the table, and the tests that exist stay as they
are. Step 6 carries the next risk: a failure that is caught but not reported would be a silent
pass, so each test of a failure counts what is reported and checks that no comparison is claimed. Step 7 only removes
code.

## Risks

- The local result depends on the last fetch, and the gate does not run again on content it has passed.
  A commit can pass against an old `main`. CI compares with the current one, and the setting stops the
  merge.
- The `Repository structure` job is renamed later: the required check would never report and nothing
  could merge. A comment beside the name in the workflow says so.
- Step 4 runs `git add`. It is pointed at a temporary index and a temporary object folder, so it does not
  reach what the person has staged. A test compares `.git` before and after.
- The owner is locked out by a broken check: they can turn the setting off.

## Options turned down

- Comparing only with where the branch started: misses a version another branch has taken.
- Comparing only with `origin/main`: flags every branch that is behind.
- Fetching inside the script: a check that uses the network fails offline and is slower at each commit.
- Catching every exception, not only `GitError` and `OSError`: it would report a mistake in the script itself as
  a problem with git or a file.
- Adding a case for each bug to the code as it is: that was done in round 1, and round 2 found two more.
- A separate script: the gate, CI and the documents already run `validate_repo.py`.
