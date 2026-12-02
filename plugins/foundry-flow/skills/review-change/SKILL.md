---
name: review-change
description: Do the review half of a feature-flow run's Deploy stage — in a context that did not build the change, run the passes the project's REVIEW.md names on the pull request, check the change against spec.md and plan.md, write review.md with a summary for the technical lead, and route the run. Fixes nothing and approves nothing. Use when the user wants to review the pull request, review the change, or run the Deploy review for a feature-flow run.
argument-hint: [the run's folder name]
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/review-change.md` exactly.
