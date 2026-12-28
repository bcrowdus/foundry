# Playbook audit: drop-001-plugin-version-check

Audited: commit `8871e21`, status Planned, 2026-12-28. Documents: `intent.md` (with `audit: yes`, not
committed yet), `spec.md`, `plan.md`, proposed decision record 0015.

Steps 1 to 5 of the plan are built. This audit is mostly about step 6, which is not. Where a finding says
"tried", it was run in a throwaway clone, with a trial version of step 6 where step 6 was needed.

## Verdict

**Fix first.** Three findings would make the code wrong. Built word for word, step 6 reports a removed
plugin as a failure, which the intent forbids, and two kinds of bad or unusual `plugin.json` still end the
script with a Python error. One more finding is about two sentences in the spec that are not true in one
case. No recommended fix changes a decision you made: each one makes a decision hold, or says it more
exactly. So the drop does not go back to grilling.

## Scale

| # | Handoff | Result | Source (file:line) |
| --- | --- | --- | --- |
| 1 | Intent | Pass | Problem, outcome, affected files, limits and open questions: [intent.md:10](intent.md#L10), [19](intent.md#L19), [33](intent.md#L33), [44](intent.md#L44), [75](intent.md#L75) |
| 2 | Intent to spec | Pass | The rule and the failures the intent points to are there: [spec.md:13](spec.md#L13), [64](spec.md#L64). No open question was left: [intent.md:77](intent.md#L77) |
| 3 | Concerns | Pass | "None": [spec.md:121](spec.md#L121). Checked against the accepted decision records and `AGENTS.md`; no conflict found |
| 4 | Spec to plan | Pass | Files, order, and a test for each row of both tables: [plan.md:3](plan.md#L3), [35](plan.md#L35), [69](plan.md#L69). Findings 2 and 3 each add a test |
| 5 | Plan risks | Pass | Riskiest step, risks and options turned down: [plan.md:115](plan.md#L115), [120](plan.md#L120), [131](plan.md#L131) |
| 6 | An outsider can build it | Partly | Following [plan.md:22](plan.md#L22) word for word fails a test that exists (finding 1) |
| 7 | Rework | 5 and 10 | See *Rework* |
| 8 | Claims about the code | Partly | Two sentences are false in one case: [spec.md:39](spec.md#L39), [113](spec.md#L113) (finding 4). The other claims opened are true |
| 9 | Valid input | Partly | The rule settles each version tried: [intent.md:27](intent.md#L27). The plan does not deliver that answer for a very long number, or for a file that is not a JSON object or not UTF-8 text (findings 2 and 3) |

## How each decision carries through

| # | Intent decision | Spec | Plan step | Done-when box |
| --- | --- | --- | --- | --- |
| 1 | A changed plugin needs a higher version than on `main` | [The rule](spec.md#L13) | 2, 4 | Boxes 1 to 4 |
| 2 | What counts as changed is defined once, in the spec | [The rule](spec.md#L30) and its table | 4 | Boxes 5 to 7, and 12 |
| 3 | A new plugin passes, and a removed one is not checked | [Removed](spec.md#L37), but rule 1 of [When something cannot be read](spec.md#L68) says every version | 2, 6 | Box 8. **Stops partway:** step 6 would break it (finding 1) |
| 4 | Three whole numbers; anything else fails with a message that names the file | [Rule 1](spec.md#L68) | 2, 6 | Box 9. **Stops partway:** findings 2 and 3 |
| 5 | Not being able to read `main` fails in CI and prints a note elsewhere | [Rule 2](spec.md#L70), [CI](spec.md#L42) | 2, 6 | Box 10 |
| 6 | Any other failure is reported and never ends the script | [Rule 3](spec.md#L72) | 6 | Box 13. **Stops partway:** finding 2 |
| 7 | GitHub requires the check and an up-to-date branch, for the owner too | Not in the spec; it is a setting, not code | [The GitHub setting](plan.md#L56) | Box 11 |
| 8 | The check runs at each commit and on each pull request; the first commit that changes a plugin raises its version | [Which version](spec.md#L39) | 1, 2, 3 | Boxes 15 and 16 |
| 9 | Standard library, plain git, no network | [What changes](spec.md#L91) | 2, 4, 6 | None of its own. The script imports only the standard library: [validate_repo.py:11](../../../../scripts/validate_repo.py#L11) |

Nothing in the intent asks for one item: writing the `alternates` line so that git on Windows can read it
([spec.md:103](spec.md#L103)). You accepted it with the spec, and it is one line. Leave it as it is.

## Rework

| # | Count | Commits |
| --- | --- | --- |
| 1 | 5 commits changed the body of `intent.md` after the first spec commit, `776dea0` | `a7d0c38`, `5a13158`, `43b4d19`, `8361511`, `8871e21` |
| 2 | 10 commits to `spec.md` after the first plan commit, `7d9cdee`. The first plan came before there was a spec, so this includes the commit that created it | `776dea0`, `a7d0c38`, `5a13158`, `2ce0e39`, `43b4d19`, `d9c6c0c`, `dc5fd73`, `bdc3eef`, `8361511`, `8871e21` |

## Findings

### Correctness: would make the code wrong

**1. Checking every version first, without git, reports a removed plugin.**

- **Where:** [spec.md:68](spec.md#L68) and [plan.md:22](plan.md#L22).
- **What is wrong:** only git can tell that a plugin was removed. Before git is asked, a removed plugin
  looks like one whose `plugin.json` is missing, and `load_json()` reports that as a failure
  ([validate_repo.py:78](../../../../scripts/validate_repo.py#L78)). Tried: step 6 built word for word
  fails `test_new_and_removed_plugins`
  ([test_plugin_versions.py:359](../../../../tests/test_plugin_versions.py#L359)).
- **Before** (spec, rule 1): "**The form of every version is checked first**, from the files on disk and
  without git. So a badly written version is reported whatever happens next."
- **After:** the same, then: "A plugin with no `plugin.json` on disk has no version to check yet. The
  comparison reports the file as missing, unless the plugin was removed." In the plan, step 1 of *How the
  check decides* starts "First, and without git, the version in every `plugin.json` on disk, changed or
  not, must match".
- **Needed by:** the intent, "A removed plugin is not checked" ([intent.md:50](intent.md#L50)).
- **Cases tried on the new wording:**

  | Case | Should be | Result |
  | --- | --- | --- |
  | Plugin removed, with an ignored file left in its folder | Not reported | Not reported |
  | Only `plugin.json` deleted, other files still there | Reported as missing | Reported as missing |
  | Version `1.9`, and no `main` to read | Reported | Reported |
  | `plugin.json` there but holding `[]` | Not called missing | Not called missing |

  With no `main` and no `plugin.json`, the version check is silent about the file, and
  `check_manifests()` reports it ([validate_repo.py:116](../../../../scripts/validate_repo.py#L116)).
- **Your decision:** yes, question 1.

**2. A very long number is valid, but ends the script.**

- **Where:** [intent.md:29](intent.md#L29), [spec.md:66](spec.md#L66) and [plan.md:44](plan.md#L44).
- **What is wrong:** *Valid input* sets no limit on length, so a number with 5,000 digits is valid. Python
  refuses to turn text of more than 4,300 digits into a number, and raises a `ValueError`. Step 6 catches
  only `GitError` and `OSError`, so the script still ends. Tried on today's code: it stops at
  [validate_repo.py:849](../../../../scripts/validate_repo.py#L849). Nobody will type such a version on
  purpose; it matters because the spec says "The version check never ends the script".
- **Before** (plan, step 6): nothing about it.
- **After**, one more line under step 6: "`version_numbers()` compares each number by how many digits it
  has, then by the digits themselves, and never turns it into a Python number. So a number of any length
  works." Add a 5,000-digit version to `test_higher_version_passes`. Comparing this way is safe because
  leading zeros are already refused.
- **Needed by:** the spec, *When something cannot be read*.
- **Cases tried on the new wording:** 1.10.0 is higher than 1.9.1; 1.9.0 is not higher than 1.9.1; equal
  versions are not higher, 5,000-digit ones included; a 5,000-digit last number is higher than 1.9.1;
  1.10.0 is higher than 1.9 followed by a 5,000-digit number; `01.9.2` is still refused. All gave the
  right answer.
- **Your decision:** yes, question 2.

**3. A `plugin.json` on disk that is not a JSON object, or not UTF-8 text, ends the script.**

- **Where:** [intent.md:31](intent.md#L31) and [plan.md:48](plan.md#L48).
- **What is wrong:** the intent says anything that is not a valid version "fails with a message that names
  the file". The plan covers `[]` only for the file on `main`. Tried on disk with today's code: `[]` and a
  byte that is not UTF-8 each end the script with a Python error that does not name the file. It stops in
  `check_manifests()` ([validate_repo.py:116](../../../../scripts/validate_repo.py#L116)), before the
  version check, so a fix inside the version check would not help. The spec's *Out of scope* leaves out
  files that cannot be *opened*. These can be opened.
- **Before** (plan, step 6): "A `plugin.json` on `main` that is JSON but not an object, such as `[]`,
  counts as having no version."
- **After:** add: "On disk, `load_json()` reports a file that is not a JSON object, or not UTF-8 text, as
  a failure that names it, and returns `None`, as it does for invalid JSON." Add a test for each.
- **Needed by:** the intent, *Valid input*.
- **Cases tried on the new wording:** `[]` and a bad byte are reported by name; an empty file is reported
  as invalid JSON, as today; `{}` gives a failure for its missing version; the four real files pass.
- **Your decision:** yes, question 3.

### Design: unclear or incomplete

**4. The commit hook does not catch every version that differs from the one on disk.**

- **Where:** [spec.md:39](spec.md#L39) and [spec.md:113](spec.md#L113).
- **What is wrong:** git can be told not to look at a file (`assume-unchanged`), and the spec now covers
  that for changed files. The hook finds differences with `git diff`, which leaves such a file out
  ([hook.py:123](../../tools/hook.py#L123)). Tried: with `plugin.json` marked that way, 99.0.0 on disk and
  1.9.1 in git, and another file of the plugin changed and staged, the hook lists nothing and the version
  check passes. The commit would hold 1.9.1. CI catches it, because it reads a fresh checkout.
- **Before:** "The commit hook refuses a commit whose files differ from the ones on disk, so at a commit
  the two are the same." and "The commit hook and CI both cover it."
- **After:** add to the first: "The exception is a `plugin.json` that git was told not to look at. There
  only CI finds the difference." Change the second to: "CI covers it, and so does the commit hook, except
  for a file git was told not to look at."
- **Needed by:** row 8 of the scale: what the documents say about the code has to be true. The rule
  itself, that the version on disk is compared, does not change.
- **Cases checked on the new wording:** a normal `plugin.json` with an edit that is not staged, where the
  hook refuses the commit; one marked `assume-unchanged`, where only CI finds it; a fresh checkout in CI,
  where the file on disk is the one in the commit. The first and third were read in the code, not run.
- **Your decision:** yes, question 4.

### Style: small fixes

**5. *Out of scope* still lists work the spec now includes.**

- **Where:** [spec.md:118](spec.md#L118).
- **What is wrong:** it leaves out "splitting `check_plugin_versions()`", but *What changes* moves the
  comparison to a function of its own ([spec.md:100](spec.md#L100)).
- **Before:** "Findings 7 to 9 of review round 1: splitting `check_plugin_versions()`, an empty version
  that is reported twice, and test helpers that look alike."
- **After:** "Findings 8 and 9 of review round 1: an empty version that is reported twice, and test helpers
  that look alike."
- **Needed by:** the two parts of the spec have to agree.
- **Your decision:** no.

### Fine as it stands

- The rule for what counts as changed, and its table. All 37 tests that exist pass today.
- A failure that is not about finding `main` fails everywhere, not only in CI.
- Catching only `GitError` and `OSError`. Findings 2 and 3 do not need a wider catch, which the plan turned
  down.
- The GitHub setting: what it does, how to undo it, and that it waits for your yes. GitHub answers that
  `main` has no protection today, as the intent says.
- Decision record 0015 matches the intent.

### Not checked

- Git on Windows, and whether the new `alternates` line works there.
- The pull request's log on GitHub, and the GitHub setting once it is made.
- The spec's statements about its own earlier trial runs.
- `test.md` and the earlier audits were not read.

## Decisions for the person

| # | Question | Options | Recommended | Finding |
| --- | --- | --- | --- | --- |
| 1 | When a plugin has no `plugin.json` on disk, may the first check pass over it and leave it to the comparison? | (a) Yes. (b) Report it at once, which also reports a removed plugin and changes your decision that a removed plugin is not checked | (a) | 1 |
| 2 | How should a very long version number be handled? | (a) Accept any length, and compare without turning it into a Python number. (b) Set a limit, such as nine digits, in *Valid input*. That changes what you said is valid, so the drop goes back to grilling | (a) | 2 |
| 3 | Should a `plugin.json` that is not a JSON object, or not UTF-8 text, be reported by name? | (a) Yes, with a small fix in `load_json()`, which other checks use too. (b) No, and list it as out of scope. That adds an exception to *Valid input*, so the drop goes back to grilling | (a) | 3 |
| 4 | Is it enough that only CI catches a version hidden from git with `assume-unchanged`? | (a) Yes, and correct the two sentences. (b) No, and read the version from git, which changes the rule that the one on disk is compared | (a) | 4 |

## Fixes applied

The person said to fix all five, with option (a) for each question.

- 2026-12-28, finding 1, `spec.md` rule 1 and `plan.md` *How the check decides*: Before became After.
- 2026-12-28, finding 2, `plan.md` step 6 and `spec.md` *What changes*: After was added. The test is one of its
  own, `test_very_long_version`, and not part of `test_higher_version_passes`.
- 2026-12-28, finding 3, `plan.md` step 6 and `spec.md` *What changes*: After was added. Trying it showed one
  more case with the same cause: a version written as a bare number of more than 4,300 digits, with no quotes,
  makes Python's JSON reader raise an error that is not a JSON error. It is covered on disk and on `main`.
- 2026-12-28, finding 4, `spec.md` *Which version* and *Out of scope*: After was applied to both sentences.
- 2026-12-28, finding 5, `spec.md` *Out of scope*: Before became After.

`intent.md` *Done when* names the two new tests. The plain copies were changed to match. The fixes to the code
were tried in a throwaway version of the script, where the 37 existing tests passed.
