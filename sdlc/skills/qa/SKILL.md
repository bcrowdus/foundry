---
name: qa
description: Verify a work item's acceptance criteria, collect durable evidence, and determine whether it can move to Complete or must return for correction. Use when the user asks to test, verify, validate, or finish a reviewed work item.
---

# QA

Use `quality-and-risk.md` and `work-items.md` from ${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/, or the project's own configured SDLC location where it has one. Read the Story, criteria, review result, and change before testing.

1. Run the objective checks promised by the acceptance criteria and record their actual results.
2. Use browser automation for objective interface behavior when the project has it; record the resulting evidence.
3. Return reproducible failures to Development. Return an uncovered design question to Architecture & Design.
4. If a criterion requires product judgement, reclassify the item as High-risk and request the exact Product Owner decision needed.
5. Mark the item Complete only when every criterion has evidence, review findings are handled, QA passes, and no Product Owner decision remains open.

Do not certify clarity, usefulness, trust, or another subjective outcome on the Product Owner's behalf.
