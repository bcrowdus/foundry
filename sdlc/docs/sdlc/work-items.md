# Work items

## The Architect's packet

The Architect investigates the current code or product, proposes the smallest useful change, and posts this packet before Development begins:

```md
## Story
[Two to four plain-English sentences explaining what changes and why.]

## Acceptance criteria
- [Observable outcome]
- [Observable outcome]
- [Optional distinct edge case or constraint]

## Out of scope
- [What this change deliberately does not include]

## Technical plan
[Short implementation approach, affected areas, and verification approach.]

## Risk and decisions
[Normal or High-risk, the proposed action or decision that sets the classification, its safeguards or recovery path, and any Product Owner decision required.]
```

Aim for two to four acceptance criteria. One is valid when it is honestly the only distinct outcome; do not add filler merely to reach a count. More than four usually means the item should be split.

## Intake template

The included [Work item Issue Form](${CLAUDE_PLUGIN_ROOT}/.github/ISSUE_TEMPLATE/work-item.yml) is intentionally short. It captures only a plain-language summary and any helpful context. The Architect turns that intake into this packet; the person opening an issue does not need to supply a plan or acceptance criteria.

## Write the story for the Product Owner

The **Story** explains behavior and reason in ordinary language. It should not expose internal identifiers, implementation jargon, or the full technical investigation. Apply [plain-language.md](plain-language.md).

After the Architect writes the packet, a Story Editor may polish the Story. The editor may shorten sentences, replace unexplained jargon, clarify who experiences the outcome and why it matters, and flag wording that became ambiguous.

The editor must not change scope, invent a requirement, alter an acceptance criterion, or choose a design. Any such change goes back to the Architect; a High-risk question goes to the Product Owner.

## Acceptance criteria

Each criterion states one distinct outcome. Write the behavior first; technical detail can follow when QA needs it.

Every criterion must say how QA can verify it:

- **Objective:** a test, query, screenshot comparison, browser assertion, or other repeatable pass/fail check can prove it.
- **Product judgement:** it asks whether something is clear, useful, trustworthy, or otherwise subjectively right. This is High-risk and requires a Product Owner decision before completion.

Evidence is not an acceptance criterion. Link the test run, screenshot, recording, or other proof from the issue or pull request after the work is checked.

## Keep work bounded

The technical plan is for the agents; the Story is for a non-technical reader. Both may be brief. If implementation uncovers a change the packet did not cover, return the item to Architecture & Design. Do not quietly add adjacent cleanup or a new product behavior.

---

**Scope:** This document owns the issue packet created in Architecture & Design. See [agentic-flow.md](agentic-flow.md) for board movement and [quality-and-risk.md](quality-and-risk.md) for verification and completion. See [plain-language.md](plain-language.md) for the Story Editor's standards.
