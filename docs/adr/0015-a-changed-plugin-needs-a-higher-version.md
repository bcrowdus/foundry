---
status: proposed
---

# A changed plugin needs a higher version than the one on main

**Date.** Decided 2026-12-27.

**Context.** An installed plugin is updated by its version, so a change released without a new version may never reach an installed copy. Two branches can also take the same new version, and git reports no conflict. A check on each pull request does not stop this alone: its result is not run again when `main` changes, so the second branch can merge on an old green result.

**Decision.** `scripts/validate_repo.py` fails when a branch changes a plugin and its version is not higher than the one on `main`. GitHub merges a pull request into `main` only when that check has passed and the branch is up to date with `main`. This applies to the repository's owner too.

**Why.** Only a rule at the moment of merging stops the second branch before it is released. The check itself uses plain git, so it also works on another host, such as Gitea.

**Turned down.**

- Running the check on `main` after each merge. It finds the problem only after the release.
- Leaving it to the audit. That is the rule as it was, and it depends on a person noticing.
- Letting the owner bypass the setting. The owner merges the pull requests, so the rule would stop nobody.

**Consequences.** When `main` changes, an open pull request must be updated and checked again before it can merge. Nobody can push straight to `main` on GitHub unless the commit has already passed the check. The owner can still turn the setting off in an emergency. The setting is stored on GitHub, not in the repository, so another host needs its own.
