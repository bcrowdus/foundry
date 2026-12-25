# Pre-flight: what must be verified and fixed before the first test project

Written 2026-08-16, from a full-repo review. This file is a work order: complete it top to
bottom before running any project in [test-project-ideas.md](test-project-ideas.md). Items are
ordered by dependency — the smoke tests in section 2 decide how several later fixes are made, so
do not reorder.

> **Status as of 2026-08-17.** Sections 0–3 are **done**, including 3.10 found after install.
> Section 4 is three-quarters open — its CI item is done. The smoke tests ran headless and are
> recorded in [smoke-test-results.md](smoke-test-results.md) — **M1 failed, M2/M3/M4 passed**, an
> added M5 changed what the M1 remedy had to be, and a post-install re-run found that `Grep` and
> `Glob` do not exist at all. Findings are folded in below, marked **Observed**. All five
> prerequisites are satisfied: committed, pushed, tagged `v1.0.0` then `v1.0.1`, and installed at
> 1.0.1. **The repository is ready for the first test project.**

Ground rules for whoever executes this (human or agent):

- When a fix changes a rule or a documented claim, **date the change and state what the old text
  claimed** — per this repo's own convention (see the L1-02 correction in
  [python/rubrics/L1-python-fastapi.md](../plugins/foundry-python/rubrics/L1-python-fastapi.md) for the model).
- Fix the contradiction at its source. Where two files disagree, the canonical file wins and the
  other is corrected; do not split the difference.
- Run `claude plugin validate . --strict` after every batch of edits.
- Do not commit without the repo owner's go-ahead. Stage and report.

---

## 0. Blocker found on the second pass — the plugin did not validate *(fixed 2026-08-16)*

**Observed.** Before any smoke test could run, `claude plugin validate . --strict` failed:

```
✘ plugins[0] plugin.json → agents: Invalid input
⚠ displayName / homepage / repository: Unknown field
```

`plugin.json`'s `agents` field takes **file paths, not directories** — `skills` accepts directories,
`agents` does not, and nothing in the repo said so. `["./python/agents/"]` is now
`["./python/agents/python-auditor.md"]`. The three warnings were unknown top-level fields in
`marketplace.json` (`displayName`, `homepage`, `repository`), since removed;
`plugins[0].displayName` is valid and was kept. [FOUNDRY.md](../FOUNDRY.md#discovery) documented the
broken form and now documents the working one, with a dated correction.

This item is numbered 0 because it precedes everything: the plugin could not have been installed in
the state this work order was written against. Section 5's "Done means" checkbox for `--strict`
had never passed.

---

## 1. Repository prerequisites (not bugs)

| # | Prerequisite | Why | How | Status |
|---|---|---|---|---|
| 1 | The consolidation changeset is staged but **uncommitted** | Every later fix should be a separate commit on top, or attribution is lost | Owner commits the staged work as the consolidation commit | **Already done** — committed as `91dc820` |
| 2 | The repo is not on GitHub yet (install docs point at `https://github.com/bcrowdus/foundry.git`) | `/plugin marketplace add <URL>` needs the remote; `init-tracker` needs a GitHub repo for the Project board | Push to `bcrowdus/foundry`. Local-only alternative for early smoke tests: `/plugin marketplace add /Users/bcrowdus/source/repos/foundry` or `claude --plugin-dir` | **Already done** — `git ls-remote` returns `91dc820`; local and remote HEAD match |
| 3 | Tag `v1.0.0` after the consolidation commit | [python/README.md](../plugins/foundry-python/README.md#contributing) promises tagged releases; the version pinning story depends on it | `git tag v1.0.0 && git push --tags` (owner) | **Outstanding** — no tags exist. The only open prerequisite |
| 4 | `gh` authenticated **with project scope** | `init-tracker` refuses to run without it | `gh auth status`; if missing: `gh auth refresh -s project` | **Already done** — the `bcrowdus` token carries `project`, `repo`, `workflow` |
| 5 | Claude Code v2.1+ on the machine running the test | Stated floor in [getting-started.md](getting-started.md) | `claude --version` | **Already done** — 2.1.224 |

---

## 2. Smoke tests — run these BEFORE fixing anything in section 3

The entire agent-generation design rests on three platform behaviors this repo asserts but has
never verified. [python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md) itself flags one of them as
"probably doesn't work — don't build on it." Test all three, record the results in a dated
**Verified mechanics** section added to [FOUNDRY.md](../FOUNDRY.md), and then apply the decision
rules below. Several section-3 fixes depend on the outcomes.

Setup: scratch directory outside this repo, plugin installed (local marketplace add is fine),
then `/create-agent architect python "test project"` to produce `.claude/agents/architect.md`.

**M1 — Does `${CLAUDE_PLUGIN_ROOT}` resolve inside a project's `.claude/agents/` file?**
The generated agent's first body line is `@${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/agent-roles/architect.md`.
Invoke the agent and ask it to summarize its role card. If it can, the @-import resolved. Also ask
it to read `${CLAUDE_PLUGIN_ROOT}/python/RULES.md` with its Read tool and report the first heading.

**M2 — Does the `skills:` frontmatter list actually preload skill content into the agent?**
Ask the launched agent what the `architect-feature` procedure requires it to write (blueprint +
Layer 3 rubric). If it answers from content, preloading works. If it says it doesn't know or
tries to look it up, it does not.

**M3 — Does `disallowedTools: Skill` actually deny the Skill tool?**
Ask the agent to invoke the `query-brain` skill. It should be unable to (tool denied), not merely
unwilling.

**M4 — Do generated role agents work as Workflow agent types?**
The test plan's Phase 2 drives the pipeline with Claude Code's Workflow tool, spawning the
generated agents via `agent(prompt, {agentType: 'developer'})`. Verify in the scratch project:
run a trivial one-agent workflow with `agentType` pointing at a generated agent, and check
(a) the agent type resolves at all, (b) its preloaded `skills:` content is present in that path,
and (c) `disallowedTools: Skill` still holds. This is M1–M3 again through the workflow spawn
path, which may behave differently.

**Observed 2026-08-16 — results.** All four ran headless (`claude -p` with `--plugin-dir`), plus an
added **M5**. Full transcripts: [smoke-test-results.md](smoke-test-results.md).

| Test | Result | Consequence |
|---|---|---|
| M1 — `${CLAUDE_PLUGIN_ROOT}` in a project agent | **FAIL** | The `@`-import resolves to nothing and `Read` on such a path errors. Agents generated before the fix ran with **no role card** |
| M2 — `skills:` preloading | **PASS** | Full skill bodies are present in the agent's context. The mechanism is real |
| M3 — `disallowedTools: Skill` | **PASS** | The tool is absent from the agent's schema, not merely discouraged. The "cannot" claim in README/FOUNDRY/getting-started/sdlc RULES stands |
| M4 — Workflow `agentType` | **PASS** | Resolves to the project agent; M2 and M3 both hold on that path. Phase 2 needs no fallback |
| M5 — `${CLAUDE_PLUGIN_ROOT}` inside preloaded **skill** text *(added)* | **PASS** | Paths arrive already expanded and `Read` works on them |

**M5 was added because it changes the M1 remedy.** The rule is: the **skill loader** expands the
variable; the agent-definition loader does not, and no loader expands it inside a tool argument. So
a generated agent needs no inlined quick-reference — it needs *no paths at all*, because everything
except the role card reaches it through a preloaded skill whose text is already resolved. Only the
role card is inlined, since no skill carries it. That is what was implemented; the M1 decision rule
below is left as originally written, and this paragraph supersedes its second sentence.

**Observed — a harness limit that affects the test plan, not the plugin.** A headless session
**cannot write into `.claude/`**: no permission mode and no `Edit(<path>/**)` allow rule covers it.
Also learned in passing — `Write(...)` permission rules are inert, only `Edit(...)` rules match file
writes. Therefore `/init-foundry` and `/create-agent` must be run **interactively** in the test
project, and a Phase 2 workflow cannot regenerate agents. Spawning agents that already exist works
headlessly; M4 proves it.

**Observed — unmeasured, do not build on it.** Under test the architect reported only three tools
(`Read`, `Bash`, `Write`) against six declared in `tools:`. `Grep` and `Glob` were missing. This may
be a headless artifact. Re-check interactively before any role procedure depends on `Grep`/`Glob`.

**Decision rules:**

- **M1 fails** → `create-agent` must stop emitting `@${CLAUDE_PLUGIN_ROOT}` imports and
  `${CLAUDE_PLUGIN_ROOT}` body references in generated agents. Change the skill and all five
  templates so that generation **inlines** the role card content (and, for Python projects, the
  quick-reference section headers with an instruction to ask the user for guide content) into the
  generated file. Do not substitute the resolved absolute install path — it is version-stamped and
  breaks on upgrade ([python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md), "Reach the framework by
  invoking skills by name").
- **M2 fails** → the `skills:` list is decoration; generation must inline each role skill's body
  into the generated agent under a `## Procedures` section.
- **M3 fails** → remove the claim that agents "cannot" reach other skills from
  [README.md](../README.md), [FOUNDRY.md](../FOUNDRY.md), [getting-started.md](getting-started.md),
  [sdlc/RULES.md](../plugins/foundry-sdlc/RULES.md), and the templates; restate it as an instruction the agent is
  told to follow, not a mechanism.
- **M4 fails** → Phase 2 workflows must pass role content via the prompt instead of `agentType`:
  the workflow script reads the generated agent file and inlines its body into the `agent()`
  prompt. Note this in the workflow adapter doc (see
  [test-project-ideas.md](test-project-ideas.md), Phase 2).
- **All pass** → record that in FOUNDRY.md and delete the "Unverified" caveat block in
  [python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md#L119) (dated, stating what it claimed).

---

## 3. Bugs to fix (blocking a clean test)

Ordered by severity. File references use current line numbers.

### 3.1 `quality-and-risk.md` still routes High-risk work to a retired role

[sdlc/docs/sdlc/quality-and-risk.md:13](../plugins/foundry-sdlc/docs/sdlc/quality-and-risk.md#L13) says High-risk
work "routes to a high-risk-reviewer role **instead of** the standard Code Review agent." That
role was retired ([README.md:85](../README.md#L85), [sdlc/RULES.md](../plugins/foundry-sdlc/RULES.md) §3 and §6).
The developer, code-reviewer, and qa skills all instruct agents to read this document, so a
running agent will look for a role that does not exist.

**Fix:** rewrite that paragraph to match sdlc/RULES.md §3 — same reviewer, greater depth, in a
context outside the one that built the change, cross-vendor where available. Date the correction
and state what the old text claimed.

### 3.2 Architect template claims a preload its frontmatter doesn't have

[architect-agent.md.jinja2:57](../plugins/foundry-sdlc/skills/create-agent/templates/architect-agent.md.jinja2#L57)
says "the `rubric-audit` skill is preloaded into this agent." The frontmatter preloads
`architect-feature`, not `rubric-audit` — and [FOUNDRY.md:87](../FOUNDRY.md#L87) confirms the
frontmatter is right. **Fix:** correct the body — the architect's audit-adjacent duty is to design
so the audit will pass, referencing `architect-feature`; the audit itself belongs to the reviewer.

### 3.3 Broken conditional in the architect template's workflow

[architect-agent.md.jinja2:96](../plugins/foundry-sdlc/skills/create-agent/templates/architect-agent.md.jinja2#L96)
renders as "Query decisions Verify Python compliance and" when both flags are true, and as an
empty numbered item when both are false. **Fix:** restructure so the "and" sits between the
clauses, and the item disappears entirely when neither flag is set.

### 3.4 Developer template contradicts itself and the framework on committing

[developer-agent.md.jinja2](../plugins/foundry-sdlc/skills/create-agent/templates/developer-agent.md.jinja2):
line 29 says the skill handles "committing changes," workflow step 5 says "Commit with
description," step 6 says "Leave unstaged." Meanwhile [python/FRAMEWORK.md:150](../plugins/foundry-python/FRAMEWORK.md#L150)
declares every skill leaves changes unstaged.

**Decision needed, then fix:** the GitHub-Project pipeline requires commits on a feature branch to
open a PR. Recommended resolution: the **developer agent commits to a feature branch and opens a
PR** (that is its durable handoff), never touches the default branch, and never merges; the
**python component skills** (audit, remediate, promote) stay never-commit. Update the template to
say exactly that, and add one line to python/FRAMEWORK.md's "will never do" table scoping the
never-commit rule to the python skills.

### 3.5 Shipped gate config fails the shipped rubric

[python/templates/pyproject-tooling.toml:91](../plugins/foundry-python/templates/pyproject-tooling.toml#L91) sets
`typeCheckingMode = "basic"`. [L1-02](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L63) is a **blocker**
requiring `strict` explicitly. A fresh project bootstrapped by `init-standards` fails its own
rubric out of the box — or worse, the audit reads a green basic-mode run and misses the mode
requirement. **Fix:** default the template to `strict` (a greenfield project can and should start
strict); keep the graduated-adoption comments for legacy codebases, inverted (commented `basic`
with a warning that L1-02 will fail until strict). Also make `rubric-audit` check the configured
mode, not just the exit code, when grading L1-02.

### 3.6 Three different Python versions claimed

[python/README.md:218](../plugins/foundry-python/README.md#L218) says 3.10+; the tooling template pins
`py311`/`3.11`; the [L1 header](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L7) says 3.12+.
**Fix:** standardize on **3.12** (the newest claim, and what L1 v2.0.0 already asserts): update
`target-version`, `pythonVersion`, and the README sentence. Date the change in the L1 change log
only if L1 text changes.

### 3.7 Escalation lists in templates drift from the canonical High-risk definition

The architect and code-reviewer templates classify "Architecture violates established patterns"
and "Performance SLA at risk" as High-risk → Product Owner Review
([architect-agent.md.jinja2:103-108](../plugins/foundry-sdlc/skills/create-agent/templates/architect-agent.md.jinja2#L103-L108)).
[agentic-flow.md:30-43](../plugins/foundry-sdlc/docs/sdlc/agentic-flow.md#L30-L43) defines High-risk by real-world
effect, sensitive access, unrecorded trade-offs, and unbounded recovery — a pattern violation
returns to Architecture & Design; it does not gate on the Product Owner. Left as-is, generated
agents over-escalate and the PO Review column becomes the routine approval queue the SDLC
explicitly forbids. **Fix:** replace the templates' escalation lists with the four conditions from
agentic-flow.md, in all five templates.

### 3.8 task-contract example: evidence points at the wrong criterion

[sdlc/docs/sdlc/task-contract.md:54](../plugins/foundry-sdlc/docs/sdlc/task-contract.md#L54) maps
`"criterion": 1` to `test_empty_range`, but the empty-range criterion is #2.
[AGENTS.md](../AGENTS.md) requires schema examples to stay in sync. **Fix:** change to
`"criterion": 2` (and ideally add an evidence entry for criterion 1). Re-validate the JSON.

### 3.9 L1-14 wording promises what the gate cannot measure

[L1-14](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L125) requires coverage "of new or changed code";
the gate command is `--cov-fail-under=80`, which is project-wide, and the audit is forbidden from
judging gate items by eye. **Fix:** reword L1-14 to a project-wide floor (matches the tooling),
with a change-log row stating the old wording. Rejected alternative: adding `diff-cover` to the
gate — more tooling for marginal value at test-project scale; note it as a future option.

---

### Status of 3.1–3.9 — all applied 2026-08-16

Each carries a dated correction in the file it changed, per this work order's ground rules.

| # | What was done | Where |
|---|---|---|
| 3.1 | Paragraph rewritten: High-risk goes to the **same** reviewer at greater depth, cross-vendor where the runtime allows, with the achieved independence recorded in the handoff | [quality-and-risk.md](../plugins/foundry-sdlc/docs/sdlc/quality-and-risk.md) + a correcting row in [sdlc/RULES.md](../plugins/foundry-sdlc/RULES.md) change log, since its earlier row claimed the old text "remains accurate" |
| 3.2 | The false `rubric-audit` preload claim is gone. The architect's duty is now stated as designing so the audit passes and naming the tests it grades; the audit belongs to the reviewer | architect template |
| 3.3 | Conditional restructured. Both-true renders "query recorded decisions **and** verify the design against the Python standards"; neither-true drops the item **and renumbers** — verified by regenerating both variants | architect template (same class of bug found and fixed in the developer and code-reviewer templates) |
| 3.4 | Resolved as recommended: the **developer agent** commits on a feature branch and opens a PR, never touches the default branch, never merges. The Python component's skills stay never-commit, and the scope of that promise is now stated where it is made | developer template, [developer/SKILL.md](../plugins/foundry-sdlc/skills/developer/SKILL.md), [python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md) |
| 3.5 | Template defaults to `typeCheckingMode = "strict"`; the graduated path is inverted into commented guidance that says plainly L1-02 fails until it reads strict. `rubric-audit` now reads the configured mode, not just the exit status | [pyproject-tooling.toml](../plugins/foundry-python/templates/pyproject-tooling.toml), [12-tooling.md](../plugins/foundry-python/guides/12-tooling.md), [rubric-audit](../plugins/foundry-python/skills/rubric-audit/SKILL.md) |
| 3.6 | Standardized on **3.12** — `target-version = "py312"`, `pythonVersion = "3.12"`, CI `python-version: "3.12"`, README corrected. (The owner's machine runs 3.13.3; 3.12 is the declared floor, not the interpreter, and 3.13 satisfies it) | tooling template, tooling guide, [python/README.md](../plugins/foundry-python/README.md) |
| 3.7 | All five templates now carry the four High-risk conditions from [agentic-flow.md](../plugins/foundry-sdlc/docs/sdlc/agentic-flow.md), plus the "recoverable means more than revertible code" clause and an explicit statement that a pattern departure returns to Architecture & Design rather than to the Product Owner | all five templates |
| 3.8 | Evidence array corrected and completed — criterion 1 and criterion 2 each have an entry, and the 1-based indexing is now stated in prose. JSON re-parsed and indices range-checked | [task-contract.md](../plugins/foundry-sdlc/docs/sdlc/task-contract.md) |
| 3.9 | L1-14 reworded to a project-wide floor matching `--cov-fail-under`, with the rejected `diff-cover` alternative recorded. Rubric bumped to v2.0.1 with a change-log row | [L1](../plugins/foundry-python/rubrics/L1-python-fastapi.md) |

**Also fixed, not in the original list** — found while applying the above:

- The M1 remedy across all five templates: role card inlined under `## Role`, every
  `${CLAUDE_PLUGIN_ROOT}` reference removed, and a statement in each agent that its instructions
  arrive through preloaded skills. `create-agent` gained a rule forbidding paths in generated
  agents, and a maintenance note that the role card now lives in two places.
- The **story-editor template contradicted its own role**: its workflow and checklist described
  backlog refinement, writing acceptance criteria, inventing test names, prioritizing, and moving
  items to Ready — none of which the story-editor owns, and several of which its own role card
  forbids. Rewritten to the one thing it owns.
- The **qa template** told the agent to "design test strategy" three lines after saying it does not
  design the test strategy, and asserted a "critical paths 95%+" coverage figure that appears in no
  rubric. Both corrected.

## 4. Non-blocking, fix opportunistically

- The preload/`disallowedTools` mechanism is explained in ~6 places (README, FOUNDRY,
  getting-started, sdlc/RULES, create-agent, every template). After the section-2 results land,
  make [FOUNDRY.md](../FOUNDRY.md#agent-generation) the single full explanation and cut the others
  to one line + link.
- `model: opus` is hardcoded in all five templates and
  [python-auditor.md](../plugins/foundry-python/agents/python-auditor.md). Consider `inherit`, or make it an
  `init-foundry` question.
- ~~Add a minimal CI workflow~~ **Done 2026-08-17.** [.github/workflows/validate.yml](../.github/workflows/validate.yml)
  runs [scripts/validate_repo.py](../scripts/validate_repo.py) on every push and PR: parses the three
  manifests, checks `skills` entries are directories and `agents` entries are files that exist,
  checks every `SKILL.md` has a name matching its directory and no duplicate names, checks each agent
  template keeps `disallowedTools: Skill` and contains no `${CLAUDE_PLUGIN_ROOT}` or `Grep`/`Glob`,
  compiles `task-contract.schema.json` and validates the worked example against it (including the
  1-based evidence index the schema cannot express), and resolves every relative Markdown link
  outside `templates/`. Verified by re-introducing all seven known defects in a scratch copy — the
  script caught every one. `claude plugin validate --strict` runs as a second, advisory job; flip
  its `continue-on-error` once a run confirms the CLI works unauthenticated on a fresh runner.
- Root [RULES.md](../shared/PRECEDENCE.md) claims to add no rules but its Version Management section adds one.
  Soften the claim; keep the rule.
- **`init-standards` should say the gate cannot run yet.** *Observed 2026-08-17 in the spending tracker
  setup.* The skill correctly scopes itself to "only creates things" and leaves the `[project]`
  table and dependency install to the project — it cannot know the dependency manager. But step 2
  tells it to detect the dependency manager and step 7 to report what comes next, and in a
  greenfield repo it found neither a `[project]` table nor any manager, then declared four gate
  commands (`ruff`, `pyright`, `pytest`, coverage) that could not execute: none of those tools were
  installed and there was no package to install. Add one line to step 7's report — name what the
  project still needs before the declared gate will run. Not a defect in what it wrote; a gap in
  what it said.

---

## 5. Done means

- [x] All smoke tests run — four planned plus M5 — results recorded in
      [FOUNDRY.md](../FOUNDRY.md#verified-mechanics) with date, evidence in
      [smoke-test-results.md](smoke-test-results.md)
- [x] Templates rewritten per the M1 decision rule, as amended by M5. M2, M3 and M4 passed, so no
      other rule fired
- [x] Fixes 3.1–3.9 applied, each with a dated correction where a documented claim changed
- [x] `claude plugin validate . --strict` passes *(it did not before fix 0)*
- [x] A fresh generation in a scratch project produces agents with no leftover `{% %}` or `{{ }}`
      markers, no Foundry paths, contiguous numbering, and internally consistent instructions —
      checked on two variants: architect with both optional sections, story-editor with neither
- [x] Changes reported to the owner — not committed

- [x] `git tag v1.0.0` and push it — done 2026-08-17, points at `e523568`
- [x] Install the plugin — done. `foundry@foundry-marketplace` 1.0.0, enabled, 22 skills
- [x] Re-check the role agent's `tools:` list — done, and it found a real defect. See 3.10 below

Outstanding before the test project starts:

- [ ] Reinstall at **1.0.1** so the 3.10 fixes reach the cache — see the note under 3.10
- [ ] Section 4 — untouched, all four items still open

---

### 3.10 `Grep` and `Glob` do not exist in Claude Code 2.1.224 *(found and fixed 2026-08-17)*

**Observed**, post-install, and the reason section 2's "unmeasured" note was worth keeping. A plain
`claude -p` session with no plugin and no settings answered `GREP-ABSENT and GLOB-ABSENT`. All five
templates and `python-auditor` declared both tools — silent dead config, the same class of defect as
the `${CLAUDE_PLUGIN_ROOT}` paths removed in the first pass.

**The blocking case was `story-editor`**, whose declared `Read, Grep, Glob, Edit` left it with
`Read, Edit` — no `Bash`, so it could not run `gh` and could not search. The
`/story-editor <issue>` step in [test-project-ideas.md](test-project-ideas.md) would have failed at
item 1 of the spending tracker.

**Fixed:** `Grep`/`Glob` dropped from all six `tools:` lists; `Bash` added to `story-editor`;
[query-brain](../plugins/foundry-brain/skills/query-brain/SKILL.md) step 1 no longer tells agents to "Grep the
wiki"; [FOUNDRY.md](../FOUNDRY.md#agent-generation) corrected, dated, with what the old text claimed.
Full evidence in [smoke-test-results.md](smoke-test-results.md#1b-post-install-re-run-2026-08-17).

**Version bumped to 1.0.1.** The installed copy is cached at
`~/.claude/plugins/cache/foundry-marketplace/foundry/<version>/`, keyed by the version in
`plugin.json`. Reinstalling without a bump risks serving the stale 1.0.0 tree. Tag `v1.0.1` and
reinstall before running the test project.

**Two post-install results worth recording as passes:** path expansion works from the
version-stamped cache directory, and the plugin agent loads as `foundry:python-auditor`
(`claude plugin details` reporting `Agents (0)` is a CLI display gap, not a load failure).
