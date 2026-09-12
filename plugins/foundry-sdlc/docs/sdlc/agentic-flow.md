# Agentic flow

## Board stages

```text
Backlog → Architecture & Design → Development → Code Review → QA → Complete
                         ↘ Product Owner Review
```

| Stage | Owner | Exit condition |
|---|---|---|
| **Backlog** | Product Owner or any agent | The item is worth exploring. A title and a sentence are enough. |
| **Architecture & Design** | Architect, then Story Editor | The issue has the packet in `work-items.md` and no unresolved decision requiring the Product Owner. |
| **Development** | Development agent | The change and its objective checks are implemented and self-checked. |
| **Code Review** | Code Review agent in a fresh context | Reported defects are resolved or explicitly returned to Development. |
| **QA** | QA agent | Acceptance criteria have evidence and any applicable interface checks have run. |
| **Complete** | QA agent or project automation | The issue accurately records the completed work and no required Product Owner decision remains. |
| **Product Owner Review** | Product Owner | A High-risk decision, product judgement, or irreversible action is answered and recorded. The item then returns to the stage it was blocked from leaving. |

Do not create a board column for the Story Editor. Editing is part of Architecture & Design, not a separate work queue.

## Normal and High-risk work

Every item begins as **Normal**. The classification describes the *proposed agent action and decision*, not the application's subject matter. A budget, health, or account-management product is not automatically High-risk because its code models sensitive concepts.

An item is **Normal** when the requested behavior and technical boundaries are already clear, the agent works within recorded authority—that is, an already approved, bounded scope for the decision or action—and any live effect or sensitive access uses an already approved, bounded procedure with a credible recovery path. Verification should use synthetic or approved test data whenever practical. For example, implementing and testing a specified budget report against synthetic or approved test data is Normal work.

**Recoverable** means more than being able to revert code. The agent must know the approved rollback or recovery procedure, its scope, and how it restores the affected data, access, or service without creating a new loss or exposure. An irreversible external effect—such as a payment, disclosure, or message already sent—does not become recoverable merely because the code can be changed afterward.

High-risk is also a partial classification—a single item may have Normal and High-risk steps. An item, or a distinct step within it, is **High-risk** when an agent would need to:

- cause or authorize a real-world effect outside a recorded, bounded procedure—such as moving money, changing live user or client data, changing production infrastructure, changing access or authentication, or making an external commitment;
- access, expose, grant, revoke, or retain real sensitive data or privileged production access beyond an already approved, bounded procedure;
- choose a product, policy, security, dependency, or material-cost trade-off for which the issue or existing project rule does not already give a clear answer; or
- proceed without credible evidence that the effect is bounded and recoverable.

Ask in this order:

1. Does the next action affect a live person, system, account, or commitment?
2. If yes: Is it fully bounded by recorded authority and a credible recovery procedure?
3. Does the agent need to choose a product or trade-off with no recorded answer?

Treat it as High-risk if a live effect is not fully bounded, or if question 3 is yes or unknown. Otherwise, keep it Normal.

Normal work proceeds through the agent handoffs without waiting for the Product Owner. High-risk work uses the same stages, but stops at **Product Owner Review** before the risky action, the unbounded decision, or an irreversible release. The Product Owner may approve a bounded procedure once; later work that stays within those recorded limits can be Normal.

If a normal item reveals a High-risk condition, reclassify it and move it to the decision stage. Uncertainty is not permission to guess: the agent records the proposed action, potential effect, known safeguards or recovery path, and the exact decision or authority it needs. It may recommend an option, but the Product Owner decides the missing product intent or authorization.

## Handoff rules

Each role reads the current issue and adds a durable handoff in the issue, pull request, or another project record. A chat transcript alone is not a handoff.

- Agents verify claims against the current code or product rather than trusting the issue blindly.
- Agents may choose implementation details already bounded by the issue.
- Agents do not expand scope. A newly necessary product or design choice returns to Architecture & Design, or to the Product Owner when it is High-risk.
- A reviewer reports concrete defects and failure scenarios, not alternative personal preferences.
- QA distinguishes an objective result from a judgement call. A judgement call makes the item High-risk and is routed to the Product Owner.

## The roles

The role templates are intentionally short and tool-agnostic:

- [Architect](agent-roles/architect.md)
- [Story Editor](agent-roles/story-editor.md)
- [Developer](agent-roles/developer.md)
- [Code Reviewer](agent-roles/code-reviewer.md)
- [QA](agent-roles/qa.md)

A project may use a different model or runtime for each role. The roles describe responsibility and handoff, not a required tool configuration.

---

**Scope:** This document owns the work stages, agent handoffs, and when the Product Owner enters the flow. See [work-items.md](work-items.md) for the issue packet and [quality-and-risk.md](quality-and-risk.md) for verification and completion.
