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

Set aside by `mattpocock-skills:code-review` as correct or expected, with nothing to decide: record 0015
is `proposed` until Deploy (named twice), this file was still the empty template, `docs/releasing.md` says "copy" for a
hosted copy, Gitea is a public tool, the script's docstring is true, and the workflow and the GitHub
setting wait for the pull request.

Outside this drop: `git commit -a` cannot pass this repository's gate, and could not before. It goes to
the post office.

| # | Finding | What is wrong | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | An open merge is refused | With a merge of `main` not committed and a newer `main` fetched, a plugin the branch never touched counted as changed. | Observed | major | `test_merging_main_passes_when_main_has_moved_again` | A correct merge commit is refused by the gate | Fixed in `d5931d0` | `code-review`, medium; `mattpocock-skills:code-review` | `scripts/validate_repo.py:912` |
| 2 | No git, no results | Where git is not installed, the script stopped with a traceback instead of the promised note. | Observed | minor | `test_git_is_not_installed` | The other checks' results are lost | Fixed in `2c89eb5` | `code-review`, medium; `mattpocock-skills:code-review`; Fresh-context review | `scripts/validate_repo.py:834` |
| 3 | New file already on `main` | A new, unstaged file that is the same as on `main` counted as a change. | Observed | minor | `test_new_file_that_is_already_on_main_is_not_a_change` | A branch behind `main` is refused until the file is staged | Fixed in `6187ba0` | `mattpocock-skills:code-review` | `scripts/validate_repo.py:866` |
| 4 | An open merge that undoes `main` | Putting a plugin file back during an uncommitted merge passed, and failed only once committed. | Choice | minor | `test_merge_that_undoes_main_fails` | The gate misses it once; CI catches it | Fixed in `d5931d0`: the fix for finding 1 settles it too | Fresh-context review; `mattpocock-skills:code-review` (set aside) | `scripts/validate_repo.py:911` |
| 5 | How CI is recognised | Only `CI=true` counts as CI. Another value, such as `1`, prints the note and passes. | Choice | minor | `CI=1` with `origin/main` deleted | On a CI system that sets another value, a missing `main` passes with a note | Your call. Recommended: any value but empty or `false` | `mattpocock-skills:code-review` | `scripts/validate_repo.py:880` |
| 6 | README steps | `README.md` lists the steps before pushing without `git fetch origin`. | Choice | minor | By reading | A reader can pass locally against an old `main` and fail in CI | Your call. Recommended: add it | Fresh-context review | `README.md:122` |
| 7 | One loop, two jobs | `check_plugin_versions()` checks the form of every version and compares the changed plugins. | Choice | minor | By reading | The next change to it is a little harder to read | Your call. Recommended: leave it, since splitting it adds a function and changes nothing else | `mattpocock-skills:code-review` | `scripts/validate_repo.py:887` |
| 8 | Empty version reported twice | `check_manifests()` and the new check both report an empty version. | Choice | minor | Yes, by the reviewer | One extra line in a failure | Your call. Recommended: leave it | `mattpocock-skills:code-review` | `scripts/validate_repo.py:118` |
| 9 | Similar test helpers | Two test files each have their own small git helpers. | Choice | minor | By reading | Some repeated lines | Your call. Recommended: leave it, as the reviewer says is reasonable | `mattpocock-skills:code-review` | `tests/test_plugin_versions.py:42` |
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

## Proof

Written by the proof runner.
