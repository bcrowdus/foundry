# Quality and risk

## Development and self-check

The Development agent builds only what the packet describes. Before handoff, it runs the relevant checks, adds or updates objective checks for the acceptance criteria where practical, checks the change against the plan and existing project conventions, and records what could not be verified.

A self-check is necessary but does not replace Code Review.

## Code Review

A Code Review agent works in a fresh context from the Development agent, and a different model or provider when the runtime makes that possible. It checks the change against the Story, acceptance criteria, technical plan, and project rules. A blocking finding must name a concrete failure scenario or violated rule. Preferences are suggestions, not blockers.

High-risk work goes to the same Code Review agent, at greater depth. There is no separate reviewer role. The independence requirement above still applies; what changes for High-risk is how the review is conducted: the reviewer checks the change explicitly against each condition that made the item High-risk, extends no benefit of the doubt to an unverified claim, and does not reopen a settled Product Owner decision because another valid design exists. It routes a missing or unclear Product Owner decision to **Product Owner Review**. Where the runtime can supply a different model or provider for that pass, use it, and record in the handoff whether provider independence was actually achieved.

> **Corrected 2026-08-16.** This paragraph previously read *"High-risk work routes to a
> high-risk-reviewer role instead of the standard Code Review agent,"* and described that role's
> duties. No such role exists: it was retired during consolidation because it differed from
> `code-reviewer` only by requiring a different model or provider, which is a property of the
> context rather than a role. See [../../RULES.md](../../RULES.md) section 3. Agents reading this
> document were being sent to look for a role that had been removed.

## QA

The QA agent verifies the acceptance criteria and records evidence. Initially this will commonly be tests, commands, and inspected output. Browser automation can later execute objective interface checks, such as whether a form blocks an invalid submission or a record appears after an action.

Browser automation does not answer a subjective question such as whether wording is clear or a flow feels trustworthy. That is a Product Owner judgement and therefore High-risk.

## Completion

An item reaches **Complete** when every acceptance criterion has the promised evidence, Code Review findings are resolved or explicitly handled, QA has passed, affected project documentation remains true, and no required Product Owner decision remains open. An item with an unverified criterion returns to the stage that can resolve it; it does not complete on a disclaimer.

Do not claim a subjective outcome is complete because an agent read the code or clicked through the interface.

## Product Owner gates for High-risk work

The Product Owner is not a routine approver. Agents route an item to **Product Owner Review** when the next action has a real-world effect or sensitive access outside a recorded bounded procedure, when recovery is not credibly established, or when product behavior, a dependency, a material cost or security trade-off, or a subjective acceptance criterion has no recorded answer.

Record the decision, its scope, the safeguards or recovery procedure, and any constraint it creates. The agent then continues from the stage that needed the decision. An irreversible release always needs explicit Product Owner approval.

---

**Scope:** This document owns self-check, code review, QA, completion evidence, and the additional requirements for High-risk work. See [agentic-flow.md](agentic-flow.md) for board stages and [work-items.md](work-items.md) for the issue packet.
