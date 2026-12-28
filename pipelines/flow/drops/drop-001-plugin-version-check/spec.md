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
   files git ignores left out. A file that git was told not to look at (`assume-unchanged` or
   `skip-worktree`) is taken as git has it, as a commit would.

**Changed.** A file is changed when, in the same picture, it differs from **every** point. It differs when
its content, its executable bit or its kind (file or link) is different, or when only one side has it. A
plugin is changed when at least one file in it is changed.

**Conflicts.** While a merge conflict in a file is not resolved and staged, that file is changed: both sides
edited it.

**Removed.** A plugin with no file in the picture on disk was removed, staged or not, and is not checked.

**Which version.** The version compared is the one in `plugin.json` on disk. The commit hook refuses a
commit whose files differ from the ones on disk, so at a commit the two are the same. The exception is
a `plugin.json` that git was told not to look at. There only CI finds the difference.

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

## When something cannot be read

The version check never ends the script. These hold in this order:

1. **The form of every version is checked first**, from the files on disk and without git. So a badly
   written version is reported whatever happens next. A plugin with no `plugin.json` on disk has no version
   to check yet. The comparison reports the file as missing, unless the plugin was removed.
2. **Where git cannot give the points to compare with**, the check fails in CI. Elsewhere it prints a note
   that versions were not compared.
3. **Where anything fails after that**, in git or in reading or writing a file, the check fails, in CI or not.
   It reports one problem, with the reason, and claims no comparison.
   It has failed when a git command says so by its exit code. A warning alone is not a failure.
4. The checks before and after it run and report as they would without it.

**The reason shown** is every line of git's error output that starts with `error:` or `fatal:`. With no such
line, it is all of that output. Git is
asked for English messages, because the script looks for these words. Where no git command failed, it is the system's own message.

| # | Case | Result |
| --- | --- | --- |
| 1 | git is not installed, or there is no `origin/main` | A failure in CI, a note elsewhere |
| 2 | The index is missing, damaged or cannot be opened | A failure with the reason |
| 3 | A file in a plugin cannot be opened, and git also prints a warning | A failure that names that file, not the warning |
| 4 | Case 3 or case 1, and another plugin's version is `1.9` | Both are reported |
| 5 | An empty git repository inside a plugin | A failure that names it |
| 6 | A file name outside ASCII | No effect: it is compared like any other |
| 7 | A `plugin.json` cannot be opened | A failure that names it, and the other plugins' versions are still checked |

Cases 1 to 4 and 6 were tried with a second prototype on 2026-12-28, and case 5 is a test that exists. The
37 tests that exist passed with it too.

## What changes

- `scripts/validate_repo.py`:
  - One function returns the changed files in `plugins/`, by the rule above. It replaces
    `same_as_in()` and `files_changed_since()`.
  - The picture on disk is built in a copy of the index and a temporary object folder, outside the
    repository. The check writes nothing in `.git` and does not touch what is staged.
  - `comparison_points()`, in place of `main_and_base()`, returns every point, and reads every line of `MERGE_HEAD`.
  - `plugin_files()` keeps its meaning: the files in the picture on disk.
  - The form of the versions is checked before git is asked, and the comparison moves to a function of its
    own. `check_plugin_versions()` catches `GitError` and `OSError` from it.
  - A version number of any length is compared, and a `plugin.json` that cannot be opened, is not UTF-8
    text or is not a JSON object is reported by name. The second is in `load_json()`, which other checks use too.
  - `git()` picks the reason as above, and reads git's output as UTF-8 on every system.
  - The line in `alternates` is written as bytes, with `/` between folders and `\n` at its end, so that git
    on Windows can read it.
- `tests/test_plugin_versions.py`: a test for each row of both tables that has none, one that nothing is
  written in `.git`, and two on open merges: the branch's own change is still found, and `MERGE_HEAD`
  is added to `HEAD` and does not replace it.
- `README.md`: `git fetch origin` with no comment after it on the line. Interactive zsh reads that
  comment as arguments, and the fetch fails. The reason goes in the sentence above the commands.

## Out of scope

- A plugin version that is staged but differs from the one on disk, when the script is run by hand. CI
  covers it, and so does the commit hook, except for a file git was told not to look at.
- Other checks that stop on a file they cannot open. An unreadable `RULES.md` stops `check_relative_links()`
  before the version check runs, as it did before this drop.
- Submodules, and folders that cannot be opened. This repository has no submodules, and CI makes a fresh
  checkout and reads every file. Neither gets code or a test of its own.
- Running the script on Windows. Nobody has tried it there; only the known fault above is fixed.
- Findings 8 and 9 of review round 1: an empty version that is reported twice, and test helpers that look
  alike.

## Rules and records it cannot satisfy

None.

## Open questions

None.

## Decisions at the spec read

- 2026-12-27: accepted as written.
- 2026-12-27, after the audit: *Removed* corrected to the picture on disk, which is what the code does.
  *Conflicts* and row 13 added.
- 2026-12-28, during Test: the picture on disk starts from a copy of the index, and row 8 says what happens
  when `main` releases the plugin again.
- 2026-12-28, after review round 2 of the second pass: *When something cannot be read* added, in place of a
  shorter rule that Test had added and that was not true in every case. Files git was told not to look at
  added to *The rule*. Accepted the same day.
- 2026-12-28, after the third audit: a plugin with no `plugin.json` on disk is left to the comparison. The two
  sentences on the commit hook corrected, because they claimed it finds every version that differs. Long
  numbers and unusable files added to *What changes*. Finding 7 taken out of *Out of scope*.
- 2026-12-28, after round 1 of the third pass: submodules named in *Changed*, and rows 7 and 8 added to the second
  table, with what git does there. Each was a promise the code did not keep.
- 2026-12-28, after round 2 of the third pass: row 7 turned round. The check no longer looks for a folder git could
  not open. Doing so meant reading git's messages, and that gave a wrong pass, a wrong refusal and a wrong
  reason. *On disk* now says the same as for a file git was told not to look at.
- 2026-12-28, later the same day: the person had the spec cut back to what can happen in this repository. The rules
  for submodules and for folders that cannot be opened moved to *Out of scope*, so the two entries above no
  longer hold for them. The code and tests that were added for them are removed. Old row 8 is now row 7, and
  covers only a `plugin.json` that cannot be opened. In the reviews that follow, a finding is fixed only if it can
  happen in this repository as it is really used, or if it lets a changed plugin through without a new version in
  normal use. Any other finding gets one line in `test.md` and no fix. Accepted the same day.
