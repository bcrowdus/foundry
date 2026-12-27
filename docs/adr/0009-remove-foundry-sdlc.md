---
status: proposed
---

# foundry-sdlc is removed

**Date.** Decided 2026-12-25. Written 2026-12-26.

**Context.** `foundry-sdlc` was kept as a second choice beside `foundry-flow`. The playbook had since been built into a real repository.

**Decision.** Remove `foundry-sdlc`. The removal had not been made when this record was written.

**Why.** From Brinn, 2026-12-26: after building the playbook into a real project, `foundry-sdlc` felt dated and more elaborate than working with AI needs.

**Turned down.** Keeping it as a second choice.

**Consequences.** One delivery flow remains. Nothing depends on the removed plugin. A project using it would need to move. `marketplace.json` still redirects old `foundry` installs to `foundry-sdlc`, which the removal has to handle.

**Sources.** Brinn's answer, 2026-12-26.
