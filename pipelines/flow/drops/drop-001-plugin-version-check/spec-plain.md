# Spec: the repository check requires a new version for a changed plugin

## Approach

The second round of reviews found two bugs in rules that the first round had already fixed. One rule says
what counts as a change. The other says what an open merge counts as. Each earlier fix only covered one
more case. This spec states the rule one time, and the code is written again from it. `intent.md` and
`plan.md` point to this spec and do not repeat the rule.

With the new rule, git answers the question. The check asks git for two pictures of `plugins/`: what is
staged, and what is on disk. It compares each picture with `main`. Git then treats new files, removed
files, links and executable bits in the same way as in a commit. The script needs no special cases.

## The rule

**The points to compare with.**

1. The newest `origin/main` that was fetched.
2. Every point where the branch left `main`: `git merge-base --all origin/main HEAD`. While a merge is not
   committed, each commit that is being merged counts as part of the branch. Git lists those commits in
   `MERGE_HEAD`, and the check adds every one of them to that command. There is more than one point only
   when `main` was merged into the branch and the branch was also merged into `main`.

**The two pictures of `plugins/`.**

1. **Staged:** what a plain `git commit` would contain now.
2. **On disk:** what a commit would contain if you staged every change on disk first. New files are
   included. Files that git ignores are not. You can tell git not to look at a file (`assume-unchanged` or
   `skip-worktree`). The check then uses the file as git has it, and a commit does the same.

**Changed.** A file is changed when, in the same picture, it is different from **every** point. It is
different when its content, its executable bit or its kind (file or link) is different, or when only one
side has the file. A plugin is changed when one or more of its files are changed.

**Conflicts.** While a merge conflict in a file is not resolved and staged, that file counts as changed,
because both sides edited it.

**Removed.** A plugin with no file in the picture on disk was removed, and is not checked. It makes no
difference if you have staged the removal.

**Which version.** The check compares the version in the `plugin.json` on disk. The commit hook refuses a
commit when its files are different from the files on disk. So at a commit, the two versions are the same.
There is one exception: a `plugin.json` that git was told not to look at. Only CI finds the difference there.

**CI.** A run is in CI when the environment variable `CI` is set, is not empty and is not `false`. Capital
letters make no difference.

| # | Case, with no new version | Changed? |
| --- | --- | --- |
| 1 | A file is edited, added, renamed or deleted, staged or not | Yes |
| 2 | A file is removed from git with `git rm --cached` but is still on disk, before and after the commit | Yes |
| 3 | A change is staged, and then the file on disk is put back | Yes |
| 4 | `main` is merged, committed or not, into a branch that did not touch the plugin | No |
| 5 | The same, and a newer `main` is fetched while the merge is open | No |
| 6 | The same, and several branches are merged at once | No |
| 7 | While a merge is open, the person undoes the change that `main` made to the plugin | Yes |
| 8 | `main` is merged as a squash, committed or not. If `main` then releases the plugin again, merge `main`: git does not record that a squash came from `main` | No |
| 9 | The branch is only behind `main`, also when each was merged into the other | No |
| 10 | A new file or link is not staged, and is the same as on `main` | No |
| 11 | The same file, but its executable bit is different | Yes |
| 12 | A file that git ignores | No |
| 13 | A file is in a merge conflict that is not resolved | Yes |

Each case was tried with a prototype, which is code written only to try an idea, in a temporary repository
on 2026-12-27. Each gave the answer above. The 18 tests that exist today passed with it too.

## When something cannot be read

The version check never ends the script. These rules apply in this order:

1. **The check first looks at the form of every version.** It reads the files on disk and does not use git.
   So it reports a badly written version, whatever happens next. If a plugin has no `plugin.json` on disk,
   there is no version to look at yet. The comparison later reports the file as missing, unless the plugin
   was removed.
2. **If git cannot give the points to compare with**, the check fails in CI. Elsewhere it prints a note that
   versions were not compared.
3. **If anything fails after that**, the check fails, in CI or not. This can be a git command, or reading or
   writing a file. The check reports one problem, gives the reason, and does not say that it compared
   versions.
   A git command has failed when git itself says so, with the number it returns at the end (its exit code). A
   warning alone is not a failure.
4. The checks that come before and after it run and report in the same way as without it.

**The reason shown** is every line of git's error output that starts with `error:` or `fatal:`. If there is no
such line, it is all of that output. The script asks git for messages in English, because it looks for these words. If no git command failed, it is the message from the operating system.

| # | Case | Result |
| --- | --- | --- |
| 1 | git is not installed, or there is no `origin/main` | A failure in CI, a note elsewhere |
| 2 | The index, which is git's list of what is staged, is missing or damaged or cannot be opened | A failure with the reason |
| 3 | A file in a plugin cannot be opened, and git also prints a warning | A failure that names that file, not the warning |
| 4 | Case 3 or case 1, and the version of another plugin is `1.9` | Both are reported |
| 5 | There is an empty git repository inside a plugin | A failure that names it |
| 6 | A file name has letters outside ASCII, such as `é` | No effect: the file is compared like any other |
| 7 | A `plugin.json` cannot be opened | A failure that names it. The versions of the other plugins are still checked |

Cases 1 to 4 and 6 were tried with a second prototype on 2026-12-28. Case 5 has a test already. The 37
tests that exist passed with this prototype too.

## What changes

- `scripts/validate_repo.py`:
  - One function returns the changed files in `plugins/`, by the rule above. It replaces
    `same_as_in()` and `files_changed_since()`.
  - The picture of what is on disk starts from a copy of what is staged. It is made in temporary folders
    outside the repository. The check writes
    nothing in `.git` and does not touch what you have staged.
  - `comparison_points()` replaces `main_and_base()`. It returns every point, and reads every line of `MERGE_HEAD`.
  - `plugin_files()` keeps its meaning: the files in the picture on disk.
  - The form of the versions is checked before git is used. The comparison moves to its own function.
    `check_plugin_versions()` catches `GitError` and `OSError` from that function.
  - The check can compare a version number of any length. If a `plugin.json` cannot be opened, is not UTF-8 text, or does not
    hold named fields (a JSON object), the script reports the file by name. That change is in `load_json()`,
    which other checks use too.
  - `git()` chooses the reason as described above. It reads git's output as UTF-8 on every system.
  - The line in `alternates`, a file that tells git where else to find its data, is written so that git on
    Windows can read it.
- `tests/test_plugin_versions.py`: gets a test for each row of the two tables that has none. It also gets a test
  that nothing is written in `.git`, and two tests on open merges. The first makes sure that the branch's
  own change is still found. The second makes sure that `MERGE_HEAD` is added to `HEAD` and does not
  replace it.
- `README.md`: the line `git fetch origin` has no comment after it. When you paste that line into zsh, zsh
  reads the comment as part of the command, and the fetch fails. The reason moves to the sentence above
  the commands.

## Out of scope

- A version that is staged but is different from the one on disk, when you run the script by hand. CI
  covers this. The commit hook covers it too, except for a file that git was told not to look at.
- Other checks that stop on a file that they cannot open. An unreadable `RULES.md` stops
  `check_relative_links()` before the version check runs. It did this before this drop too.
- Submodules (another git repository linked inside this one), and folders that cannot be opened. This
  repository has no submodules. CI downloads everything fresh and reads every file. Neither one gets code or a
  test of its own.
- Running the script on Windows. Nobody has tried it there. Only the known fault above is fixed.
- Findings 8 and 9 of the first review round: an empty version that is reported two times, and test helpers
  that look alike.

## Rules and records it cannot satisfy

None.

## Open questions

None.

## Decisions at the spec read

- 2026-12-27: accepted as written.
- 2026-12-27, after the audit: *Removed* corrected to the picture on disk, which is what the code does.
  *Conflicts* and row 13 added.
- 2026-12-28, during the Test stage: the picture on disk starts from a copy of what is staged. Row 8 says
  what happens when `main` releases the plugin again.
- 2026-12-28, after the second review round of the second pass: *When something cannot be read* added. It
  replaces a shorter rule that was added during Test and was not true in every case. Files that git was
  told not to look at were added to *The rule*. Accepted the same day.
- 2026-12-28, after the third audit: a plugin with no `plugin.json` on disk is left to the comparison. The two
  sentences about the commit hook were corrected. They said that it finds every version that is different.
  Long numbers and unusable files were added to *What changes*. Finding 7 was removed from *Out of scope*.
- 2026-12-28, after the first review round of the third pass: submodules were added to *Changed*. Rows 7 and 8
  were added to the second table, with what git does there. The code did not yet do what the spec promised in
  these cases.
- 2026-12-28, after the second review round of the third pass: row 7 now says the opposite. The check no longer
  looks for a folder that git could not open. To do that, it had to read git's messages, and this led to three
  bugs: it passed when it should fail, it failed when it should pass, and it showed the wrong reason.
- 2026-12-28, later the same day: the person had the spec cut back to what can happen in this repository. The rules
  about submodules and about folders that cannot be opened moved to *Out of scope*. So the two entries above
  are no longer true for them. The code and tests that were added for them are removed. The old row 8 is now
  row 7, and is only about a `plugin.json` that cannot be opened. In the reviews that follow, a problem is
  fixed only in two cases: it can happen in this repository as it is really used, or it lets a changed plugin
  through without a new version in normal use. Any other problem gets one line in `test.md` and no fix.
  Accepted the same day.
