# Architect a Feature

Produce the two artifacts that everything downstream depends on: a **blueprint** describing the
design, and a **Layer 3 rubric** that makes the feature's invariants gradeable before a line of code
exists.

Read [RULES.md](../RULES.md) and the guides relevant to the
feature's surface area first. The **Defaults** table binds here: do not reach for a repository, a
bus, a container, or a broker without naming the specific signal that justifies it.

Then read `PYTHON-RULES.md` where it exists — at the project root, unless the project's
`CLAUDE.md` names another place: the project's own rules, added to the framework's. Where it
changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the report says so (*Locked rules* in [RULES.md](../RULES.md)).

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
   [rubrics/](../rubrics/), L2 from the project's
   declaration. You compose on top of these. Repeating an inherited obligation in Layer 3 creates a
   second source of truth for one invariant, which is how rubrics rot.

2. **Write the blueprint** to `docs/architecture/<slug>.md`. Cover: module layout grouped by domain,
   the async task and error boundaries, the Pydantic models at each trust boundary, the interfaces
   (`Protocol`) for anything that will be injected or faked, and the mechanics of each third-party
   integration. For each input the feature reads, say what goes in and what should come out, taking
   it from the request or a spec where they say. List the edge cases you noticed and left without a
   test.

   **State the trade-off wherever you chose a pattern over the simpler default, or the default over
   a pattern.** Name what you rejected and why. A rejected alternative with no reason attached gets
   re-proposed in three weeks.

3. **Write the Layer 3 rubric** to the project's declared L3 path, from
   [templates/L3-feature-rubric.md](../templates/L3-feature-rubric.md).
   Only invariants **unique to this feature**. Reference inherited obligations by ID in the
   `applies:` line. Every item carries a severity and a verify mode, and must be Pass/Fail decidable
   — if you cannot state the observable condition, it is guidance for the blueprint, not a rubric
   item. The limit in step 4 holds here too: write an item about an edge case only where the case is
   likely or could do serious harm.

4. **Enumerate the required test cases** inside that rubric: pytest test names plus the key
   assertion each must make. **Mandatory, not suggestions** — L1-13 fails if a named test is
   missing. Name the tests of the expected inputs and outputs first. Then name a failure mode only
   where it is likely or could do serious harm, as *What to Test* in
   [guides/08-testing.md](../guides/08-testing.md#what-to-test) says. Note every other edge case in
   the blueprint, with no test. A test that an inherited item requires is named either way.

   This step is the point of the whole skill. A model grading its own code with self-written tests
   inherits its own blind spots; test names fixed by the spec before implementation break that
   circularity.

5. **Do not write implementation code**, and do not commit. Leave both artifacts unstaged for the
   human to read.

6. **Report** the two paths written, the patterns chosen with their rejected alternatives, the count
   of L3 items and required tests, the edge cases left without a test, and what to run next —
   implementation, then [`rubric-audit`](rubric-audit.md). Put first each edge case that could do
   serious harm, with how likely it is and your recommendation, whether or not it has a test: the
   person decides it.

## Rules

- **Never edit L0 or L1.** They are the framework's. A feature that seems to need a change there is
  a pull request against the plugin, made deliberately, because it changes the rules for every
  project at once.
- **Never write a Layer 2 item from here.** L2 grows by promotion from real findings —
  [`promote-finding`](promote-finding.md) — not by an architect's speculation.
- **An invariant you cannot make Pass/Fail decidable does not become a rubric item.** Put it in the
  blueprint's written explanation. An undecidable rubric item makes the whole rubric less trustworthy.
