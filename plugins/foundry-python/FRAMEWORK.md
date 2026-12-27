# The Framework Contract

What you get by installing the plugin, what your project must supply for it to work, and what your
project may supply to get more out of it.

The organizing principle is the composition root from
[guides/05-di-ioc.md](guides/05-di-ioc.md), applied one level up: **the framework is the library,
your project is the composition root, and the framework never knows who consumes it.** A framework
that globs for `L2-monday-*.md` has taken a dependency on Monday.com. Yours doesn't — every
project-specific fact is *declared* by the project, never discovered by the plugin.

---

## Out of the box

Install the plugin and you have all of this, with no project changes:

| What | Where | Notes |
|---|---|---|
| **16 guides** | [guides/](guides/) | Style, SOLID, patterns, data access, DI, commands, async, testing, FastAPI, messaging, review, tooling, HTTP clients, SQL, command-line tools |
| **Layer 0 rubric** — 20 universal items | [rubrics/L0-universal.md](rubrics/L0-universal.md) | Stack-agnostic; no tool names |
| **Layer 1 rubric** — 31 Python/FastAPI items | [rubrics/L1-python-fastapi.md](rubrics/L1-python-fastapi.md) | Includes the six Pass/Fail-decidable non-negotiables |
| **The ruleset** | [RULES.md](RULES.md) | Precedence, the 12 non-negotiables, the two review modes, defaults with escalation thresholds |
| **Six skills** | [skills/](skills/) | `init-standards`, `architect-feature`, `rubric-audit`, `rubric-remediate`, `promote-finding`, `review-python` |
| **A default agent** | [agents/python-auditor.md](agents/python-auditor.md) | Runs the cycle unattended. Meant to be replaced |
| **Gate config templates** | [templates/](templates/) | ruff + pyright + pytest + coverage, and pre-commit |
| **Rubric templates** | [templates/](templates/) | L2 integration, L3 feature, and the consuming `CLAUDE.md` block |

*Corrected 2026-11-14: this table said 17 Layer 0 items and 25 Layer 1 items. The rubrics had grown to
20 and 31 without the counts here being updated. The guide row also said "15 prose guides"; guide
15 (command-line tools) makes 16.*

**None of it is vendored into your repository except the gate config** — because CI cannot read
plugin files. That is the whole dividing line:

> **Guidance plugs in. Anything a tool executes gets vendored.**

---

## What your project must implement

Three things. `init-standards` writes all of them; this is what it writes and why each is required.

### 1. The `## Python Standards` block in `CLAUDE.md` — required

Template: [templates/consuming-CLAUDE.md](templates/consuming-CLAUDE.md).

Without it the skills fall back to L0 + L1 and say so. With it they know:

| Section | Why the framework cannot infer it |
|---|---|
| **Rubric layers in force** | Which L2/L3 files apply is a decision, not a filename pattern. Declared, never globbed — an undeclared rubric file gets a warning, not silent inclusion |
| **Gate commands** | Every project runs its gate differently. The audit reads this output instead of judging `verify: gate` items by eye |
| **Coverage floor** | Governs L1-14. Defaults to 80 and says so, rather than absorbing an unwanted default silently |
| **Overrides** | The only way to suspend a framework rule. An overridden item reports `OVERRIDDEN` with your reason — never Pass, never Fail |

### 2. Vendored gate config — required

`pyproject.toml` `[tool.*]` sections, merged from the template. `.pre-commit-config.yaml` is copied
only for a project that wants pre-commit. Merged, not replaced: an existing `ruff` select list is a decision someone made, and `init-standards`
reports every difference rather than overwriting it.

Required because nine rubric items are `verify: gate` — L0-08, L0-11, L1-01, L1-02, L1-14, L1-16,
L1-19, L1-20, L1-24 — and one of the gate commands (**Lockfile**) exists only to decide L0-11 and
L1-19. If the gate cannot run, the audit cannot decide them, and an LLM
eyeballing "is coverage ≥ 80%?" is strictly worse than reading `pytest --cov`.

### 3. `rubrics/` and `rubrics/L3/` — required

Empty at first. `architect-feature` writes L3 files here; `promote-finding` writes L2 files here.
`init-standards` deliberately does **not** create a starter L2 file — an empty rubric invites
speculative items, and L2 is supposed to grow from real findings.

---

## What your project may implement

Optional, in rough order of when you'd reach for each.

### Domain context — cheap, high value

Two or three lines in the `### Domain context` block: what an architect or auditor cannot infer from
the code. *"Invoice totals are authoritative from the PDF, never recomputed from line items."* The
framework has no way to know this and will design around it wrongly.

### A Layer 2 rubric — when an integration has bitten you twice

Template: [templates/L2-integration-rubric.md](templates/L2-integration-rubric.md). Don't write it
up front. Let `rubric-audit` report uncovered findings, and promote on the **second** occurrence —
one finding is an incident, two is a pattern, and a rubric that grows on every incident becomes
noise nobody reads.

**When it deserves its own plugin instead:** more than one project consumes the same integration. At
that point the friction of "promote → PR the shared plugin → bump → reinstall" is *correct* friction;
you don't want one project silently changing a rule two others depend on. For a single project that
friction is pure cost — keep it local.

### Project-level agents — the real extension point

This is where a product repo takes ownership. Define agents in `.claude/agents/` that invoke the
framework's skills **with your domain context supplied**:

```
invoice-automation/
  CLAUDE.md                       # the declaration block
  rubrics/
    L2-monday-graphql.md          # promoted findings
    L3/invoice-sync.md            # per feature
  .claude/agents/
    invoice-architect.md          # → architect-feature, + Monday column semantics
    invoice-auditor.md            # → rubric-audit, + how the payment portal actually fails
  .claude/commands/
    ship-feature.md               # sequences the phases for THIS product
```

The framework's [`python-auditor`](agents/python-auditor.md) is a default that works out of the box
and expects to be replaced. Generic judgment is worth less than your specific judgment.

**Reach the framework by invoking skills by name, not by file path.** The plugin's install path is
version-stamped (`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`), so a hardcoded path
breaks on every upgrade. Skill names are the stable contract; the files behind them are
implementation.

> **Measured 2026-08-16 — it does not.** This block previously read *"Unverified … whether it
> expands inside a project's `.claude/agents/` is untested here, and probably doesn't."* It was
> tested, and the hunch was right. `${CLAUDE_PLUGIN_ROOT}` is expanded by the **skill loader**: it
> resolves inside preloaded skill text, and paths taken from there work with the Read tool. It is
> **not** expanded in a project's `.claude/agents/` file, where it stays a literal string — so an
> `@`-import there imports nothing — and it is never expanded inside a tool argument. Generated
> agents therefore carry no Foundry paths at all; see
> the Foundry repository's `FOUNDRY.md` ("Verified mechanics"), which
> does not ship inside an installed plugin.

### Project-level slash commands — sequencing

The framework ships skills, not workflows. How your product sequences design → implement → audit →
remediate → promote is yours: put it in `.claude/commands/ship-feature.md`. The framework
deliberately does not impose an order, because it doesn't know whether you generate locally, review
in the cloud, or gate in CI.

### A CI workflow — when you want the gate enforced, not just run

`init-standards` will generate one on request, running the same commands the declaration names, so
the gate a human runs and the gate CI runs cannot drift.

---

## What the framework will never do

Stated so you can rely on it:

| Never | Why |
|---|---|
| Read a rubric file your project didn't declare | Discovery by filename makes the audit depend on the filesystem instead of on what you agreed to |
| Write to L0 or L1 from a consuming project | Those are shared. Changing them changes every project's rules at once — that is a pull request, made deliberately |
| Promote a finding on its first occurrence | One incident is not a pattern |
| Judge a `verify: gate` item by eye | In either direction — not to fail what the gate passed, not to pass what it failed |
| Say "leave this as-is" during a rubric audit | The tradeoff was decided when the item was written. That phrase belongs to advisory review |
| Mandate during an advisory review | The reviewer doesn't own that tradeoff |
| Commit, push, or open a PR | Every skill in **this component** leaves changes unstaged |
| Invent a rubric item mid-audit | Something no item covers is an uncovered finding, not a Fail |

> **Scope of the never-commit rule, stated 2026-08-16.** The row above previously read *"Every skill
> leaves changes unstaged"* without qualification, which read as a repository-wide promise. It is not
> one, and it never could be: Foundry's SDLC `developer` **agent** commits to a feature branch and
> opens a pull request — that pull request is its durable handoff, and the GitHub-Project pipeline
> cannot function without it. What that agent never does is commit to the default branch or merge
> anything. The never-commit guarantee belongs to the Python component's skills — `rubric-audit`,
> `rubric-remediate`, `promote-finding`, `review-python`, `architect-feature` — and it is unchanged
> for them.

---

## The two review modes

The single most important thing to understand about this framework, because conflating the modes
produces review that mandates what it should suggest and shrugs at what it should block.

| | Advisory review | Rubric audit |
|---|---|---|
| Skill | `review-python` | `rubric-audit` |
| Asks | "Should this change be improved?" | "Does this violate a rule already agreed to?" |
| Source | [guides/11-code-review.md](guides/11-code-review.md) | [rubrics/](rubrics/) |
| Voice | Suggest, never mandate. Always a "Looks Good" | Pass/Fail per item. No diplomacy, no style |
| Can say "leave this as-is" | Yes — often | Never |
| Blocks a merge | No | Yes |

They don't conflict, because they grade different things. Advisory review weighs a tradeoff the
reviewer doesn't own. A rubric audit tests a tradeoff that was already decided when the item was
written.

**The membership test decides where a new rule goes:** if you would ever accept *"leave this
as-is,"* it is a guide rule. Otherwise it is a rubric item. This is why four of the twelve
non-negotiables — guard clauses, single responsibility, meaningful names, small functions — are
deliberately *not* rubric items. They bind when you write code, but they aren't Pass/Fail decidable,
and an invented threshold would make the whole rubric less trustworthy.

---

## Adoption sequence

1. `/plugin install foundry-python` — nothing else changes yet
2. Invoke `init-standards` in your project — writes the declaration, merges the gate config
3. Get the gate green before auditing anything. Premium review attention spent on code that doesn't
   lint is wasted
4. Run `rubric-audit` on a small scope. Expect uncovered findings; that's the flywheel starting
5. Add domain context to the declaration when the audit misses something obvious to you
6. Let L2 grow by promotion. Don't seed it
7. Write your own project agent when the framework's generic judgment starts costing you

Stop at step 4 indefinitely if that's all you need. Nothing after it is required.
