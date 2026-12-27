---
status: proposed
---

# Brain suggestions go in proposals/, which the digest never reads

**Date.** Decided 2026-08-22. Written 2026-12-26.

**Context.** `consult-brain` offers ideas, and every other part of a brain records what someone said or what happened.

**Decision.** Write suggestions to `proposals/`. The digest never reads it, and only a person promotes a suggestion.

**Why.** Found in the commit message: without this the brain turns its own guesses into recorded fact.

**Turned down.** Putting suggestions in `raw/`, where the next digest would fold them into the wiki as if a person had said them. A proposals section on the wiki page, where unchecked inference could be quoted as current.

**Consequences.** What the person said in a session is captured separately, and has to read on its own.

**Sources.** [a704f80](https://github.com/bcrowdus/foundry/commit/a704f80); [4155541](https://github.com/bcrowdus/foundry/commit/4155541).
