# The repository check requires a new version for a changed plugin

## Problem

Claude Code keeps each installed plugin in a folder that has the version in its name. If a change
reaches `main` and the version stays the same, an installed copy may never get the change.
`docs/releasing.md` says that any changed file in `plugins/<plugin>/` needs a new version. No check
makes sure of this.

There is a second problem. Two branches can both change the version from 1.9.1 to 1.9.2. Git sees the
same edit two times and reports no conflict. The second branch to merge then releases different
content under a version that is already released.

## Outcome

The repository check fails when a branch changes a plugin and the plugin's version is not higher than
its version on `main`. The message gives the plugin, the two versions and the file to edit.

GitHub refuses to merge a pull request into `main` until two things are true: the
`Repository structure` check has passed, and the branch is up to date with `main`. Because of this, two
branches cannot both release the same version.

## Valid input

The input is the `version` in each `plugins/<plugin>/.claude-plugin/plugin.json`. It must be three
whole numbers with dots between them, such as `1.10.0`. Only the digits 0 to 9 are allowed, not digits
from other alphabets. A number must not start with an extra zero, but a single 0 is fine. Nothing may
come before or after the three numbers. The check compares them as numbers, so 1.10.0 is
higher than 1.9.1. Any other form fails, and the message names the file.

## Affected

- `scripts/validate_repo.py`, and new tests in `tests/`.
- `.github/workflows/`, the automated checks on GitHub. Before this drop, they did not download
  `main` or its history, and the new check needs both.
- `docs/releasing.md`, and the parts of `AGENTS.md` and `README.md` that describe the checks.
- Commits. The gate, which is the command that must succeed before a commit, is set in
  `pipelines/flow/flow.json` and runs the same script. So the check applies to commits as well as pull
  requests.
- The settings of the `main` branch on GitHub. Today `main` has no protection.

This work changes no file in `plugins/`, so no plugin needs a release for it.

## Constraints

- **What counts as a changed plugin, and as a removed one:** `spec.md` defines this, under *The rule*.
- **What the version is compared with:** the newest `main` that was fetched, not the `main` that the
  branch started from. This is how the check finds a version that another branch has already used.
- **No file is exempt.** Copies of the files in `shared/` count too (`docs/releasing.md`).
- **New and removed plugins:** a plugin that is not on `main` yet passes, because there is no earlier
  version to compare with. A removed plugin is not checked.
- **When `main` cannot be read:** the automated checks (CI) fail and never pass silently. On a person's
  machine, a note says that versions were not compared, and the other checks still count. `spec.md` says
  when a run is in CI, under *The rule*, and what happens for any other failure, under *When something
  cannot be read*.
- **Standard library only:** the script uses only what comes with Python
  (`docs/adr/0005-standard-library-scripts.md`). It does not use the network. It reads what git has
  already fetched.
- **Any host:** the check uses plain git and nothing that belongs to one hosting service. So it also
  works where the repository is hosted on Gitea.
- **The GitHub setting is a live change outside the repository.** The agent makes it only after the
  person approves that step, and not before this drop's check is on its pull request.
- **Size of the version step:** the check does not judge whether a change is patch, minor or major. The
  audit still does that.

## Terms and decisions

- Decided: a GitHub setting on `main` stops a second branch from releasing a version that is already
  used. It requires the check to pass and the branch to be up to date. Turned down: running the check on
  `main` after each merge, because it finds the problem only after the release. This may get a decision
  record, a short file that says what was decided and why.
- Decided: the setting also applies to the repository's owner. If it did not, the owner could bypass
  it.
- The second round of reviews sent the drop back to the Spec stage. The rule for what counts as a change
  needed a second fix, so `spec.md` now defines it one time.
- The second round of the third set of reviews sent the drop back to the Spec stage again. The rule for a
  folder that git cannot open needed a second fix. The
  person then had the spec cut back to what can happen in this repository. That rule and the one for submodules
  are now out of scope.
- Decided: the check runs at each commit and on each pull request. The first commit that changes a
  plugin also raises its version.

## Open questions

None.

## Done when

Each of these must be true. A command in `intent.md` proves each one, except the last.

- A changed plugin with the same version as `main` fails.
- A changed plugin with a lower version fails.
- A changed plugin with a higher version passes. This includes 1.9.1 to 1.10.0.
- A version that `main` has taken since the branch started fails.
- A branch that is behind `main` and changed no plugin passes.
- A merge of `main` into a branch that changed no plugin passes before the merge is committed.
- The check sees a change that is not committed yet.
- A new plugin passes, and a removed one is not checked.
- A version that is not three whole numbers fails.
- When `main` cannot be read, CI fails, and a person's machine prints a note.
- GitHub requires the check and an up-to-date branch on `main`, for the owner too.
- Each case in the first table in `spec.md` that had no test gives the answer in that table. The check writes
  nothing in `.git`. An open merge does not hide the branch's own change, and does not count a change from
  `main` as the branch's.
- When something cannot be read, the check reports it as the second table in `spec.md` says. It does not
  end the script.
- The fetch line in `README.md` has nothing after it.
- The whole gate passes.
- Checked by hand: on this drop's pull request, the agent reads the `Repository structure` log and sees
  that versions were compared with `main`.
