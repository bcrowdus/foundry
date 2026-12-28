# Plan: the repository check requires a new version for a changed plugin

## Files

- `.github/workflows/validate.yml`: the `structure` job checks out with `fetch-depth: 0`, so that
  `origin/main` and its history are there. A comment beside the job's name says that the GitHub setting
  depends on it. The `plugin-manifest` job does not change.
- `scripts/validate_repo.py`: a new `check_plugin_versions()`, called from `main()`, with small helpers
  to run git and to read a version. No new file and no new dependency.
- `tests/test_plugin_versions.py`: new. Loads the script, points its folder settings at a throwaway
  repository with its own `origin`, and runs the new check there.
- `docs/releasing.md`: the check, that the first commit that changes a plugin also raises its version,
  what to do when another branch has taken the version, and the GitHub setting with the same setting on
  another host.
- `AGENTS.md`: under *Before pushing*, that the check compares with the last fetched `main`, so fetch
  first.
- `README.md`: the same step in its list of checks.
- `docs/adr/0015-a-changed-plugin-needs-a-higher-version.md`: the decision, `proposed` until Deploy.

## How the check decides

1. Every plugin's version, changed or not, must match `## Valid input` in `intent.md`. The pattern uses
   `[0-9]`, not `\d`, which also accepts digits from other alphabets. The message for one that does not
   match names its `plugin.json`.
2. Read `origin/main` and the point where the branch left it (`git merge-base origin/main HEAD`,
   with `MERGE_HEAD` added while a merge is not committed). Where either cannot be read:
   fail when the environment variable `CI` is set to anything but `false`,
   otherwise print a note. GitHub sets it to `true`, and other CI runners set it too.
3. A plugin is changed when a file in it differs from **both** that point and `origin/main`. A file that
   is the same as on `main` releases nothing new. The working tree is
   compared, with new files that git does not ignore. A plugin with no files left, not counting files
   git ignores, was removed and is not checked.
4. A changed plugin whose version is not higher than on `origin/main` fails, with a message that names
   the plugin, both versions and its `plugin.json`. With no version there, or
   one that is not valid, there is nothing to compare with and it passes.
5. Print one line naming the `origin/main` commit the versions were compared with.

## Order

1. Fetch the full history in the `structure` job.
2. Add the check, with its tests.
3. Describe it in `docs/releasing.md` and `AGENTS.md`.

## The GitHub setting

Not a commit, and live, so it waits for the person's yes. It is made during Test, once the pull request
is open, its `Repository structure` check is green and the reviews are done, and before the proof,
which reads it. The agent shows this first:

- **Set on `main`:** `Repository structure` is a required check, the branch must be up to date, and the
  owner is bound too (`enforce_admins`). No approving review is required.
- **Also follows:** GitHub refuses a direct push of an unchecked commit to `main`, a force push to it,
  and its deletion.
- **To undo:** `gh api -X DELETE repos/bcrowdus/foundry/branches/main/protection`. There is no
  protection today, so removing it restores what was there.

## Tests that prove it

- Step 1: `grep -q "fetch-depth: 0" .github/workflows/validate.yml`, and the pull request's log.
- Step 2: the ten tests named in `intent.md`. Each part of the version pattern is watched by a test.
  `test_lower_version_fails` checks that the message names all four, because the two versions differ
  there. `test_malformed_version_fails` checks that the message names the file, and refuses `1.9.1٢`
  (an Arabic digit), `01.9.2`, `1.9`, `v1.9.2`, `1.9.2-rc1`, an empty value and `1.9.2` with a line
  break after it. `test_new_and_removed_plugins` leaves an ignored file in the removed plugin's folder,
  and checks that a plugin that lost only its `plugin.json` still fails.
- Step 3: `python3 scripts/validate_repo.py`, which checks the links.
- The setting: its command in `intent.md`.

**Riskiest step: 2.** A wrong idea of "changed" refuses honest commits, in this pipeline's gate too.
The tests for a branch behind `main`, a merge in progress and uncommitted work cover this.

## Risks

- The local result depends on the last fetch, and the gate does not run again on content it has passed.
  A commit can pass against an old `main`. CI compares with the current one, and the setting stops the
  merge.
- The `Repository structure` job is renamed later: the required check would never report and nothing
  could merge. A comment beside the name in the workflow says so.
- The owner is locked out by a broken check: they can turn the setting off.

## Options turned down

- Comparing only with where the branch started: misses a version another branch has taken.
- Comparing only with `origin/main`: flags every branch that is behind.
- Fetching inside the script: a check that uses the network fails offline and is slower at each commit.
- A separate script: the gate, CI and the documents already run `validate_repo.py`.
