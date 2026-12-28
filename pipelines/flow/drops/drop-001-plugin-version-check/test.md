# Test: the repository check requires a new version for a changed plugin

## Reviews

Two rounds, and a third only on the person's yes. Their answer is written here: `Round 3: yes`,
`no` or `not offered`. Findings are ordered by class, then level (blocker, major, minor).

### Round 1, 2026-12-27

All three reviewed `6df93cf...1a8d3ab`. Line numbers are of that commit.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 4 findings and 2 notes |
| `code-review` | medium | 2 findings |
| `mattpocock-skills:code-review` | none | 10 findings, and 16 set aside |
| `foundry-python:review-python` | none | skipped, turned off in `FLOW-RULES.md` |
| `foundry-python:rubric-audit` | none | skipped, turned off in `FLOW-RULES.md` |

Outside this drop: `git commit -a` cannot pass this repository's gate, and could not before. It goes to
the post office.

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | An open merge is refused | With a merge of `main` not committed and a newer `main` fetched, a plugin the branch never touched counted as changed. | Observed | major | `test_merging_main_passes_when_main_has_moved_again` | A correct merge commit is refused by the gate | Fixed in `d5931d0` | `code-review`, medium; `mattpocock-skills:code-review` | `scripts/validate_repo.py:912` |
| 2 | No git, no results | Where git is not installed, the script stopped with a traceback instead of the promised note. | Observed | minor | `test_git_is_not_installed` | The other checks' results are lost | Fixed in `2c89eb5` | `code-review`, medium; `mattpocock-skills:code-review`; Fresh-context review | `scripts/validate_repo.py:834` |
| 3 | New file already on `main` | A new, unstaged file that is the same as on `main` counted as a change. | Observed | minor | `test_new_file_that_is_already_on_main_is_not_a_change` | A branch behind `main` is refused until the file is staged | Fixed in `6187ba0` | `mattpocock-skills:code-review` | `scripts/validate_repo.py:866` |
| 4 | An open merge that undoes `main` | Putting a plugin file back during an uncommitted merge passed, and failed only once committed. | Choice | minor | `test_merge_that_undoes_main_fails` | The gate misses it once; CI catches it | Fixed in `d5931d0`: the fix for finding 1 settles it too | Fresh-context review; `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:911` |
| 5 | How CI is recognised | Only `CI=true` counts as CI. Another value, such as `1`, prints the note and passes. | Choice | minor | `CI=1` with `origin/main` deleted | On a CI system that sets another value, a missing `main` passes with a note | The person said yes: any value but empty or `false`. Fixed in `75e40c1` | `mattpocock-skills:code-review` | `scripts/validate_repo.py:880` |
| 6 | README steps | `README.md` lists the steps before pushing without `git fetch origin`. | Choice | minor | By reading | A reader can pass locally against an old `main` and fail in CI | The person said yes. Fixed in `75e40c1` | Fresh-context review | `README.md:122` |
| 7 | One loop, two jobs | `check_plugin_versions()` checks the form of every version and compares the changed plugins. | Choice | minor | By reading | The next change to it is a little harder to read | Left: splitting it adds a function and changes nothing else | `mattpocock-skills:code-review` | `scripts/validate_repo.py:887` |
| 8 | Empty version reported twice | `check_manifests()` and the new check both report an empty version. | Choice | minor | Yes, by the reviewer | One extra line in a failure | Left | `mattpocock-skills:code-review` | `scripts/validate_repo.py:118` |
| 9 | Similar test helpers | Two test files each have their own small git helpers. | Choice | minor | By reading | Some repeated lines | Left, as the reviewer says is reasonable | `mattpocock-skills:code-review` | `tests/test_plugin_versions.py:42` |
| 10 | The call is not tested | No test failed when `main()` stopped calling the check. | Untested | minor | Yes: the call deleted, tests pass | The check could be switched off unseen | Fixed in `476474c` | Fresh-context review; `mattpocock-skills:code-review` | `scripts/validate_repo.py:938` |
| 11 | Second plugin when `main` is unreadable | No test noticed if the check stopped after the first plugin. | Untested | minor | Yes, by the reviewer | A badly written version could go unseen | Fixed in `476474c` | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:908` |
| 12 | Tests run from another git hook | The new tests used git's own variables where a hook had set them. | Untested | minor | Yes, by the reviewer | Only from a hook other than this pipeline's, which removes them | Fixed in `476474c` | Fresh-context review | `tests/test_plugin_versions.py:41` |
| 13 | A version of thousands of digits | A number of more than 4,300 digits stops the script with an error. | Theoretical | minor | Yes, by the reviewer | The run fails loudly; nothing passes | Not a bug: no real version comes near it, and the failure stops the merge | `mattpocock-skills:code-review` | `scripts/validate_repo.py:843` |
| 14 | `plugin.json` on `main` is a list | The script stops with an error. | Theoretical | minor | Yes, by the reviewer | None in use | Not a bug: `check_manifests()` stops such a file before it reaches `main` | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:851` |
| 15 | Staged, then restored on disk | A staged change whose file on disk was put back is not seen. | Theoretical | minor | No | None in use | Not a bug: the hook refuses a commit with unstaged differences | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:865` |
| 16 | Names | `main_and_base()` also reports a failure, and `points` is a pair without named parts. | Note | minor | By reading | None | Dropped: the docstring says it | `mattpocock-skills:code-review` | `scripts/validate_repo.py:870` |
| 17 | Release guide ahead of the setting | `docs/releasing.md` describes the GitHub setting, which is not on yet. | Note | minor | By reading | None once the setting is made, before the merge | Left: the proof reads the setting | `mattpocock-skills:code-review` (set aside) | `docs/releasing.md:43` |
| 18 | Record 0015 | It has no Sources line and does not say what would change the decision. | Note | minor | By reading | None: the template asks for no sources, and another accepted record omits the second | Dropped | `mattpocock-skills:code-review` (set aside) | `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md:16` |
| 19 | Long lines, and two similar git calls | Three lines are over 100 characters, and two `git ls-files` calls look alike. | Note | minor | By reading | None: no rule sets a length | Dropped | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:858` |
| 20 | Record 0015 is `proposed` | It is not accepted yet. | Note | minor | By reading | None | As planned until Deploy | `mattpocock-skills:code-review` (set aside) | `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md:2` |
| 21 | This file was empty | It still had the template's placeholders. | Note | minor | By reading | None | Filled by this round | `mattpocock-skills:code-review` (set aside) | `pipelines/flow/drops/drop-001-plugin-version-check/test.md:1` |
| 22 | The word "copy" | `docs/releasing.md` uses it for a hosted copy. | Note | minor | By reading | None | Allowed: not the ruled-out meaning | `mattpocock-skills:code-review` (set aside) | `docs/releasing.md:45` |
| 23 | Gitea is named | Record 0015 names another tool. | Note | minor | By reading | None | Allowed: a public tool | `mattpocock-skills:code-review` (set aside) | `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md:16` |
| 24 | The script's docstring | It says every failure checked here has happened. | Note | minor | By reading | None | True, as the reviewer found in the history | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:5` |
| 25 | Not yet seen on GitHub | The full-history checkout and the setting wait for the pull request. | Note | minor | By reading | None | Expected: a manual box and the proof cover them | `mattpocock-skills:code-review` (set aside) | `.github/workflows/validate.yml:19` |

### Round 2, 2026-12-27

All three reviewed the fixes, `1a8d3ab...75e40c1`. Line numbers are of `75e40c1`.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 4 findings |
| `code-review` | medium | 1 finding |
| `mattpocock-skills:code-review` | none | 8 findings, 2 of them the same, and 11 set aside |

Findings 1 and 2 are in rules that round 1's fixes were for: what counts as a change, and what an open
merge counts as. So they are not patched again. The drop goes back to Spec, where the rule is defined once.
Round 3: not offered.

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Removed from git, kept on disk | After `git rm --cached` on a plugin file that stays on disk, the check no longer counts a change. | Observed | minor | `git rm --cached plugins/foundry-brain/RULES.md`, then the script: exit 0 | A wrong pass on that machine; a clean checkout fails | Sent back to Spec | `code-review`, medium; Fresh-context review | `scripts/validate_repo.py:881` |
| 2 | Merging several branches at once | While such a merge is open, only the first merged commit counts, so a plugin the branch never touched can be refused. | Observed | minor | A merge of two branches and `main`, not committed, with a newer `main` fetched | A wrong refusal, in a rare kind of merge | Sent back to Spec | `mattpocock-skills:code-review`; Fresh-context review | `scripts/validate_repo.py:893` |
| 3 | README command fails in zsh | Pasted into zsh, the comment after `git fetch origin` is read as arguments and the fetch fails. | Observed | minor | The line piped into `zsh -f -i`: `couldn't find remote ref #` | The check then runs against an old `main` | Fix in Build | `mattpocock-skills:code-review` | `README.md:125` |
| 4 | The empty value of `CI` | The documents say anything but `false`; the code also treats an empty value as not CI, in any letter case. | Observed | minor | `test_what_counts_as_ci` | A reader expects the wrong result | Wording fixed in `spec.md` | Fresh-context review; `mattpocock-skills:code-review` | `pipelines/flow/drops/drop-001-plugin-version-check/intent.md:58` |
| 5 | Findings 7 to 9 of round 1 say "Left" | No answer from the person was recorded. | Choice | minor | By reading | The record claims more than was said | The person was told on 2026-12-27 that they are left unless they ask. No answer yet | `mattpocock-skills:code-review` | `pipelines/flow/drops/drop-001-plugin-version-check/test.md:36` |
| 6 | Repeated splitting of git's output | Two functions split and filter the same way. | Choice | minor | By reading | A few repeated lines | Goes away with the new rule | `mattpocock-skills:code-review` | `scripts/validate_repo.py:874` |
| 7 | Main and the branch merged into each other | With more than one point where the branch left `main`, a plugin can be wrongly refused. | Choice | minor | Yes, by the reviewer | A wrong refusal, rare; older than the fixes | Settled in `spec.md` | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:894` |
| 8 | Executable bit and links | A new, unstaged file with the same text as on `main` but a different executable bit passes until it is staged. A link with the same target is refused until then. | Choice | minor | Yes, by the reviewers | A late failure or a wrong refusal | Settled in `spec.md` | Fresh-context review; `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:866` |
| 9 | One wrong merge rule passes the tests | `MERGE_HEAD` in place of `HEAD`, not beside it, fails no test. | Untested | minor | Yes, by the reviewer | A later mistake could go unseen | A test in Build | Fresh-context review | `tests/test_plugin_versions.py` |
| 10 | Two fixes in one commit | `75e40c1` holds both of the person's choices. | Note | minor | By reading | None: the history is not rewritten | Left | `mattpocock-skills:code-review` | `75e40c1` |
| 11 | Set-aside items had no row | Round 1 listed some of them in a paragraph only. | Note | minor | By reading | None | Fixed: rows 20 to 25 of round 1 | `mattpocock-skills:code-review` | `pipelines/flow/drops/drop-001-plugin-version-check/test.md:20` |
| 12 | Set aside as correct | Three tests in one commit, one fix for two findings, a commit named by the one before it, `woodpecker` in a test, the post office entry, the cleared git variables and the README step. | Note | minor | By reading | None | Nothing to do | `mattpocock-skills:code-review` (set aside) | `476474c`, `d5931d0`, `75e40c1` |

### Second pass, round 1, 2026-12-28

After the drop came back from Spec. All three reviewed the whole change, `6df93cf...ef8f148`. Line numbers
are of `ef8f148`.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 6 findings |
| `code-review` | medium | 2 findings |
| `mattpocock-skills:code-review` | none | 8 findings, 2 of them the same, and 18 set aside |
| `foundry-python:review-python` | none | skipped, turned off in `FLOW-RULES.md` |
| `foundry-python:rubric-audit` | none | skipped, turned off in `FLOW-RULES.md` |

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | An open merge is refused in two cases | Where `main` added a tracked file that git ignores, or an executable file and git does not track that bit, a plugin the branch never touched counted as changed. | Observed | major | `test_merging_main_passes_with_a_tracked_file_git_ignores`, `test_merging_main_passes_where_git_does_not_track_the_executable_bit` | The gate refuses a correct merge commit | Fixed in `d9c6c0c` | Fresh-context review; `mattpocock-skills:code-review` | `scripts/validate_repo.py:882` |
| 2 | An edit missed by its time | With the fix for finding 1, an edit of the same length made right after the index was written could be missed: the copy had a newer time than the index. | Observed | major | `test_edit_that_only_the_content_shows` | A wrong pass on that machine, now and then | Fixed in `879d4ad` | The builder, from a test that failed on a busy computer | `scripts/validate_repo.py:895`, at `ae08170` |
| 3 | A git failure hides the other results | Where git could not read something in `plugins/`, the script stopped with a traceback. | Observed | minor | `test_a_git_failure_is_reported_and_does_not_stop_the_script` | The problems already found are not printed | Fixed in `dc5fd73`: the check fails with git's message. New in `spec.md`, *When git fails* | `code-review`, medium; Fresh-context review; `mattpocock-skills:code-review` (twice) | `scripts/validate_repo.py:922` |
| 4 | A colon in the folder's path | In a clone at such a path the check always failed. | Observed | minor | `test_a_folder_name_with_a_colon` | The check cannot be used there | Fixed in `f59115a` | `code-review`, medium; Fresh-context review; `mattpocock-skills:code-review` | `scripts/validate_repo.py:881` |
| 5 | A file written in `.git` | With `core.splitIndex` on, one run left a second index file there. | Observed | minor | `test_nothing_is_written_in_git` | A stray file; what is staged does not change | Fixed in `ae08170` | Fresh-context review | `scripts/validate_repo.py:883` |
| 6 | The network in a partial clone | In a clone made without file contents, git downloads the ones the check reads. | Choice | minor | Yes, by the reviewer | The check uses the network there, against `intent.md`, and fails without one | Your call. Recommended: leave it, since only a person who asks for such a clone has one | Fresh-context review | `scripts/validate_repo.py:856` |
| 7 | Undoing `main` after each was merged into the other | Putting a plugin back to the branch's older content passes on that branch. | Choice | minor | Yes, by the reviewer | Found late: the pull request's check fails it | Your call. Recommended: leave it, since refusing it would bring back a wrong refusal | Fresh-context review | `pipelines/flow/drops/drop-001-plugin-version-check/spec.md:30` |
| 8 | Names and shapes | `plugin_files()` is only asked if it is empty, the first of `points` is special, `cannot_read_main()` holds assertions, and one test repeats a git call. | Choice | minor | By reading | None today | Your call. Recommended: leave them | `mattpocock-skills:code-review` | `scripts/validate_repo.py:861`, `scripts/validate_repo.py:890`, `tests/test_plugin_versions.py:323`, `tests/test_plugin_versions.py:100` |
| 9 | A test that depends on speed | The test for `main` and the branch merged into each other missed a wrong version when commits were a second apart. | Untested | minor | Yes, by the reviewer | A later mistake could go unseen | Fixed in `bdc3eef` | Fresh-context review | `tests/test_plugin_versions.py:240` |
| 10 | Moves between plugins, and worktrees | No test had a file moved from one plugin to another, or a linked worktree. | Untested | minor | Yes, by the reviewer | A later mistake could go unseen | Fixed in `bdc3eef` | Fresh-context review | `scripts/validate_repo.py:885` |
| 11 | A squash, then a newer `main` | Row 8 of the spec did not say what happens when `main` releases the plugin again. | Note | minor | Yes, by the reviewers | A reader expects another answer | Row 8 now says it, in `bdc3eef` | `mattpocock-skills:code-review` (set aside); Fresh-context review | `pipelines/flow/drops/drop-001-plugin-version-check/spec.md:55` |
| 12 | The GitHub setting is described before it is on | `docs/releasing.md` says it is in force. | Note | minor | `gh api`: "Branch not protected" | None once it is made, before the merge | As planned: the proof reads it | `mattpocock-skills:code-review` | `docs/releasing.md:43` |
| 13 | A removed plugin still fails other checks | They use the script's fixed list of plugins. | Note | minor | Yes, by the reviewer | None: the list is changed when a plugin is removed | Nothing to do | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:25` |
| 14 | Set aside as correct or settled before | Record 0015's status, sources and reasons, public tool names, the word "copy", the fetch in three documents, staging everything in a temporary index, short names, the comment on `for env`, two fixes in `75e40c1`, a list in `plugin.json`, a badly written version on `main`, a very long version, what the spec leaves out of scope, and the post office entry. | Note | minor | By reading | None | Nothing to do | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:884`, `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md:2` |

### Second pass, round 2, 2026-12-28

All three reviewed the fixes, `ef8f148...bdc3eef`. Line numbers are of `bdc3eef`.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 3 findings |
| `code-review` | medium | 2 findings |
| `mattpocock-skills:code-review` | none | 11 findings, 2 of them the same, and 10 set aside |

Findings 1 to 4 are in the rule for what happens after a failure, which round 1's fix was for. So it is not
patched again, and the drop goes back to Spec, where that rule is defined once. Round 3: not offered.

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | No index file, no results | Where git's index is missing or cannot be read, the script stops with a traceback. | Observed | minor | `rm .git/index`, then the script: `FileNotFoundError` | The problems already found are not printed. New in round 1's fixes | Sent back to Spec | `code-review`, medium; `mattpocock-skills:code-review` (twice); Fresh-context review | `scripts/validate_repo.py:886` |
| 2 | The wrong line of git's message | Only the first line is shown, and that can be a harmless warning or half a sentence. | Observed | minor | `core.autocrlf=input`, a file with Windows line endings and an unreadable file | The person looks at the wrong file | Sent back to Spec | `mattpocock-skills:code-review` (twice); Fresh-context review | `scripts/validate_repo.py:842` |
| 3 | A git failure hides a badly written version | The form of the versions is checked after git is asked, so a git failure leaves it out. | Observed | minor | `beta` at `1.9` and an unreadable new file in `alpha`: only the git message | A second run is needed to see it | Sent back to Spec | `mattpocock-skills:code-review` | `scripts/validate_repo.py:935` |
| 4 | The spec promises too much | It says the other checks still report where a file cannot be opened, but an older check stops first on an unreadable `RULES.md`. | Observed | minor | `chmod 000` on `RULES.md`, then the script | The spec is untrue; the older check is as it was | Sent back to Spec | `mattpocock-skills:code-review` | `pipelines/flow/drops/drop-001-plugin-version-check/spec.md:38` |
| 5 | Windows line endings | On Windows, Python would end the line in `alternates` with a character that git takes as part of the path. | Plausible | major | Imitated on a Mac: git refuses the path. Not run on Windows | The check would always fail there | Fix in Build | `code-review`, medium | `scripts/validate_repo.py:883` |
| 6 | Files git was told not to look at | An edit to a file marked `assume-unchanged` or `skip-worktree` is no longer seen. | Choice | minor | `git update-index --assume-unchanged`, an edit, then the script | None in a commit: git leaves the edit out of it | Settled in `spec.md`: such a file counts as git has it | Fresh-context review; `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:886` |
| 7 | Changes to the spec had no date | *When git fails*, row 8 and the copy of the index were not listed under *Decisions at the spec read*. | Choice | minor | By reading | The person cannot see what changed since they accepted it | Listed in `spec.md` | `mattpocock-skills:code-review` | `pipelines/flow/drops/drop-001-plugin-version-check/spec.md:96` |
| 8 | Repeated path calls, a missing docstring, a hidden starting value | Three calls look alike, `compare_plugin_versions()` has no docstring, and a test helper sets its clock on first use. | Choice | minor | By reading | None today | The docstring and the clock in Build; the calls are left | `mattpocock-skills:code-review` | `scripts/validate_repo.py:878`, `scripts/validate_repo.py:933`, `tests/test_plugin_versions.py:49` |
| 9 | No plugins at all | With every plugin deleted and that staged, git finds no `plugins` and the check fails. | Theoretical | minor | Yes, by the reviewer | None | Not a bug: `check_manifests()` fails such a repository anyway | `mattpocock-skills:code-review`; Fresh-context review | `scripts/validate_repo.py:889` |
| 10 | Older limits of a sparse checkout | A changed plugin that is not on disk passes, and with no plugin on disk the check fails. | Theoretical | minor | Yes, by the reviewers | None in CI, which has every file | Not a bug: CI checks the full checkout | Fresh-context review; `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:866` |
| 11 | Set aside as correct | `shutil` is standard library, the word "copy", the spec's two files, commit names, the release guide, the wrapper function, git's own file monitor, row 8, and the added tests. | Note | minor | By reading | None | Nothing to do | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:926` |

### Third pass, round 1, 2026-12-28

After the drop came back from Spec a second time. All three reviewed the whole change, `6df93cf...67b14f9`. Line
numbers are of `67b14f9`.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 3 findings, and 9 set aside |
| `code-review` | medium | 1 finding |
| `mattpocock-skills:code-review` | none | 3 findings, and 13 set aside |
| `foundry-python:review-python` | none | skipped, turned off in `FLOW-RULES.md` |
| `foundry-python:rubric-audit` | none | skipped, turned off in `FLOW-RULES.md` |

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | A closed folder gives a pass | Git only warns about a folder it cannot open, or a file in one, and reports success. The check then passed without looking there. | Observed | minor | `test_folder_that_cannot_be_opened` | A wrong pass on that machine; CI reads every file | Fixed in `fecbce9`. The files in a folder that can be listed but not entered are the builder's addition | `mattpocock-skills:code-review` | `scripts/validate_repo.py:904` |
| 2 | A submodule can be hidden | Where `.gitmodules` or a person's git settings say to ignore a submodule, a new one in a plugin did not count as a change. | Observed | minor | `test_submodule_that_git_is_told_to_ignore_is_a_change` | A wrong pass, in CI too. This repository has no submodule today | Fixed in `8e292a0` | Fresh-context review | `scripts/validate_repo.py:906` |
| 3 | A `plugin.json` that cannot be opened | The version check stopped with a traceback and reported nothing, not even another plugin's bad version. | Observed | minor | `test_version_file_that_cannot_be_opened` | `check_manifests()` stopped on the same file first, so the whole script did too | Fixed in `d5e8f70`, in `load_json()`, so both checks now report it | Fresh-context review; `mattpocock-skills:code-review` | `scripts/validate_repo.py:946` |
| 4 | Behaviour with no test | A new plugin that is not staged and has no `plugin.json`, a plugin whose name starts with another's, and a name outside ASCII in a message. | Untested | minor | Yes, by the reviewer | A later mistake could go unseen | Fixed in `df03df6` | Fresh-context review | `scripts/validate_repo.py:878`, `scripts/validate_repo.py:975`, `scripts/validate_repo.py:841` |
| 5 | JSON nested about 200,000 levels deep | Python stops with a `RecursionError`. | Theoretical | minor | Yes, by the reviewers | None in use | Not a bug: nobody writes such a file, and the failure stops the merge | Fresh-context review (set aside); `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:857` |
| 6 | The GitHub setting is described before it is on | `docs/releasing.md`, the workflow's comment and record 0015 say it is in force. Until it is, two pull requests can release the same version. | Note | major | By the reviewer, for the part without GitHub | None once it is made, before the merge | As planned: the proof reads it | `code-review`, medium; `mattpocock-skills:code-review` (set aside); Fresh-context review (set aside) | `docs/releasing.md:42` |
| 7 | No post office entry | An unreadable `RULES.md` stops the script in an older check. The spec names it as out of scope, and nothing else keeps it. | Note | minor | `chmod 0` on a `RULES.md`, then the script | It would be forgotten when this folder is removed | Entry added: `a-file-that-cannot-be-opened-stops-the-check` | `mattpocock-skills:code-review` | `pipelines/flow/drops/drop-001-plugin-version-check/spec.md:119` |
| 8 | Set aside as correct or settled before | An unreadable `MERGE_HEAD` is a failure and not a note, a broken `plugin.json` is reported by several checks, two places that read JSON, the script's own `git()`, nested tuples, sparse checkouts, every plugin deleted, files git was told not to look at, git's file monitor, record 0015's status, no version raised, and Windows. | Note | minor | By reading | None | Nothing to do | Fresh-context review (set aside); `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:837` |

### Third pass, round 2, 2026-12-28

All three reviewed the fixes, `67b14f9...d92a236`. Line numbers are of `d92a236`.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 3 findings, and 9 set aside |
| `code-review` | medium | 1 finding |
| `mattpocock-skills:code-review` | none | 4 findings, and 7 set aside |

Findings 1 to 4 are in the rule for what cannot be read, which round 1's fixes were for. So it is not patched
again, and the drop goes back to Spec. Round 3: not offered.

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | A closed submodule folder still passes | Git says nothing at all there, so the script cannot see it. | Observed | minor | Yes, by the reviewer: `chmod 0` on a submodule with a new commit | A wrong pass on that machine. This repository has no submodule | Sent back to Spec | Fresh-context review | `scripts/validate_repo.py:851` |
| 2 | A harmless message fails the check | A program that git runs, such as a clean filter, can print a line that starts with `plugins/`. The script took it for a file git could not open. | Observed | minor | Yes, by the reviewer: a filter made for the test | A correct change is refused. This repository has no such filter | Sent back to Spec | `code-review`, medium | `scripts/validate_repo.py:851` |
| 3 | The reason names something else | With an `error:` line that git recovered from and a closed folder, only the `error:` line is shown. | Observed | minor | Yes, by the reviewer | The person looks in the wrong place | Sent back to Spec | Fresh-context review | `scripts/validate_repo.py:854` |
| 4 | A closed `.claude-plugin` folder and no `main` | The version check alone prints only its note, and row 8 of the spec promises a failure. | Observed | minor | Yes, by both reviewers | None in the whole script: `check_manifests()` reports the file | Sent back to Spec | Fresh-context review (set aside); `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:953` |
| 5 | One changed line has no test | Nothing fails when the test for a missing `plugin.json` goes back to `is_file()`. | Untested | minor | Yes, by both reviewers | A second, untrue message could come back | A test in Build | Fresh-context review; `mattpocock-skills:code-review` | `scripts/validate_repo.py:980` |
| 6 | A post office entry in a drop's commit | `post-office/CONTEXT.md` asks for a commit of its own. | Note | minor | `git show --stat d92a236` | History only | Left: the history is not rewritten. Later ones get their own commit | `mattpocock-skills:code-review` | `pipelines/flow/post-office/a-file-that-cannot-be-opened-stops-the-check.md:1` |
| 7 | The post office entry says file, not folder | A closed folder stops the script too. | Note | minor | Yes, by the reviewer | The entry is not complete | Added to the entry | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:534` |
| 8 | A rule for one command in `git()`, and repeated test setup | The `plugins/` match is only for `git add`, and a test sets up its false git twice. | Note | minor | By reading | None today | The first goes away with the new rule; the second is left | `mattpocock-skills:code-review` | `scripts/validate_repo.py:851`, `tests/test_plugin_versions.py:551` |
| 9 | Set aside as correct or not this drop's | A closed `.gitignore` outside `plugins/`, one file reported by several checks, other git versions, `intent-plain.md`, three tests in one commit, and Windows. | Note | minor | By reading | None | Nothing to do | Fresh-context review (set aside); `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:837` |

### Fourth pass, round 1, 2026-12-28

After the spec was cut back and step 7 was built. All three reviewed the whole change, `6df93cf...4b0f6ed`, and
judged each finding by the rule in `spec.md`, *Decisions at the spec read*. Line numbers are of `4b0f6ed`.

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | No findings, and 3 set aside |
| `code-review` | medium | No findings |
| `mattpocock-skills:code-review` | none | No findings, and 7 set aside |
| `foundry-python:review-python` | none | skipped, turned off in `FLOW-RULES.md` |
| `foundry-python:rubric-audit` | none | skipped, turned off in `FLOW-RULES.md` |

Nothing was fixed, so there is no round 2. Round 3: not offered. The fresh reviewer broke the script in 12 ways,
one at a time, and the tests failed each time. All three tried an edit to a real plugin with no new version, and
the check refused it.

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Very long version numbers, and a `MERGE_HEAD` damaged by a power cut | The code handles both, and neither happens in normal use. | Choice | minor | By reading | A few lines more to read | Left: it is correct and tested, and the spec asks for the first | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:857`, `scripts/validate_repo.py:846` |
| 2 | A missing `plugin.json` is reported several times | Each check that reads the file reports it, seven times for one plugin. | Choice | minor | Yes, by the reviewer | A longer list; the script fails as it should | Left | `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:75` |
| 3 | An old fetch at a commit | The hook does not run the gate again on content it has passed, so a commit can pass against an old `main`. | Note | minor | By reading | CI and the GitHub setting cover it | Known: `plan.md`, *Risks* | Fresh-context review (set aside) | `pipelines/flow/drops/drop-001-plugin-version-check/plan.md:143` |
| 4 | Two older faults outside this change | `git commit` with `-a` fails the gate, and an unreadable `RULES.md` stops the script. | Note | minor | Before, in earlier rounds | None for this change | Each has a post office entry | Fresh-context review (set aside); `mattpocock-skills:code-review` (set aside) | `pipelines/flow/post-office/commit-a-fails-the-gate.md:1`, `pipelines/flow/post-office/a-file-that-cannot-be-opened-stops-the-check.md:1` |
| 5 | Set aside as fine | The time the gate takes, the special first item in a list, a test helper's name, and a post office entry in an earlier drop commit. | Note | minor | By reading | None | Nothing to do | Fresh-context review (set aside); `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:915`, `tests/test_plugin_versions.py:434` |

## Proof

Written by the proof runner for `drop-001` at commit `5335df7957b3d1e365dd77f19099ef34bc382e0a`, 2026-12-28T19:39Z.
Generated: edit only the `result:` line of a `manual:` box.

### 1. A changed plugin with the same version as `main` fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_changed_without_new_version_fails`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_changed_without_new_version_fails`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.402s

OK
```

### 2. A changed plugin with a lower version fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_lower_version_fails`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_lower_version_fails`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.385s

OK
```

### 3. A changed plugin with a higher version passes, 1.9.1 to 1.10.0 included: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_higher_version_passes`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_higher_version_passes`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.876s

OK
```

### 4. A version that `main` has taken since the branch started fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_version_taken_on_main_fails`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_version_taken_on_main_fails`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.853s

OK
```

### 5. A branch that is behind `main` and changed no plugin passes: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_branch_behind_main_passes`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_branch_behind_main_passes`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.432s

OK
```

### 6. Merging `main` into a branch that changed no plugin passes before the merge is committed: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_merging_main_passes`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_merging_main_passes`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.693s

OK
```

### 7. A change that is not committed yet is seen: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_uncommitted_change_is_seen`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_uncommitted_change_is_seen`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.716s

OK
```

### 8. A new plugin passes and a removed one is not checked: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_new_and_removed_plugins`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_new_and_removed_plugins`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 1.012s

OK
```

### 9. A version that is not three whole numbers fails: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_malformed_version_fails`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_malformed_version_fails`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 2.046s

OK
```

### 10. When `main` cannot be read, CI fails and a person's machine prints a note: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_main_cannot_be_read`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_main_cannot_be_read`
- exit: 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.524s

OK
```

### 11. GitHub requires the check and an up-to-date branch on `main`, for the owner too: `gh api repos/bcrowdus/foundry/branches/main/protection --jq '.required_status_checks.strict and (.required_status_checks.contexts | index("Repository structure") != null) and .enforce_admins.enabled' | grep -qx true`
- command: `gh api repos/bcrowdus/foundry/branches/main/protection --jq '.required_status_checks.strict and (.required_status_checks.contexts | index("Repository structure") != null) and .enforce_admins.enabled' | grep -qx true`
- exit: 0

```text
```

### 12. Each case in the first table in `spec.md` that had no test gives the answer there, nothing is written in `.git`, and an open merge neither hides the branch's own change nor blames it for `main`'s: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_renamed_or_deleted_file_is_a_change tests.test_plugin_versions.PluginVersions.test_removed_from_git_but_kept_on_disk tests.test_plugin_versions.PluginVersions.test_staged_change_put_back_on_disk tests.test_plugin_versions.PluginVersions.test_merging_several_branches_passes tests.test_plugin_versions.PluginVersions.test_squash_of_main_passes tests.test_plugin_versions.PluginVersions.test_main_and_branch_merged_into_each_other tests.test_plugin_versions.PluginVersions.test_new_link_that_is_already_on_main_is_not_a_change tests.test_plugin_versions.PluginVersions.test_executable_bit_is_a_change tests.test_plugin_versions.PluginVersions.test_file_in_conflict_is_a_change tests.test_plugin_versions.PluginVersions.test_nothing_is_written_in_git tests.test_plugin_versions.PluginVersions.test_open_merge_keeps_own_change tests.test_plugin_versions.PluginVersions.test_open_merge_of_an_older_branch_passes`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_renamed_or_deleted_file_is_a_change tests.test_plugin_versions.PluginVersions.test_removed_from_git_but_kept_on_disk tests.test_plugin_versions.PluginVersions.test_staged_change_put_back_on_disk tests.test_plugin_versions.PluginVersions.test_merging_several_branches_passes tests.test_plugin_versions.PluginVersions.test_squash_of_main_passes tests.test_plugin_versions.PluginVersions.test_main_and_branch_merged_into_each_other tests.test_plugin_versions.PluginVersions.test_new_link_that_is_already_on_main_is_not_a_change tests.test_plugin_versions.PluginVersions.test_executable_bit_is_a_change tests.test_plugin_versions.PluginVersions.test_file_in_conflict_is_a_change tests.test_plugin_versions.PluginVersions.test_nothing_is_written_in_git tests.test_plugin_versions.PluginVersions.test_open_merge_keeps_own_change tests.test_plugin_versions.PluginVersions.test_open_merge_of_an_older_branch_passes`
- exit: 0

```text
............
----------------------------------------------------------------------
Ran 12 tests in 7.615s

OK
```

### 13. When something cannot be read, the check reports it as the second table in `spec.md` says and does not end the script: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_index_cannot_be_read tests.test_plugin_versions.PluginVersions.test_reason_is_the_error_and_not_a_warning tests.test_plugin_versions.PluginVersions.test_bad_version_is_reported_with_a_git_failure tests.test_plugin_versions.PluginVersions.test_file_name_outside_ascii tests.test_plugin_versions.PluginVersions.test_reason_with_a_byte_that_is_not_text tests.test_plugin_versions.PluginVersions.test_file_git_was_told_not_to_look_at tests.test_plugin_versions.PluginVersions.test_which_lines_are_the_reason tests.test_plugin_versions.PluginVersions.test_version_file_that_cannot_be_opened tests.test_plugin_versions.PluginVersions.test_very_long_version tests.test_plugin_versions.PluginVersions.test_unusable_file_on_disk_is_reported tests.test_plugin_versions.PluginVersions.test_a_git_failure_is_reported_and_does_not_stop_the_script tests.test_plugin_versions.PluginVersions.test_unusable_version_on_main_passes`
- command: `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_index_cannot_be_read tests.test_plugin_versions.PluginVersions.test_reason_is_the_error_and_not_a_warning tests.test_plugin_versions.PluginVersions.test_bad_version_is_reported_with_a_git_failure tests.test_plugin_versions.PluginVersions.test_file_name_outside_ascii tests.test_plugin_versions.PluginVersions.test_reason_with_a_byte_that_is_not_text tests.test_plugin_versions.PluginVersions.test_file_git_was_told_not_to_look_at tests.test_plugin_versions.PluginVersions.test_which_lines_are_the_reason tests.test_plugin_versions.PluginVersions.test_version_file_that_cannot_be_opened tests.test_plugin_versions.PluginVersions.test_very_long_version tests.test_plugin_versions.PluginVersions.test_unusable_file_on_disk_is_reported tests.test_plugin_versions.PluginVersions.test_a_git_failure_is_reported_and_does_not_stop_the_script tests.test_plugin_versions.PluginVersions.test_unusable_version_on_main_passes`
- exit: 0

```text
............
----------------------------------------------------------------------
Ran 12 tests in 6.091s

OK
```

### 14. The fetch line in `README.md` has nothing after it: `grep -qx 'git fetch origin' README.md`
- command: `grep -qx 'git fetch origin' README.md`
- exit: 0

```text
```

### 15. The whole gate passes: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
- command: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
- exit: 0

```text
plugin versions compared with origin/main at 6df93cf
✔ repository structure checks passed
.....................................................................................................................................
----------------------------------------------------------------------
Ran 133 tests in 89.378s

OK
```

### 16. manual: on this drop's pull request, the agent reads the `Repository structure` log and sees that versions were compared with `main`
- result: passed, read by the agent on 2026-12-28 in the log of https://github.com/bcrowdus/foundry/actions/runs/52367984003, on commit `ef808f7`: "plugin versions compared with origin/main at 6df93cf"
