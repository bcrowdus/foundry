# Playbook audit: drop-001-plugin-version-check

Audited: commit `a7d0c38`, status Planned, 2026-12-27. Documents: `intent.md`, `spec.md`, `plan.md` and
decision record 0015. File names with no folder are in this drop's folder.

Steps 1 to 3 of the plan are already built. This audit is mainly about steps 4 and 5, which are not.
To test the rule in `spec.md`, the auditor wrote a throwaway version of it, outside this repository.
"The trial version" below means that code.

## Verdict

**Fix first.** The new rule for what counts as a change works: the trial version gave the expected answer
for each table row it ran. But the rule for a *removed* plugin makes a test fail that the plan says must
stay as it is, and three smaller points are unclear. No finding changes what you decided in the intent.
Finding 1 does change one sentence of the spec you accepted. The auditor reads that as a repair, because
it brings back your decision that a removed plugin is not checked. If you see that sentence as your own
decision, the verdict is `Back to grilling`.

## Scale

| # | Handoff | Result | Source (file:line) |
| --- | --- | --- | --- |
| 1 | Intent | Pass | `intent.md:10`, `intent.md:19`, `intent.md:33`, `intent.md:44`, `intent.md:75` |
| 2 | Intent to spec | Pass | `spec.md:13`, `spec.md:84`. The intent has no open questions. |
| 3 | Concerns | Pass | `spec.md:80`. Checked against records 0005, 0006 and 0007 and the project rules. `git add` runs only on a temporary index (`plan.md:86`). |
| 4 | Spec to plan | Partly | `plan.md:33`, `plan.md:57`. The test for step 5 is not a command anyone can run as written (finding 4). |
| 5 | Plan risks | Pass | `plan.md:76`, `plan.md:79`, `plan.md:90` |
| 6 | An outsider can build it | Partly | `spec.md:25`, `spec.md:33`. Findings 1 and 2. |
| 7 | Rework | 1 and 2 | See *Rework* |
| 8 | Claims about the code | Partly | `spec.md:57` and `spec.md:67` are not true (finding 1). The other claims opened are true, except the out-of-date line in finding 5. |
| 9 | Valid input | Pass | `intent.md:27`, `spec.md:38`. See *Fine as it stands*. |

## How each decision carries through

| # | Intent decision | Spec | Plan step | Done-when box |
| --- | --- | --- | --- | --- |
| 1 | A changed plugin needs a higher version (`intent.md:21`) | `spec.md:29` | 2 and 4 | `intent.md:81` to `intent.md:83` |
| 2 | Compare with the newest fetched `main` (`intent.md:47`) | `spec.md:17` | 2 | `intent.md:84` |
| 3 | What counts as a change (`intent.md:46`) | `spec.md:13` | 4 | Stops partway: `intent.md:92` passes before step 4 is built (finding 3) |
| 4 | A new plugin passes, a removed one is not checked (`intent.md:50`) | `spec.md:33` goes against it (finding 1) | 2 and 4 | `intent.md:88` |
| 5 | `main` cannot be read: CI fails, a person sees a note (`intent.md:52`) | `spec.md:38` | 2 | `intent.md:90` |
| 6 | What a valid version is (`intent.md:29`) | Not repeated, and not changed | 2 | `intent.md:89` |
| 7 | Standard library, no network, plain git (`intent.md:55`) | `spec.md:9` | 2 and 4 | None needed: limits on how it is built |
| 8 | The GitHub setting, for the owner too (`intent.md:66`, `intent.md:69`) | Not changed by the spec | *The GitHub setting* (`plan.md:44`) | `intent.md:91` |
| 9 | The check runs at each commit and pull request (`intent.md:72`) | `spec.md:35` | 1 to 3 | `intent.md:93`, `intent.md:94` |
| 10 | The `README.md` fetch line works when pasted (from review round 2) | `spec.md:70` | 5 | None (finding 4) |

Nothing was found that nobody asked for.

## Rework

| # | Count | Commits |
| --- | --- | --- |
| 1 | 1 commit changed the body of `intent.md` after the first spec commit (`776dea0`) | `a7d0c38` |
| 2 | 2 commits to `spec.md` after the first plan commit (`7d9cdee`) | `776dea0`, `a7d0c38`. The first one created the spec, because the drop first went from Intent to Plan without one. |

## Findings

### Correctness: would make the code wrong

**1. The rule for a removed plugin breaks a test that must stay.**

- **Where:** `spec.md:33` and `spec.md:67`; also `spec.md:57` and `plan.md:77`.
- **What is wrong:** The spec says a plugin is removed when it has no file in *either* picture, staged or on
  disk. If you delete a plugin's folder and have not staged that yet, the staged picture still holds
  its files. The plugin is then checked, and fails with `plugin.json: missing`.
  The existing test `test_new_and_removed_plugins` expects no failure there
  (`tests/test_plugin_versions.py:190-193`). With the rule as written, the trial version passed 17 of the
  18 tests and failed this one. So "the 18 tests passed" (`spec.md:57`) is not true of this rule. Nor does
  `plugin_files()` "keep its meaning": today it leaves out files that are not on disk
  (`scripts/validate_repo.py:863`).
- **Before:** `spec.md:33`: "A plugin with no file in either picture was removed, and is not checked."
  `spec.md:67`: "`plugin_files()` keeps its meaning, "in either picture"."
- **After:** `spec.md:33`: "A plugin with no file in the picture on disk was removed, and is not checked."
  `spec.md:67`: "`plugin_files()` keeps its meaning: the files in the picture on disk."
- **Cases tried on the new wording,** with the trial version. All 18 tests then passed.
  - Not checked, as it should be: the folder deleted on disk and not staged; `git rm -r`; the folder
    deleted with only an ignored file left in it.
  - Still checked, and fails, as it should: `git rm -r --cached` with the files still on disk; only
    `plugin.json` deleted.
- **What needs the change:** the decision at `intent.md:50`, and `plan.md:77`.
- **Your decision:** yes, question 1.

### Design: unclear or incomplete

**2. Nothing says what happens during a merge conflict.**

- **Where:** `spec.md:25`, `plan.md:25-27`.
- **What is wrong:** The staged picture is "what a plain `git commit` would hold now". While a conflict is
  not resolved, git refuses to commit, so there is no such picture. The plan says what to do when git
  cannot answer, but only for the points to compare with (step 2), not for the pictures (step 3). The trial
  version stopped with an error, even when the conflict was in a file outside `plugins/`. The results of
  the other checks were lost. `intent.md:53` wants them to count. Today's code does not stop there.
- **Before:** `plan.md:25`: "Where git cannot say: fail in CI, otherwise print a note." The spec says
  nothing.
- **After:** add to `spec.md`, *The rule*: "**No answer from git.** Where git cannot give the points or a
  picture, such as while a merge conflict is not resolved, the run fails in CI. Elsewhere it prints a note
  that versions were not compared, and the other checks still count." In `plan.md:25`, replace the
  sentence with "Where git cannot say, do as `spec.md` *The rule* says."
- **Cases tried on the new wording,** with the trial version, on a person's machine:
  - A note and no failure: a conflict inside a plugin; a conflict outside `plugins/`.
  - A note, and still a failure: a conflict, and a version written as `1.9`.
  - A failure, as now: the conflict resolved and staged, with a plugin changed and no new version.
- **What it costs:** a plugin changed without a new version during a conflict gets the note, where today
  it fails. It cannot be committed in that state, and it fails once the conflict is resolved.
- **What needs the change:** `intent.md:52-53`.
- **Your decision:** yes, question 2.

**3. The Done-when box for the new rule passes before the rule is built.**

- **Where:** `intent.md:92`.
- **What is wrong:** The box runs the whole test file. That file passes today, before step 4, so the box
  would still pass if Build left out rows of the table. The two extra tests in `plan.md:68-70` have
  no box that names them either.
- **Before:** "Every case in the table in `spec.md` gives the answer there:
  `python3 -m unittest tests.test_plugin_versions`"
- **After:** "Every case in the table in `spec.md` gives the answer there, nothing is written in `.git`,
  and an open merge does not hide the branch's own change:
  `python3 -m unittest tests.test_plugin_versions.PluginVersions.test_every_case_in_the_spec tests.test_plugin_versions.PluginVersions.test_nothing_is_written_in_git tests.test_plugin_versions.PluginVersions.test_open_merge_keeps_own_change`".
  Add to `plan.md:66` that `test_every_case_in_the_spec` has one named part for each of the 12 rows.
- **What needs the change:** scale row 4, the tests that prove the plan.
- **Your decision:** no. It changes how the result is proved, not what is wanted.

**4. The `README.md` fix has no box, and its test is not clear.**

- **Where:** `plan.md:71-72`; there is no line for it in *Done when*.
- **What is wrong:** The test reads the whole block of commands with zsh, with only `git` replaced. Read
  literally, that also runs the repository check, all the tests and `claude plugin validate`. The plan
  does not say if this is a test to keep or a check done once. A kept test would need zsh on the CI
  machine, and would start itself again, because the block runs the tests.
- **Before:** `plan.md:71`: "Step 5: the block of commands in `README.md`, read by `zsh -f -i` with `git`
  replaced by a stand-in, passes `fetch origin` and nothing more."
- **After:** `plan.md:71`: "Step 5: its command in `intent.md`." In `intent.md`, *Done when*, add:
  "- [ ] The fetch line in `README.md` has nothing after it: `grep -qx 'git fetch origin' README.md`"
- **Cases tried:** the line with nothing after it passes. The line with a comment, and the line with an
  extra word, both fail. It fails on `README.md` today, as it should.
- **What needs the change:** `spec.md:70`.
- **Your decision:** no.

### Style: small fixes

**5. One line about the workflow is out of date.** `intent.md:36` says the checkout "does not fetch `main` or
its history today". Step 1 changed that (`.github/workflows/validate.yml:19`). Before: "does not fetch `main`
or its history today". After: "did not fetch `main` or its history before this drop". It needs scale row 8.
Your decision: no.

### Fine as it stands

- **The rule for what counts as a change.** The trial version was run on rows 1, 2, 3, 6, 8, 9, 10 (the
  link) and 11, and gave the answer in the table each time. The existing tests cover rows 4, 5, 7 and 12.
- **The plan's list of what fails today** (`plan.md:66-68`). Rows 2, 3, 6 and 11, the link in row 10 and the
  double merge in row 9 do give the wrong answer today.
- **Nothing is written in `.git`.** The rule can be built that way: the trial version changed no file there.
- **A squash of `main`, then a newer `main` that changes the same plugin again.** The rule then counts the
  plugin as changed, as today's code does. Git keeps no record that a squash came from `main`. Merging
  `main` again clears it. Leave this as-is.
- **Valid input, the version.** Three examples: an empty value and `1.9.2` with an invisible character after
  it are refused, and a very long number is accepted. The documents settle all three. A number of
  more than 4,300 digits still stops the script with an error. Review round 1 closed that as not a bug
  (`test.md:37`).
- **Valid input, `CI`.** Three examples: `0` and a single space count as CI, and `FALSE` does not.
  `spec.md:38` settles all three.
- **The branch settings.** GitHub reports no protection on `main` today, as `intent.md:40` says.

### Not checked

- The original prototype that `spec.md:56` names. It was not kept.
- A run on GitHub. The pull request is not open yet.
- Whether zsh is installed on the CI machine.
- The rule on another host, such as Gitea.

## Decisions for the person

| # | Question | Options | Recommended | Finding |
| --- | --- | --- | --- | --- |
| 1 | When is a plugin "removed"? | (a) When none of its files is left on disk, staged or not. (b) Only when the deletion is staged too, as the spec says now. The existing test must then change. | (a). It is what the code does today, and the tests stay as they are. | 1 |
| 2 | What should the check do on your machine while a merge conflict is not resolved? | (a) Print a note that versions were not compared, and finish the other checks. (b) Fail with a message that says to resolve the conflict first. | (a). It is what you chose for a `main` that cannot be read, and nothing can be committed in that state. | 2 |

## Fixes applied

The person said to fix all five, with another fix for finding 2 than the one above.

- 2026-12-27, finding 1, `spec.md` *The rule* and *What changes*: Before became After.
- 2026-12-27, finding 2, `spec.md` *The rule*: not the After above. Added "While a merge conflict in a file is
  not resolved and staged, that file is changed: both sides edited it", and row 13 in the table. The first
  prototype went on working with a conflict in a plugin file, so no note is needed. `plan.md` step 2 stays.
- 2026-12-27, finding 3, `intent.md` *Done when*: the box names each new test, one for each row that had
  none, in place of the one test proposed above. `plan.md` *Tests that prove it* lists them by row.
- 2026-12-27, finding 4, `intent.md` *Done when* and `plan.md` *Tests that prove it*: After was added.
- 2026-12-27, finding 5, `intent.md` *Affected*: Before became After.

The plain copies were changed to match.
