---
status: proposed
---

# Simpler skills replace the humanizer and the hook-delivered handoff

**Date.** Decided 2026-12-25. Written 2026-12-26.

**Context.** `foundry-productivity` had a humanizer built from many writing rules, and a session handoff delivered by a start-of-session hook.

**Decision.** Replace the humanizer with `in-laymans-terms`, remove `write-for-reader`, and replace the hook with `session-handoff` and `session-handoff-resume`, resumed by session name.

**Why.** From Brinn, 2026-12-26: the humanizer used many tokens to read, was much slower, and lost a side-by-side comparison with `in-laymans-terms`; it also lacked the simple effect of a short public skill, `wait-what`. The new handoff is much simpler and more flexible.

**Turned down.** Keeping the humanizer and the hook.

**Consequences.** Lost with the humanizer: pattern detection, voice matching, the report of remaining patterns and rewriting a file in place. The same change also removed `write-for-reader`, and with it the separate check of drafted text. No reason for removing `write-for-reader` was recorded.

**Sources.** [b0cb4c7](https://github.com/bcrowdus/foundry/commit/b0cb4c7); [PR 11](https://github.com/bcrowdus/foundry/pull/11); Brinn's answers, 2026-12-26.
