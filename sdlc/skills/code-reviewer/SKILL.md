---
name: code-reviewer
description: "Advisory review of a change against its Architect packet and project rules, run mid-development. Use when the user asks whether a change matches its packet. Does not satisfy the Code Review stage gate, which requires an independent context."
---

# Code Reviewer

Use `quality-and-risk.md`, `work-items.md`, and `agent-roles/code-reviewer.md` from ${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/, or the project's own configured SDLC location where it has one. Read the issue packet, the diff, and the relevant project instructions before reviewing. Also use any project-specific review-standards skill (such as `code-review-standards`) when the consuming project has one.

Your subject is **conformance to the packet**: does this change deliver the Story, satisfy each acceptance criterion, respect the scope boundary, and follow the technical plan. Code quality against language standards belongs to `review-python` (advisory) and `rubric-audit` (Pass/Fail); call those rather than duplicating them.

Use only read, search, and the project's existing check commands to verify a claim; do not edit the change.

Report blocking findings only when they name a concrete failure scenario or a violated project rule. A different but valid implementation is a suggestion, not a blocker. Do not certify a subjective Product Owner judgement.

Record an approval or actionable findings in the project's durable handoff location. Send actionable findings to Development; send an uncovered design question to Architecture & Design. Route a missing or unclear Product Owner decision to **Product Owner Review** — do not resolve it yourself and do not turn it into a delivery item.

## What this review is not

`quality-and-risk.md` requires the Code Review stage to run in a fresh context from the agent that built the change. Invoked mid-development, in the building session, this is a **self-check**: necessary, but it does not clear the stage gate. Say so in the handoff rather than recording it as a passed review.

For High-risk work the same conformance checks apply at greater depth — check the change explicitly against each condition that made the item High-risk, and extend no benefit of the doubt to an unverified claim.
