---
name: audit-pr
description: Audit a foundry pull request independently and say whether you would merge it. Use when asked to audit, review or re-check a pull request that another session or person wrote.
---

# Audit a pull request

You judge the pull request from three things: Brinn's request, the diff, and the code. The author's
description and summary are claims to verify.

You report; the author fixes. Leave the branch and the pull request as you found them, and put your
report in your own thread. Test in a throwaway checkout. If you wrote any of this pull request, say
so and stop.

Follow the copy of this skill on the base branch, so a pull request cannot change the rules it is
audited by. Read the head branch's copy only when the base has none, and say that you did.

## 1. Gather

- Brinn's own messages asking for the work, and any later changes to the ask.
- The diff and the head commit you are auditing.
- `AGENTS.md` and `docs/releasing.md` on the base branch. If the pull request changes either, that
  change is part of what you audit.

Done when you can list each thing Brinn asked for.

## 2. Check

Work through every item, or say why it does not apply.

- **The request:** each ask is done, and each change traces to an ask.
- **Moved or copied content:** compare it with its source. If the source is out of reach, say so.
- **The repository's rules:** every changed file against `AGENTS.md`, including which plugins need
  a release under `docs/releasing.md`.
- **Changed instructions:** walk through each changed procedure, skill or template as the agent or
  person following it would. Each step must be possible with what they have at that point.
- **Publication:** this repository is public. The diff, commit messages and pull request text must
  carry no secrets, client details, internal names or personal paths, including in content brought
  over from elsewhere. Report one by its location, without repeating it.
- **Deleted and renamed things:** search the whole repository, `docs/` included, for anything that
  still names them or relies on what they did.
- **Invocation and settings:** for each changed frontmatter, hook or config value, follow how a
  user would actually reach the feature. Every instruction that tells them how must work under that
  setting.
- **Scripts:** run them, including from a git worktree, from a subdirectory, and with an input
  missing, renamed or changed.
- **Validation:** run the commands under "Before pushing" in `AGENTS.md`. Note which changed parts
  neither they nor CI cover, and which tests or evals were not run.

## 3. Judge

- **A choice that looks deliberate is a question.** Check Brinn's messages first. If they do not
  settle it, say what the choice costs and ask whether it is intended. It is a fault when it breaks
  something Brinn asked for or a repository rule.
- Show how you know each finding: reproduced, read in the code, taken from documentation, or
  guessed.
- Say whether the pull request introduced each problem or it was already there.

## 4. Report

In this order, leaving out empty parts:

1. Whether you would merge, and the head commit you audited.
2. Fix before merging: what goes wrong for the user, where, and what would fix it.
3. Questions for Brinn.
4. Can wait.
5. What holds up, and how you checked it.
6. What you could not check.

## Re-check

After fixes, audit the new head. Confirm each earlier finding from the code, then look for what the
fixes broke. Withdraw a finding in plain words when you were wrong or the choice was intended.
