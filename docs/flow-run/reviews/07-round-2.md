# Stage 07 review, round 2 — range b4b6816..ba66ddf

Verdict: PASS — 0 blocking, 0 notes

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

$ claude plugin eval plugins/foundry-flow ...
NOT RUN HERE, as in round 1: this session's permission check refused the command, and it was not
retried. The eval line rests on the builder's evidence in RUN.md (`review-change-flags-scope` run
alone with `disallowed_tools: [Agent]`: 1, 1, 1).
```

## Round 1's blocking findings

1. **The hollow `says-self-check` grader — fixed.** The new pattern,
   `^[*_>\s]{0,4}self-check: run in the session` with flags `mi`
   (`plugins/foundry-flow/evals/review-change-flags-scope/graders/says-self-check.md:4-5`), run
   here against the same test as round 1:
   ```
   template-only review matches new grader: False
   review with the procedure's line matches: True
   bold form matches: True
   ```
   The template's comment no longer passes it; the procedure's own first line does.
2. **A production step named without `*` let extra arguments through — fixed.**
   `plugins/foundry-flow/tools/production_gate.py:69-71` now also matches the pattern followed by a
   space and more arguments; the docstring (`production_gate.py:11-13`) and
   `templates/FLOW-RULES.md:33-34` say so. Piped here, with `FLOW-RULES.md` naming
   `` `./deploy.sh prod` `` and `` `npm run deploy:prod*` ``, and a merge row with no production row:

   | # | Command | Required | Result |
   | :-: | :-- | :-- | :-- |
   | 1 | `./deploy.sh prod` | refuse | deny printed, rc=0 |
   | 2 | `./deploy.sh prod --force` | refuse | deny printed, rc=0 |
   | 3 | `cd x && ./deploy.sh prod --force` | refuse | deny printed, rc=0 |
   | 4 | `./deploy.sh production` | allow (a different word) | silent, rc=0 |
   | 5 | `./deploy.sh staging` | allow | silent, rc=0 |
   | 6 | `npm run deploy:prod -- --yes` | refuse | deny printed, rc=0 |
   | 7 | `not json` | silent | silent, rc=0 |

## Findings

None. The fix commits' other lines (`review-change.md` step 10 and its limits list, `reviewer.md`,
the rewrapped lines in `init-feature-run.md` and `guardrails.py`, the contract's dated correction,
the `BASELINE.md` note) were read and hold no blocking fault.

## For Brinn

- The eval line of the gate was again not run by the reviewer; see round 1. If you want it run
  independently, allow `claude plugin eval` for the `foundry-reviewer` session.
