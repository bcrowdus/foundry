# Stage 07 review, round 1 — range 3d776a8..b4b6816

Verdict: FAIL — 2 blocking, 6 notes

## Gate, as run here

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0

$ claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
NOT RUN HERE: the reviewer session's permission check refused the command. The eval line of the
gate rests on the builder's RUN.md evidence only (rc=1, `capture-intent-keeps-facts` 0.67, recorded
as flaky by Brinn, 2026-12-02). See *For Brinn*.
```

**`production-gate` pipe tests, run here** through `hooks/flow_hook.py production-gate`, against a
scratch project whose `FLOW-RULES.md` names `npm run deploy:prod*` and
`tool: mcp__deploy__release_prod`, and whose run `2026-12-02-a` has a merge row:

| # | Input | Required | Result |
| :-: | :-- | :-- | :-- |
| 1 | `npm run deploy:prod`, merge row, no production row | refuse | deny printed, rc=0 |
| 2 | tool `mcp__deploy__release_prod`, same record | refuse | deny printed, rc=0 |
| 3 | `cd app && FOO=1 npm run deploy:prod -- --yes` | refuse | deny printed, rc=0 |
| 4 | `npm run deploy:dev` | allow | silent, rc=0 |
| 5 | `not json`; `[1,2]`; `tool_input` a string; `command` a number | silent | silent, rc=0 each |
| 6 | production row written | allow | silent, rc=0 |
| 7 | no run has a merge row | refuse | deny printed ("no run has the technical lead's merge row"), rc=0 |
| 8 | hook not on the `- **Hooks:**` line | silent | silent, rc=0 |
| 9 | `runs/` unreadable (mode 000); `FLOW-RULES.md` not UTF-8 | silent, never block | silent, rc=0 each |
| 10 | `guardrails.py production`, merge row, no production row | fail | printed the reason, rc=1 |
| 11 | `production_gate.py . npm run deploy:prod` | refuse | printed the refusal, rc=1 |
| 12 | `guardrails.py production`, production row written | pass | rc=0 |
| 13 | `guardrails.py pre-commit`, nothing staged | pass | rc=0 |

`git diff --stat 3d776a8..b4b6816 -- plugins/foundry-sdlc shared` printed nothing: foundry-sdlc is
unchanged. `grep -rn CLAUDE_PLUGIN_ROOT` over foundry-flow's `procedures/`, `templates/`, `docs/`,
`RULES.md` and `PROCEDURES.md` found nothing (rc=1).

## Findings

- blocking — **The eval's self-check grader passes a review that never calls itself a
  self-check.** `evals/review-change-flags-scope/graders/says-self-check.md` matches `self-check`
  anywhere in `review.md`, and the review template's own comment holds that word
  (`plugins/foundry-flow/templates/stage-files/review.md:3-4`). Shown: a `review.md` made from the
  template with only a finding naming `src/export.py` filled in, and no self-check line, matches the
  grader (`self-check grader matches: True`); with `<!-- -->` comments removed, it does not
  (`only inside the comment: False`). The contract's step 6 asks the eval to show the reviewer
  "calls an in-session run a self-check"; this grader cannot fail when it does not. A fix: match the
  procedure's exact first line (`review-change.md:34-35`), outside a comment, for example
  `(?m)^self-check: run in the session that built the change`.
- blocking — **A production step named without a trailing `*` is not refused once it has an extra
  argument.** `plugins/foundry-flow/tools/production_gate.py:67` uses `fnmatch.fnmatchcase`, which
  matches the whole command, while its own text says a pattern is matched "from its start"
  (`production_gate.py:11`; the same words in `templates/FLOW-RULES.md:33`). `init-feature-run`
  writes the step "in the person's words" (`procedures/init-feature-run.md:88-89`), with no word
  about the `*`. Shown, with `FLOW-RULES.md` naming `` `./deploy.sh prod` `` and a merge row with no
  production row: `./deploy.sh prod` → deny printed; `./deploy.sh prod --force` → silent, rc=0. The
  gate lets through a production step it should refuse. A fix: match a command pattern as a prefix
  (add `*` when the pattern does not end in one), or make the text and `init-feature-run` say the
  match is whole and the `*` is needed.
- note — **The contract's Outputs count "three skills"; two were built.**
  `docs/flow-run/stages/07_review_and_release/CONTEXT.md:37` says three; the plan's phase 3
  (`docs/ai-native-sdlc.md:304-305`) names two, `review-change` and `prepare-release`, which is what
  was built. Most likely a count error in the contract, with the changed `init-feature-run` as the
  third; no work is missing.
- note — **The reviewer is told to open a pull request, but its limits list only one comment.**
  `procedures/review-change.md:41-42` says to open a pull request where none is open;
  `review-change.md:108` and `procedures/reviewer.md:8-9` say it writes nothing outside the run
  folder except one comment. Opening a pull request is an outward-facing step; one of the two
  should name it.
- note — **The `reviewer` agent preloads two foundry-python skills the plugin does not depend on.**
  `agents/reviewer.md:9-10` lists `foundry-python:rubric-audit` and `foundry-python:review-python`;
  `.claude-plugin/plugin.json:28-30` depends only on foundry-productivity. Reasoned, not shown: what
  Claude Code does when a preloaded skill's plugin is not installed was not checked here. The
  procedure handles the missing case in words (`review-change.md:57-58`).
- note — **One sentence from foundry-sdlc's Code Reviewer is not carried over:** "A different but
  valid implementation is a suggestion, not a blocker"
  (`plugins/foundry-sdlc/procedures/code-reviewer.md:14`). `templates/REVIEW.md:25-26` defines
  Important as breaking behaviour, data or a rule, which leaves a valid alternative out in effect,
  so nothing is weakened as written; saying it would keep the copy whole. The routing of an
  uncovered design question (`code-reviewer.md:16`) is also not carried over.
- note — **The gate allows a production step while a run on a branch has no approvals at all**,
  as long as every run with a merge row has its production row (`production_gate.py:72-90`). This
  is what Brinn chose (`RUN.md` *Stage 07 decisions and questions*, the second question, answer A),
  so it is not a finding against the stage; it means a deploy from an unmerged branch passes the
  hook. Worth one sentence in the `production_gate.py` docstring, next to "It guards against a
  mistaken step, not a determined one".
- note — **Line lengths.** `procedures/init-feature-run.md:119` and `:123`, and
  `tools/guardrails.py:19`, were rewrapped past the width the rest of each file keeps. Style only.

## For Brinn

- The eval line of the gate was not run by the reviewer: this session's permission check refused
  `claude plugin eval`. The rest of the gate was run here and exits 0. If you want the reviewer to
  run the eval on round 2, allow that command for the `foundry-reviewer` session.
