# Spec: the repository check requires a new version for a changed plugin

## Approach

Review round 2 found two bugs in rules that round 1 had already fixed: what counts as a change, and what
an open merge counts as. Each fix had covered one more case. This spec states the rule once, and the
code is written again from it. `intent.md` and `plan.md` point here and do not restate it.

The new rule lets git answer the question. The check asks git for two pictures of `plugins/`, what is
staged and what is on disk, and compares each with `main`. Git then handles new files, removed files,
links and executable bits the same way as in a commit, with no special case in the script.

## The rule

**The points to compare with.**

1. The tip of `origin/main`, as last fetched.
2. Every point where the branch left `main`: `git merge-base --all origin/main HEAD`. While a merge is not
   committed, each commit being merged counts as part of the branch, so every line of `MERGE_HEAD` is
   added to that command. There is more than one point only when `main` and the branch were each merged
   into the other.

**The two pictures of `plugins/`.**

1. **Staged:** what a plain `git commit` would hold now.
2. **On disk:** what a commit would hold if every change on disk were staged first, new files included and
   files git ignores left out.

**Changed.** A file is changed when, in the same picture, it differs from **every** point. It differs when
its content, its executable bit or its kind (file or link) is different, or when only one side has it. A
plugin is changed when at least one file in it is changed.

**Conflicts.** While a merge conflict in a file is not resolved and staged, that file is changed: both sides
edited it.

**Removed.** A plugin with no file in the picture on disk was removed, staged or not, and is not checked.

**When git fails.** Where git finds the points but then cannot build a picture or read a version, such as for
a file it may not open, the check fails with git's message, in CI or not. The other checks still report.

**Which version.** The version compared is the one in `plugin.json` on disk. The commit hook refuses a
commit whose files differ from the ones on disk, so at a commit the two are the same.

**CI.** A run is in CI when the environment variable `CI` is set and is neither empty nor `false`, in any
letter case.

| # | Case, with no new version | Changed? |
| --- | --- | --- |
| 1 | A file edited, added, renamed or deleted, staged or not | Yes |
| 2 | `git rm --cached`, with the file still on disk, before and after the commit | Yes |
| 3 | A change staged, and the file on disk then put back | Yes |
| 4 | A merge of `main`, open or committed, in a branch that did not touch the plugin | No |
| 5 | The same, with a newer `main` fetched while the merge is open | No |
| 6 | The same, merging several branches at once | No |
| 7 | An open merge in which the person undoes `main`'s change to the plugin | Yes |
| 8 | A squash of `main`, open or committed, until `main` releases the plugin again. Git does not record that a squash came from `main`, so then merge `main` | No |
| 9 | A branch that is only behind `main`, also where each was merged into the other | No |
| 10 | A new file or link, not staged, that is the same as on `main` | No |
| 11 | The same file with a different executable bit | Yes |
| 12 | A file git ignores | No |
| 13 | A file in a merge conflict that is not resolved | Yes |

Each case was tried with a prototype in a throwaway repository on 2026-12-27, and gave the answer above.
The 18 tests that exist today passed with it too.

## What changes

- `scripts/validate_repo.py`:
  - One function returns the changed files in `plugins/`, by the rule above. It replaces
    `same_as_in()` and `files_changed_since()`.
  - The picture on disk is built in a copy of the index and a temporary object folder, outside the
    repository. The check writes nothing in `.git` and does not touch what is staged.
  - `comparison_points()`, in place of `main_and_base()`, returns every point, and reads every line of `MERGE_HEAD`.
  - `plugin_files()` keeps its meaning: the files in the picture on disk.
- `tests/test_plugin_versions.py`: a test for each row of the table that has none, one that nothing is
  written in `.git`, and two on open merges: the branch's own change is still found, and `MERGE_HEAD`
  is added to `HEAD` and does not replace it.
- `README.md`: `git fetch origin` with no comment after it on the line. Interactive zsh reads that
  comment as arguments, and the fetch fails. The reason goes in the sentence above the commands.

## Out of scope

- A plugin version that is staged but differs from the one on disk, when the script is run by hand. The
  commit hook and CI both cover it.
- Findings 7 to 9 of review round 1: splitting `check_plugin_versions()`, an empty version that is
  reported twice, and test helpers that look alike.

## Rules and records it cannot satisfy

None.

## Open questions

None.

## Decisions at the spec read

- 2026-12-27: accepted as written.
- 2026-12-27, after the audit: *Removed* corrected to the picture on disk, which is what the code does.
  *Conflicts* and row 13 added.
