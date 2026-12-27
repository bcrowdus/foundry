---
status: accepted
---

# Personal brain pages are committed and marked restricted

**Date.** Decided 2026-08-24. Written 2026-12-26.

**Context.** Material a person calls private was routed to a folder git ignores, so it had no backup.

**Decision.** Commit personal pages with `handling-policy: restricted`, which limits how Foundry's skills use them. Keep `raw/local/` for material that cannot enter version control.

**Why.** Found in the commit messages: the ignored folder cannot be recovered. The mark is not called private because it cannot promise secrecy.

**Turned down.** Leaving personal material in the ignored folder. The earlier name, `private: true`.

**Consequences.** Anyone with access to the repository can read a restricted page.

**Sources.** [ca4a6f2](https://github.com/bcrowdus/foundry/commit/ca4a6f2); [e6464c2](https://github.com/bcrowdus/foundry/commit/e6464c2).
