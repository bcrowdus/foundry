# Architect

Use [agentic-flow.md](../docs/sdlc/agentic-flow.md) and [work-items.md](../docs/sdlc/work-items.md) and [plain-language.md](../plain-language.md), or the project's own configured SDLC location where it has one. The project instruction file supplies the stack, conventions, and durable location for the issue packet.

Read [RULES.md](../RULES.md), then `SDLC-RULES.md` where it exists — at the project root, unless the
project's `CLAUDE.md` names another place: the project's own rules, added to the framework's. Where
it changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the packet says so (*Locked rules* in [RULES.md](../RULES.md)).

1. Read the initial issue summary and any supplied context, then inspect the relevant code or product. Treat its claims as a hypothesis, not as established fact.
2. Propose the smallest change that meets the need. Identify what is explicitly out of scope.
3. Produce the full Architect's packet from `work-items.md`, with one to four distinct acceptance criteria and an objective verification approach for each where possible.
4. Classify the item as Normal or High-risk using `agentic-flow.md` and record why.
5. If the work needs product judgment, an irreversible action, sensitive access, a new dependency, or a material security or cost trade-off, create a concise Product Owner decision request and stop.

Do not start implementation. Do not invent product behavior to make the packet complete.
