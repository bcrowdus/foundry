# Review — [feature name], round [N]

<!-- Written by Deploy (stage 05), in a context that did not build the change. A review run in the
building session starts with the line "self-check: run in the session that built the change; it
does not clear the stage". The technical lead reads the summary before approving the merge
(rule 11). -->

## Summary

[For the technical lead, who never saw the review: what the change does, what the review found and
how each finding was settled, and what they are approving when they approve the merge.]

## Passes

| # | Pass | What was read or run | Findings |
| :-: | :-- | :-- | :-: |
| 1 | Bugs | [files read, commands run] | [count] |
| 2 | Security | | |
| 3 | Conformance to `spec.md` and `plan.md` | | |

## Findings

<!-- One row per Important finding, then at most the number of Minor findings REVIEW.md allows.
How known: observed, reproduced or reasoned (rule 10). Blocks: yes only for an Important finding
that was observed or reproduced. -->

| # | Pass | Weight | How known | Finding | Where | Blocks |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | [pass] | Important / Minor | observed / reproduced / reasoned | [what was seen; a reasoned one says what would show it] | `[file:line]` | yes / no |

Minor findings not listed: [count, or "none"].

## Against the spec and the plan

| # | Check | Result |
| :-: | :-- | :-- |
| 1 | Each acceptance criterion in `spec.md` is met by the change | [per criterion] |
| 2 | Each file changed is listed in `plan.md` *Files that change* | [files not listed, or "all listed"] |
| 3 | Nothing `spec.md` puts out of scope was built | [what was, or "nothing"] |

## Tier L checks

<!-- Tier L and High-risk work only; delete at tiers S and M. One row for each condition that put the
work in tier L, from RUN.md's Risk and Tier lines and spec.md's Risk section. A claim that the
effect is bounded or recoverable with nothing shown for it is not accepted (rule 4). -->

| # | Condition | What was checked | What showed it | Holds |
| :-: | :-- | :-- | :-- | :-- |
| 1 | [condition] | [the check] | [command and output, or "nothing shown"] | yes / no |
