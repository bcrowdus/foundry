# Release notes — [feature name]

<!-- Written by Deploy (stage 05) once the technical lead has approved the merge. The release
manager and the product owner read the summary before approving production (rules 5, 6 and 11). -->

## Summary

[For the release manager and the product owner, who never saw the run: what goes to production,
what was checked and how, what they are deciding, and each product-judgement criterion the product
owner must answer.]

## What changes

[What a person using the product will see or notice differently. Where nothing is visible, say
what changes behind it.]

## How it was checked

- **Tests:** `04_test/evidence.md`, round [N]: [the result]
- **Review:** `05_deploy/review.md`, round [N]: [the result, and how each finding was settled]

## For the product owner to decide

<!-- Each product-judgement criterion from evidence.md, which the agents did not certify (rule 6).
The product owner's answer goes in RUN.md's Decisions. Write "None." when there are none. -->

| # | Criterion | How to judge it |
| :-: | :-- | :-- |
| 1 | [from spec.md] | [what to look at, and where] |

## Going to production

- **The production step:** [the command or tool the project names under `## Production steps` in
  `FLOW-RULES.md`, or "the project names none"]
- **Run by:** [the person or the deploy job that runs it, after the merge; never the agent that
  prepared this release]
- **How to undo it:** [the project's own rollback step, as it is written down, or "the project
  names none"]
