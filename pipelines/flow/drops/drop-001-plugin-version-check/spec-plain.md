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
   included. Files that git ignores are not.

**Changed.** A file is changed when, in the same picture, it is different from **every** point. It is
different when its content, its executable bit or its kind (file or link) is different, or when only one
side has the file. A plugin is changed when one or more of its files are changed.

**Conflicts.** While a merge conflict in a file is not resolved and staged, that file counts as changed,
because both sides edited it.

**Removed.** A plugin with no file in the picture on disk was removed, and is not checked. It makes no
difference if you have staged the removal.

**When git fails.** Git may find the points, but then be unable to make a picture or read a version. One
example is a file that it may not open. The check then fails and shows git's message, in CI or not. The
other checks still show their results.

**Which version.** The check compares the version in the `plugin.json` on disk. The commit hook refuses a
commit when its files are different from the files on disk. So at a commit, the two versions are the same.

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

## What changes

- `scripts/validate_repo.py`:
  - One function returns the changed files in `plugins/`, by the rule above. It replaces
    `same_as_in()` and `files_changed_since()`.
  - The picture of what is on disk starts from a copy of what is staged. It is made in temporary folders
    outside the repository. The check writes
    nothing in `.git` and does not touch what you have staged.
  - `comparison_points()` replaces `main_and_base()`. It returns every point, and reads every line of `MERGE_HEAD`.
  - `plugin_files()` keeps its meaning: the files in the picture on disk.
- `tests/test_plugin_versions.py`: gets a test for each row of the table that has none. It also gets a test
  that nothing is written in `.git`, and two tests on open merges. The first makes sure that the branch's
  own change is still found. The second makes sure that `MERGE_HEAD` is added to `HEAD` and does not
  replace it.
- `README.md`: the line `git fetch origin` has no comment after it. When you paste that line into zsh, zsh
  reads the comment as part of the command, and the fetch fails. The reason moves to the sentence above
  the commands.

## Out of scope

- A version that is staged but is different from the one on disk, when you run the script by hand. The
  commit hook and CI both cover this.
- Findings 7 to 9 of the first review round: splitting `check_plugin_versions()` into two, an empty
  version that is reported two times, and test helpers that look alike.

## Rules and records it cannot satisfy

None.

## Open questions

None.

## Decisions at the spec read

- 2026-12-27: accepted as written.
- 2026-12-27, after the audit: *Removed* corrected to the picture on disk, which is what the code does.
  *Conflicts* and row 13 added.
