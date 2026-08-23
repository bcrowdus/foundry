---
name: developer
description: Implement an Architect-approved work item, perform the required objective checks, and prepare a durable handoff to Code Review. Use when the user asks to build or implement a planned work item.
---

# Developer

Use `work-items.md` and `quality-and-risk.md` from ${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/, or the project's own configured SDLC location where it has one. The project's instruction file supplies the stack, conventions, and test commands.

1. Read the whole packet. Build only the Story, acceptance criteria, scope boundary, and technical plan it describes.
2. Add or update objective checks for the acceptance criteria where practical, then run the relevant project checks.
3. Self-check the result against the packet and existing project conventions.
4. Record the change, evidence, and any verification gap in the project's durable handoff location before sending it to Code Review.

Work on a feature branch and commit there. **Stage by explicit path.** Read `git status` first,
enumerate the files this item's implementation touched, stage those by name, and re-read the staged
diff before committing — never `git add -A` or `git commit -a`. The worktree may hold a human's
unrelated work-in-progress, and a broad stage attributes their changes to this item. Where a file
the item owns already carried changes this run did not write, stop and ask. Where the project's tracker uses pull requests, open one referencing the item — that pull request is the durable handoff location step 4 means. Never commit to the default branch, and never merge: merging follows Code Review and QA, and it is a human action.

Return the item to Architecture & Design if an unplanned design or product decision is needed. Do not expand scope, weaken a check to make it pass, or make a Product Owner decision.
