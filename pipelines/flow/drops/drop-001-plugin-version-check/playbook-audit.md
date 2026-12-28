# Playbook audit: drop-001-plugin-version-check

Audited: commit `7d9cdee43f939538fde79213dea9612a470b704f`, plus one change not committed yet
(`audit: yes` in `intent.md`), status Planned, 2026-12-27. Documents: `intent.md`, `plan.md`, and the
proposed decision record 0015 (`docs/adr/0015-a-changed-plugin-needs-a-higher-version.md`). There is no
`spec.md`.

## Verdict

**Fix first.** The method for finding a changed plugin is sound, and what the documents say about the
code that exists today is true. Four small gaps need new wording before Build: no Done-when box proves that the
GitHub setting applies to the owner, the plan leaves out what the failure messages say, the version rule
does not say which digits are allowed, and the plan does not say how a removed plugin is recognised.
None of the fixes changes a decision you made.

## Scale

| # | Handoff | Result | Source (file:line) |
| --- | --- | --- | --- |
| 1 | Intent | Pass | `intent.md:10-77` has the problem, outcome, affected parts, constraints and open questions |
| 2 | Intent to spec | no spec | `intent.md:75-77` has no open question to carry forward |
| 3 | Concerns | Pass | No conflict found with the accepted records or `AGENTS.md`, so there was nothing to flag. `plan.md:7-8` keeps to record 0005 (standard library only) |
| 4 | Spec to plan | Partly | Files, order and tests are at `plan.md:3-15`, `31-35` and `50-55`. The owner part of the setting has no proof (finding 1) |
| 5 | Plan risks | Pass | `plan.md:57-74` |
| 6 | An outsider can build it | Partly | `plan.md:19` and `27-28` do not say what the messages hold (finding 2), and `plan.md:23-28` does not cover a removed plugin (finding 4) |
| 7 | Rework | 0 and 0 | No spec was committed, so neither count can start |
| 8 | Claims about the code | Pass | `.github/workflows/validate.yml:11-14` (`structure` job, plain checkout), `scripts/validate_repo.py:820` (`main()`), `pipelines/flow/tools/hook.py:141` (`run_checks`), `docs/releasing.md:8-11`, `pipelines/flow/flow.json:2`. GitHub answered "Branch not protected" and listed no rulesets |
| 9 | Valid input | Partly | `intent.md:29-31` settles two of the three examples tried (finding 3) |

**The examples tried for row 9.** The only input is `version` in each `plugin.json`.

| # | Example | Do the documents settle it? |
| --- | --- | --- |
| 1 | `1.9.1٢`, which ends in an Arabic digit two | No. See finding 3 |
| 2 | `1.9.2` with a line break after it | Yes, refused: "nothing before or after" |
| 3 | A last number that is 5,000 digits long | Yes, accepted: the rule sets no longest length |

## How each decision carries through

| # | Intent decision | Spec | Plan step | Done-when box |
| --- | --- | --- | --- | --- |
| 1 | A changed plugin needs a version higher than on `main` (`intent.md:21-22`) | no spec | Step 2, `plan.md:27` | `intent.md:81-83` |
| 2 | The message names the plugin, both versions and the file (`intent.md:22`) | no spec | **Stops here** (finding 2) | None |
| 3 | A version is three whole numbers, compared as numbers (`intent.md:29-31`) | no spec | Step 2, `plan.md:19`. The message that names the file **stops here** (finding 2) | `intent.md:83`, `89`, but not the message |
| 4 | What counts as changed (`intent.md:46-49`) | no spec | Step 2, `plan.md:23-26` | `intent.md:85-87` |
| 5 | Compare with the newest fetched `main` (`intent.md:50-51`) | no spec | Step 2, `plan.md:20`, `27` | `intent.md:84` |
| 6 | No file is exempt (`intent.md:52`) | no spec | Step 2, `plan.md:23`: any file | None of its own. The plan has no exemption to test |
| 7 | New plugins pass, removed ones are not checked (`intent.md:53-54`) | no spec | Step 2, `plan.md:27-28` for new ones. Removed ones are **missing from the plan** (finding 4) | `intent.md:88` |
| 8 | CI fails when `main` cannot be read, a person's machine prints a note (`intent.md:55-56`) | no spec | Steps 1 and 2, `plan.md:5-6`, `20-22` | `intent.md:90`, `93` |
| 9 | Standard library, no network, plain git (`intent.md:57-60`) | no spec | Step 2, `plan.md:7-8`, `73` | None. A reviewer reads the code for it |
| 10 | GitHub requires the check and an up-to-date branch (`intent.md:68-70`) | no spec | The GitHub setting, `plan.md:43` | `intent.md:91` |
| 11 | Proposed: the setting applies to the owner too (`intent.md:71`) | no spec | The GitHub setting, `plan.md:43-44` | **Stops here** (finding 1) |
| 12 | The setting waits for your yes (`intent.md:61-62`) | no spec | `plan.md:39-41` | None needed: it is a step you answer |
| 13 | The check runs at each commit and pull request, so the first commit that changes a plugin raises its version (`intent.md:72-73`) | no spec | The gate already runs the script. The release guide is not told (finding 5) | `intent.md:92` |
| 14 | The check does not judge patch, minor or major (`intent.md:63-64`) | no spec | Nothing in the plan judges it | None needed |

The plan adds two things that the intent did not ask for. One is a printed line with the `main` commit
used (`plan.md:29`), which the last Done-when box needs. The other is that a plugin passes when the
version on `main` is not valid (`plan.md:27-28`). Both are reasonable.

## Rework

| # | Count | Commits |
| --- | --- | --- |
| 1 | 0 changes to the body of `intent.md` after the first spec commit | There is no spec commit. The plan commit `7d9cdee` did change the body: it made "changed" clearer, updated the note about the owner and added the merge test |
| 2 | 0 commits to `spec.md` after the first plan commit | There is no `spec.md` |

## Findings

### Correctness: would make the code wrong

None.

### Design: unclear or incomplete

**1. Nothing proves that the GitHub setting applies to the owner.**

- **Where:** `intent.md:91`; the promise is at `plan.md:43-44` and in decision record 0015.
- **What is wrong:** the command reads only the required check and the up-to-date rule. If the owner
  part is left off, the box still passes. Record 0015 says that without it "the rule would stop nobody".
- **Before:** ``GitHub requires the check and an up-to-date branch on `main`:
  `gh api repos/bcrowdus/foundry/branches/main/protection/required_status_checks --jq '.strict and (.contexts | index("Repository structure") != null)' | grep -qx true` ``
- **After:** ``GitHub requires the check and an up-to-date branch on `main`, for the owner too:
  `gh api repos/bcrowdus/foundry/branches/main/protection --jq '.required_status_checks.strict and (.required_status_checks.contexts | index("Repository structure") != null) and .enforce_admins.enabled' | grep -qx true` ``
- **Cases tried** on sample answers, with `jq`: all three set gives true. Owner left out, branch not
  required to be up to date, a different check name, and no required check at all each give false.
- **Needed by:** the proposed decision at `intent.md:71`.
- **Your decision?** Yes, the wording of the box. It assumes you accept that the owner is included.

**2. The plan does not say what the failure messages hold, and no Done-when box asks for it.**

- **Where:** `plan.md:19` and `plan.md:27-28`; the promises are at `intent.md:21-22` and `intent.md:31`.
- **What is wrong:** the intent says that one message names the plugin, both versions and the file to
  edit, and that the message for a badly written version names the file. The plan says only that the
  check fails. Someone could leave these out and every box would still pass.
- **Before:** "Every plugin's version, changed or not, must match three whole numbers with no leading
  zeros." and "A changed plugin whose version is not higher than on `origin/main` fails."
- **After:** add to the first: "The message for one that does not match names its `plugin.json`." Change
  the second to: "A changed plugin whose version is not higher than on `origin/main` fails, with a
  message that names the plugin, both versions and its `plugin.json`." Add to *Tests that prove it*:
  "`test_lower_version_fails` checks that the message names all four, because the two versions differ
  there. `test_malformed_version_fails` checks that the message names the file."
- **Cases tried** by reading the new wording: a lower version (all four named), the same version (all
  four named, and the two versions are equal, so this test could not show that one is missing), a badly
  written version (only the file is named), and a new plugin that is not on `main` (passes, so no
  message). Each comes out as the intent says.
- **Needed by:** the Outcome and *Valid input* in `intent.md`.
- **Your decision?** Yes, a small one: accept the added sentences.

**3. The version rule does not say which digits are allowed.**

- **Where:** `intent.md:29-31`, *Valid input*.
- **What is wrong:** "whole numbers" does not say whether digits from other alphabets count. This
  matters because the usual Python pattern for a digit, `\d`, accepts them. With it, `1.9.1٢` was
  accepted and its last number was read as 12.
- **Before:** "three whole numbers joined by dots, with no leading zeros and nothing before or after,
  such as `1.10.0`."
- **After:** "three whole numbers joined by dots, written only with the digits 0 to 9, with no leading
  zeros (a single 0 is fine) and nothing before or after, such as `1.10.0`."
- **Cases tried** with a pattern that follows the new wording. Allowed: `1.10.0`, `0.1.0`, `1.9.1`.
  Refused: `1.9.1٢`, `01.9.2`, `1.9`, `v1.9.2`, `1.9.2-rc1`, an empty value, and `1.9.2` with a line
  break after it. Each came out right.
- **Needed by:** step 4 of the audit, which asks that valid input is settled.
- **Your decision?** Yes: which digits are valid.

**4. The plan does not say how the check knows that a plugin was removed.**

- **Where:** `plan.md:23-28`; the promise is at `intent.md:53-54`.
- **What is wrong:** the files of a removed plugin differ from both points, so by `plan.md:23` the
  plugin counts as changed. It has no version left to compare, and the plan does not say what happens.
- **Before:** nothing in the plan.
- **After:** add to step 3 of *How the check decides*: "A plugin with no files left, not counting files
  git ignores, was removed and is not checked."
- **Cases tried** in a temporary repository. All files deleted, with an ignored `__pycache__` folder left
  behind: not checked. One file deleted and the rest kept: still checked. Only `plugin.json` deleted:
  still checked, and it fails because there is no version. "The folder is gone" would be the wrong rule,
  because the ignored files keep the folder there in the first case.
- **Needed by:** `intent.md:53-54`.
- **Your decision?** Yes, a small one: accept the added sentence.

### Style: small fixes

**5. Two small things are decided but missing from the plan's file list.**

- **Where:** `plan.md:5-6` and `plan.md:11-12`.
- **What is wrong:** the comment beside the job name is promised only under *Risks* (`plan.md:65-66`).
  The rule that the first commit raises the version (`intent.md:72-73`) is not in the list for
  `docs/releasing.md`, whose step 1 says only to raise it "in the branch" (`docs/releasing.md:30`).
- **Before:** "The `plugin-manifest` job does not change." and "`docs/releasing.md`: the check, what to
  do when another branch has taken the version, ..."
- **After:** "A comment beside the job's name says that the GitHub setting depends on it. The
  `plugin-manifest` job does not change." and "`docs/releasing.md`: the check, that the first commit
  that changes a plugin also raises its version, what to do when another branch has taken the
  version, ..."
- **Needed by:** `intent.md:72-73` and `plan.md:65-66`.
- **Your decision?** No.

A fix to `intent.md` or `plan.md` also needs its plain copy rewritten.

### Fine as it stands

- **The rule for "changed".** I repeated it in a temporary repository. With a branch behind `main`, and
  again with a merge of `main` not committed, only the plugin that the branch itself changed differed
  from both points.
- **Old results on a person's machine.** The gate does skip content it has already passed, as
  `plan.md:62-64` says, and the GitHub setting covers that.
- **Tests that make their own repositories.** The commit hook removes git's own variables before it runs
  the gate (`run_gate`, `pipelines/flow/tools/hook.py:85-92`), so these tests will not touch this
  repository.
- **A very long version number.** The rule accepts it. For Build: Python's `int()` stops with an error
  above 4,300 digits. No real version is near that, so I recommend no new rule.

### Not checked

- That the full download on GitHub makes `origin/main` available. The last Done-when box checks it on
  the real pull request.
- What GitHub does once the setting is on, such as refusing a direct push. I changed no setting.
- The new check and its ten tests, which do not exist yet.
- The plain copies, which the audit steps say not to read. I saw them when I listed the drop's folder,
  and used nothing from them.

## Decisions for the person

| # | Question | Options | Recommended | Finding |
| --- | --- | --- | --- | --- |
| 1 | Should the proof also check that the GitHub setting applies to you, the owner? | Yes, use the new command. Or no, and trust the step that sets it | Yes. Without it, the setting could miss the one person who merges | 1 |
| 2 | Should the plan say what the failure messages hold, and test them? | Yes, add the sentences. Or leave it to Build | Yes. The intent already promises it | 2 |
| 3 | Which digits may a version use? | Only 0 to 9. Or digits from any alphabet | Only 0 to 9 | 3 |
| 4 | When does a plugin count as removed? | When it has no files left, not counting ignored ones. Or when its folder is gone | When it has no files left. Ignored files can keep the folder there | 4 |

## Fixes applied

The person said to fix all five, with the GitHub setting applying to the owner too. The old and new
wording of each is under its finding above, as **Before** and **After**; only a difference from that is
described here.

- 2026-12-27, finding 1, `intent.md` *Done when*: Before became After. In *Terms and decisions*,
  "Proposed in `plan.md`: the setting also binds the repository's owner" became "Decided: the setting
  also binds the repository's owner".
- 2026-12-27, finding 2, `plan.md` *How the check decides* 1 and 4, and *Tests that prove it*: After
  was added.
- 2026-12-27, finding 3, `intent.md` *Valid input*: Before became After. In `plan.md` *How the check
  decides* 1, "must match three whole numbers with no leading zeros" became "must match `## Valid input`
  in `intent.md`", with the pattern `[0-9]`. *Tests that prove it* lists the refused examples.
- 2026-12-27, finding 4, `plan.md` *How the check decides* 3: After was added. *Tests that prove it*
  says that its test leaves an ignored file behind, and that a plugin that lost only its `plugin.json`
  still fails.
- 2026-12-27, finding 5, `plan.md` *Files*: Before became After.

`intent-plain.md` and `plan-plain.md` were changed to match.
