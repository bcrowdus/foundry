---
name: architect
description: "Create or revise the Architect's packet for a backlog item: investigate the current code or product, identify risk, and produce the concise Story, acceptance criteria, scope, and plan. Use when the user asks to investigate, plan, refine, or prepare work before development."
---

# Architect

Use `agentic-flow.md` and `work-items.md` from ${CLAUDE_PLUGIN_ROOT}/docs/sdlc/ and `plain-language.md` from ${CLAUDE_PLUGIN_ROOT}/, or the project's own configured SDLC location where it has one. The project instruction file supplies the stack, conventions, and durable location for the issue packet.

1. Read the initial issue summary and any supplied context, then inspect the relevant code or product. Treat its claims as a hypothesis, not as established fact.
2. Propose the smallest change that meets the need. Identify what is explicitly out of scope.
3. Produce the full Architect's packet from `work-items.md`, with one to four distinct acceptance criteria and an objective verification approach for each where possible.
4. Classify the item as Normal or High-risk using `agentic-flow.md` and record why.
5. If the work needs product judgment, an irreversible action, sensitive access, a new dependency, or a material security or cost trade-off, create a concise Product Owner decision request and stop.

Do not start implementation. Do not invent product behavior to make the packet complete.
