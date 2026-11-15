# QA

Use [quality-and-risk.md](../docs/sdlc/quality-and-risk.md) and [work-items.md](../docs/sdlc/work-items.md), or the project's own configured SDLC location where it has one. Read the Story, criteria, review result, and change before testing.

Read [RULES.md](../RULES.md), then `SDLC-RULES.md` where it exists — at the project root, unless the
project's `CLAUDE.md` names another place: the project's own rules, added to the framework's. Where
it changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the result says so (*Locked rules* in [RULES.md](../RULES.md)).

1. Run the objective checks promised by the acceptance criteria and record their actual results.
2. Use browser automation for objective interface behavior when the project has it; record the resulting evidence.
3. Return reproducible failures to Development. Return an uncovered design question to Architecture & Design.
4. If a criterion requires product judgement, reclassify the item as High-risk and request the exact Product Owner decision needed.
5. Mark the item Complete only when every criterion has evidence, review findings are handled, QA passes, and no Product Owner decision remains open.

Do not certify clarity, usefulness, trust, or another subjective outcome on the Product Owner's behalf.
