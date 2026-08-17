---
name: architect-feature
description: Design a feature against the Python standards and emit a Markdown blueprint plus a Layer 3 feature rubric with mandatory test case names. Use when starting a new feature, planning an implementation, or when the user asks for an architecture or a feature rubric before any code is written.
---

# Architect a Feature

Produce the two artifacts that everything downstream depends on: a **blueprint** describing the
design, and a **Layer 3 rubric** that makes the feature's invariants gradeable before a line of code
exists.

Read [${CLAUDE_PLUGIN_ROOT}/python/RULES.md](${CLAUDE_PLUGIN_ROOT}/python/RULES.md) and the guides relevant to the
feature's surface area first. The **Defaults** table binds here: do not reach for a repository, a
bus, a container, or a broker without naming the specific signal that justifies it.

## Invocation

Callable by a human or by a project-level agent that supplies domain context the framework cannot
know. Resolve what is missing and state the assumption rather than asking.

| Argument | Default when absent |
|---|---|
| `feature` — the request | Required; ask once if genuinely absent |
| `slug` — kebab-case feature name | Derived from the feature title |
| `layers` — inherited layers to compose on | Every layer declared in the project's `CLAUDE.md` |
| `context` — domain facts | The `### Domain context` block in the project's `CLAUDE.md` |

## Steps

1. **Read the inherited layers, and do not restate them.** L0 and L1 from
   [${CLAUDE_PLUGIN_ROOT}/python/rubrics/](${CLAUDE_PLUGIN_ROOT}/python/rubrics/), L2 from the project's
   declaration. You compose on top of these. Repeating an inherited obligation in Layer 3 creates a
   second source of truth for one invariant, which is how rubrics rot.

2. **Write the blueprint** to `docs/architecture/<slug>.md`. Cover: module layout grouped by domain,
   the async task and error boundaries, the Pydantic models at each trust boundary, the interfaces
   (`Protocol`) for anything that will be injected or faked, and the mechanics of each third-party
   integration.

   **State the trade-off wherever you chose a pattern over the simpler default, or the default over
   a pattern.** Name what you rejected and why. A rejected alternative with no reason attached gets
   re-proposed in three weeks.

3. **Write the Layer 3 rubric** to the project's declared L3 path, from
   [${CLAUDE_PLUGIN_ROOT}/python/templates/L3-feature-rubric.md](${CLAUDE_PLUGIN_ROOT}/python/templates/L3-feature-rubric.md).
   Only invariants **unique to this feature**. Reference inherited obligations by ID in the
   `applies:` line. Every item carries a severity and a verify mode, and must be Pass/Fail decidable
   — if you cannot state the observable condition, it is guidance for the blueprint, not a rubric
   item.

4. **Enumerate the required test cases** inside that rubric: pytest test names plus the key
   assertion each must make. **Mandatory, not suggestions** — L1-13 fails if a named test is
   missing. Cover the happy path and each failure mode the blueprint identifies.

   This step is the point of the whole skill. A model grading its own code with self-written tests
   inherits its own blind spots; test names fixed by the spec before implementation break that
   circularity.

5. **Do not write implementation code**, and do not commit. Leave both artifacts unstaged for the
   human to read.

6. **Report** the two paths written, the patterns chosen with their rejected alternatives, the count
   of L3 items and required tests, and what to run next — implementation, then
   [`rubric-audit`](../rubric-audit/SKILL.md).

## Rules

- **Never edit L0 or L1.** They are the framework's. A feature that seems to need a change there is
  a pull request against the plugin, made deliberately, because it changes the rules for every
  project at once.
- **Never write a Layer 2 item from here.** L2 grows by promotion from real findings —
  [`promote-finding`](../promote-finding/SKILL.md) — not by an architect's speculation.
- **An invariant you cannot make Pass/Fail decidable does not become a rubric item.** Put it in the
  blueprint prose. An undecidable rubric item makes the whole rubric less trustworthy.
