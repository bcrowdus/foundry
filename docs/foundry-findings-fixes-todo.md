# Foundry findings — fix plan and TODO

**Created:** 2026-08-23
**Source:** [foundry-review-and-test-projects.md](foundry-review-and-test-projects.md), "Findings and
recommended fixes"
**Repository state:** `1.3.0` at commit `e43976f`

Every finding below was re-checked against the files before it was planned. Where the review's claim
was confirmed, the verifying file and line is cited. No finding was found to be wrong.

**Status:** Phases 1 and 2 are **complete** (2026-08-23). Completed steps are marked `[x]`; the
Summary table carries a Status column per finding.

## Decisions recorded

| # | Decision | Date | Reason |
|---|---|---|---|
| 1 | `${CLAUDE_PLUGIN_ROOT}/<path>` is confined to the **adapter layer** — `*/skills/`, `*/agents/`, `.claude-plugin/`. Portable files link repository-relative, enforced by `validate_repo.py` | 2026-08-23 | The repository must be able to become runtime-agnostic. A portable file carrying a Claude-only variable is dead text in Claude and unusable elsewhere. See [AGENTS.md](../AGENTS.md) |
| 2 | Undecidable `verify: gate` items are **split**, never reclassified. The mechanical half keeps its ID and gate verdict; the judged half becomes a new item | 2026-08-23 | A blocker that silently degrades to a judgement call loses the property that made it a rubric item |
| 3 | The Streamlit boundary is a **declared audit scope**, not a new rubric layer and not a new pillar | 2026-08-23 | UI is not a fourth kind of concern; it is the same stack rubric over narrower paths. The layer split has a cost and a trigger — see "The UI question" below |
| 4 | A brain skill **detects and reports** a missing declared directory; it never repairs silently. `init-brain` writes `.gitkeep` placeholders | 2026-08-23 | One place owns detection. A skill asked to answer a question must not quietly change the brain's shape, and a validator that edits what it validates makes its own next report untrustworthy |
| 5 | Foundry **may ship executable code** — standard library only, with prompt-side instructions that still work where it cannot run | 2026-08-23 | A script runs under any agent runtime; a skill runs only under Claude Code. For the agent-agnostic goal, an executable is the more portable artifact, not the compromise |

## The UI question — Streamlit, Next.js, and whether UI is a fourth pillar

**Short answer: keep Streamlit for the pilot, and do not make UI a fourth pillar.**

The three pillars are *kinds of concern* — durable knowledge, language standards, delivery process.
UI is not a fourth kind. It is another instance of the second one. The structure that already
anticipates this is in [L1's header](../python/rubrics/L1-python-fastapi.md): *"A future Next.js or
C# adoption gets its own Layer 1 file; this one never mixes stacks."* The Python pillar is really a
**stack** pillar whose first stack happens to be Python. A TypeScript adoption adds
`typescript/` alongside `python/`, with its own L1 and its own gate — sibling stacks, not sub-pillars
under a UI umbrella.

Streamlit is not a second stack at all. It is Python, so it lives inside the Python pillar as a
scope, which is what Phase 1 implemented.

| Choice | For the pilot | Verdict |
|---|---|---|
| **Streamlit** | One language, one gate, one rubric. The UI stays a thin client over the API, which is the boundary the audit scope assumes | **Pick this.** The pilot's question is whether Foundry works, not whether you can learn a front-end stack at the same time |
| **Next.js** | A second language, a second toolchain (`tsc`, eslint, vitest), a second L1 rubric to author, and a second gate for CI. All of it invented rather than exercised | Defer. It is the right *second* stack, and a bad *first* pilot variable |
| **Another Python UI** (NiceGUI, Reflex, FastHTML) | Same language, but a smaller ecosystem and less settled idiom than Streamlit | Only if Streamlit's rerun model becomes the obstacle in practice |

**When to revisit.** Split L1 into composable layers (Python core / FastAPI / UI) when the exception
list for a scope grows past roughly three items — that is the point where "L1 with exceptions" stops
describing the code honestly. Adding a `typescript/` stack pillar is a separate trigger: a project
that genuinely needs a browser application, not a dashboard.

Coming from C#: the closest analogy is that L0 is your `.editorconfig` plus architecture rules, L1 is
the stack-specific analyzer ruleset, and an audit scope is what you would express in C# as applying a
different ruleset to a different project in the same solution.

---

## Summary

| # | Finding | Status | Phase | Fixable here? | Decision |
|---:|---|---|---|---|---|
| 8 | Stale setup documentation | ✅ Done — `ff2dd0e` | 1 | Yes | — |
| 7 | Dead paths in copied/read documents | ✅ Done — `ff2dd0e` | 1 | Yes | Answered: adapter/portable tiers |
| 9 | Incomplete greenfield setup reported as complete | ✅ Done — `ff2dd0e` | 1 | Yes | — |
| 3 | Streamlit applicability boundary | ✅ Done — `ff2dd0e` | 1 | Yes | Answered: declared audit scopes |
| 2 | `verify: gate` items not decidable from gate output | ✅ Done — `ff2dd0e` | 1 | Yes | Answered: split, never reclassify |
| 6 | Commits not limited to owned files | ✅ Done — Phase 2 | 2 | Yes | — |
| 5 | Brain structure lost on fresh clone | ✅ Done — Phase 2 | 2 | Yes | Answered: detect and report |
| 4 | Task contract accepts invalid states | ✅ Done — Phase 2 | 2 | Yes | Answered: executables allowed |
| 11 | `model: opus` hardcoded in six agents | ⬜ Not started | 3 | Yes | **Open** — is the default "inherit"? |
| 12 | No consuming-project doctor or fixture | ⬜ Not started | 3 | Yes | **Open** — scope |
| 15 | Descriptive plugin-root mentions in governance docs | ⬜ Not started | 3 | Yes | **Open** — does `*/RULES.md` join the portable set? |
| 10 | Generated-agent rendering is model-interpreted | ⬜ Not started | 3 | Yes — unblocked by the executables decision | Answered |
| 1 | Release version and installed-cache integrity | ⛔ Blocked | 4 | Version bump only | **Open** — release timing |
| 14 | Plugin-agent path expansion unproven | ⛔ Blocked on your smoke test | 4 | The workaround, not the proof | — |
| 13 | `claude plugin validate --strict` not a hard gate | ⛔ Blocked on CI evidence | 4 | No | — |

**Legend:** ✅ done and pushed · 🔨 in progress this session · ⬜ ready, not started · ⛔ blocked on
something outside this repository. Individual steps are checkboxes within each finding: `[x]` done,
`[ ]` outstanding.

Phase 1 is the pilot blocker set. Phase 4 items depend on running something this session cannot run.

---

## Phase 1 — before the pilot

### 8. Reconcile stale setup documentation — mechanical

**Verified.** [docs/getting-started.md:18](getting-started.md#L18) says 22 skills;
[README.md:24](../README.md#L24) says "Twenty-two skills and one agent." The manifest registry lists
25 (10 brain, 6 Python, 9 SDLC). [docs/getting-started.md:71](getting-started.md#L71) says the
generated agent "keeps `Read`, `Grep`, `Glob`", which contradicts
[scripts/validate_repo.py:137-139](../scripts/validate_repo.py#L137-L139), where declaring either
`Grep` or `Glob` in a template is a hard validation failure.
[sdlc/README.md:62](../sdlc/README.md#L62) makes "copy or mount `docs/sdlc/`" the ordinary setup step;
[sdlc/skills/init-foundry/SKILL.md:96-99](../sdlc/skills/init-foundry/SKILL.md#L96-L99) says the docs
stay in the plugin and a pinned copy is the exception.

- [x] Correct both skill counts to 25 and list the ten brain skills including `upgrade-brain` and
      `consult-brain`.
- [x] Rewrite the Getting Started tool sentence to name the tools the templates actually declare.
- [x] Reframe [sdlc/README.md:62](../sdlc/README.md#L62) as the legacy/pinned alternative, pointing at
      `init-foundry` as the ordinary path.
- [x] Add a skill-count check to `validate_repo.py` so the number cannot drift again: count
      `*/SKILL.md` under the declared skill directories and assert every prose count matches.

**Done when:** the count check fails if a skill is added without touching the README.

### 7. Correct dead or unreliable paths — mechanical, one open choice

**Verified, all four.**

| Location | Problem | Fix |
|---|---|---|
| [python/templates/L2-integration-rubric.md:11](../python/templates/L2-integration-rubric.md#L11) | `${CLAUDE_PLUGIN_ROOT}` link survives the copy into a project rubric | Replace the link with plain text naming the plugin file — see the open question below |
| [python/templates/L3-feature-rubric.md:7](../python/templates/L3-feature-rubric.md#L7) | Links `../docs/architecture/`, but the file lands in `rubrics/L3/` per [init-standards:40](../python/skills/init-standards/SKILL.md#L40) while the blueprint lands in `docs/architecture/` per [architect-feature:35](../python/skills/architect-feature/SKILL.md#L35) | `../../docs/architecture/` |
| [brain/migrations/1-to-2.md:27](../brain/migrations/1-to-2.md#L27) | Plugin-root path inside a document read by the `Read` tool, where no expansion happens ([smoke-test-results.md:200-201](smoke-test-results.md#L200-L201)) | Repo-relative `../templates/consuming-CLAUDE.md` |
| [work-items.md:30](../sdlc/docs/sdlc/work-items.md#L30), [tracker-adapter.md:29](../sdlc/docs/sdlc/tracker-adapter.md#L29) | Same — dead text when read as Markdown | Repo-relative `../../../.github/ISSUE_TEMPLATE/work-item.yml` |

- [x] Apply the three repo-relative rewrites. They then fall under the existing link checker at
      [validate_repo.py:186-199](../scripts/validate_repo.py#L186-L199) at no extra cost.
- [x] Decide and apply the L2 template fix.
- [x] Extend the link checker to `templates/`, resolving each template's links against its *declared
      destination* rather than its own directory. The current code skips `templates/` entirely
      ([validate_repo.py:189](../scripts/validate_repo.py#L189)), which is exactly why the L3 defect
      survived.

**Resolved 2026-08-23 — the fix generalized into an architectural boundary.** The question asked was
broader than four links: if `${CLAUDE_PLUGIN_ROOT}` can appear anywhere, the repository can never
become runtime-agnostic. The answer now lives in [AGENTS.md](../AGENTS.md) as a two-tier rule —
**adapter** files (`*/skills/`, `*/agents/`, `.claude-plugin/`) may use the variable and generally
must; **portable** files (`python/guides/`, `python/rubrics/`, `python/templates/`,
`brain/templates/`, `brain/migrations/`, `brain/prompts/`, `sdlc/docs/`) may not use it as a path and
link repository-relative instead. `check_portability()` in `validate_repo.py` enforces it.

The rejected alternative: having `init-standards` substitute a resolved absolute path at copy time.
The installed cache path contains the plugin version (`.../foundry/1.0.0/...` in
[smoke-test-results.md:147](smoke-test-results.md#L147)), so a baked absolute path breaks on the next
upgrade.

**Still open — finding 15 below.** Descriptive mentions of the variable remain in `RULES.md`,
`python/CLAUDE.md`, `python/FRAMEWORK.md`, `brain/README.md`, and `sdlc/RULES.md`. The enforced rule
deliberately allows a bare mention in prose and forbids only a path, so these pass today.

### 9. Report incomplete greenfield Python setup honestly — text only

**Verified.** [init-standards:53-57](../python/skills/init-standards/SKILL.md#L53-L57) reports the
gate commands written into the declaration and immediately points at `architect-feature` and
`rubric-audit`. Nothing checks that a `[project]` table, dependency manager, lockfile, package, or
gate tool exists first.

- [x] Add a detection step: `[project]` table present, lockfile present, `ruff`/`pyright`/`pytest`
      importable, a package directory at the detected source root.
- [x] Extend step 7 to print the outstanding prerequisites as a checklist and to state plainly that
      the declared gate cannot run yet where any are missing.
- [x] Keep the existing boundary — name what is missing, never choose the dependency manager.

### 3. Define the Streamlit applicability boundary — needs a decision

**Verified.** The string "streamlit" appears nowhere in `python/`, `sdlc/`, `brain/`, or the README.
The layer model at [python/rubrics/README.md:55](../python/rubrics/README.md#L55) has no
path-scoping field; `applies:` is a cross-reference between rubric items
([README.md:45](../python/rubrics/README.md#L45)), not a file selector. So an L1 audit of a
FastAPI + Streamlit repo has no legitimate way to exempt the UI package today.

Two ways to fix it, and they are not exclusive:

| Option | What it is | Cost | Verdict |
|---|---|---|---|
| A | Document the boundary: the consuming project's `CLAUDE.md` declares audit scopes (FastAPI paths get L0+L1; Streamlit paths get L0 plus named L1 exceptions with reasons), and `rubric-audit` reads it | Small — prose in the rubric README, the consuming-CLAUDE template, and `rubric-audit` | **Do this now.** It unblocks the pilot |
| B | Add a real `applies_to:` path-glob field per rubric layer, or split L1 into Python-core / FastAPI / Streamlit stack layers | Large — schema change, audit change, migration of the L1 file | Defer until a second stack proves the shape |

- [x] Add a "Scope" subsection to [python/rubrics/README.md](../python/rubrics/README.md) defining
      audit scopes and the rule that a synchronous-I/O exception is written down with a concrete reason.
- [x] Add a scope block to [python/templates/consuming-CLAUDE.md](../python/templates/consuming-CLAUDE.md)
      and have `init-standards` fill it in.
- [x] Add a step to `rubric-audit`: read the declared scopes, state which scope each audited path
      falls in, and never silently apply an out-of-scope item.
- [x] Record option B as a deliberately deferred enhancement with its trigger — a second stack.

**Built:** an `### Audit scopes` table in
[python/templates/consuming-CLAUDE.md](../python/templates/consuming-CLAUDE.md), a
[How scope is decided](../python/rubrics/README.md) section carrying the reference architecture, a
new step 2 in [rubric-audit](../python/skills/rubric-audit/SKILL.md) that grades each file against
its own scope and names the paths it did **not** audit, and a pointer in L1's header saying a second
kind of Python is not a second stack. Option B's trigger is recorded: an exception list past roughly
three items.

### 2. Split the undecidable `verify: gate` items — needs a per-item decision

**Verified, all five.** The vocabulary is `gate` / `test` / `review`
([python/rubrics/README.md:55-64](../python/rubrics/README.md#L55-L64)), and `verify: gate` means the
audit reads tool output rather than code.

| Item | Text that the gate cannot decide | Proposed split |
|---|---|---|
| [L0-08](../python/rubrics/L0-universal.md#L73) | "covering the happy path and each failure mode named in the feature's Layer 3 rubric" | `L0-08` stays `gate` for "tests run green"; new `L0-08b` `verify: test` for L3 failure-mode coverage |
| [L0-11](../python/rubrics/L0-universal.md#L85) | "lockfile committed to the repository" — the declared gate has no repo-state check | Reclassify to `review`, or add a deterministic lockfile check the audit consumes |
| [L1-02](../python/rubrics/L1-python-fastapi.md#L63) | "Any use of `typing.Any` carries a justification comment on the same line" — pyright does not check this and the ruff template ignores `ANN401` | `L1-02` stays `gate` for strict pyright; new `L1-02b` `verify: review` for the `Any` justification |
| [L1-13](../python/rubrics/L1-python-fastapi.md#L120) | Exact L3 test names *and* mocked boundaries | Split: names → `test`; mocked boundaries and no live network → `review` |
| [L1-16](../python/rubrics/L1-python-fastapi.md#L140) | Module-level logger and deferred `%s` formatting | `gate` for `print()` (ruff catches it); `review` for the logger and formatting halves |
| [L1-19](../python/rubrics/L1-python-fastapi.md#L154) | Lockfile committed — same gap as L0-11 | Follow whatever L0-11 does |

- [x] Decide per item: split, reclassify, or add a repository check.
- [x] Apply, bumping the L0 and L1 layer versions and adding change-log rows. **Do not reuse or
      renumber existing IDs** — the L1 file states IDs are stable across conversions
      ([L1:52](../python/rubrics/L1-python-fastapi.md#L52)), so new obligations get suffixed or new IDs.
- [x] Until this lands, make `rubric-audit` report the undecidable portion `UNVERIFIED`. The rule
      already exists at [rubric-audit:128](../python/skills/rubric-audit/SKILL.md#L128); what is
      missing is naming these specific items so the model does not read a green gate as a Pass.
- [x] Add a `validate_repo.py` check that no rubric item marked `verify: gate` names an obligation
      outside the declared gate commands, to the extent that is mechanically detectable.

**Done — every item split, none reclassified, none renumbered.** L0 is now v1.2.0 and L1 v2.1.0, each
with a change-log row stating what moved and why.

| Was | Kept its ID as | New item |
|---|---|---|
| L0-08 gate — tests plus every named failure mode | L0-08 `gate` — tests exist and pass | **L0-18** `test` — a test per named failure mode |
| L0-11 gate — lockfile committed | L0-11 `gate`, decided by the new **Lockfile** gate command | — |
| L1-02 gate — strict pyright plus justified `Any` | L1-02 `gate` — strict pyright | **L1-26** `review` — justified `Any` |
| L1-13 gate — named tests plus mocked boundaries | L1-13 **`test`** — named tests exist and assert what they claim | **L1-27** `review` — mocked boundaries, no live network |
| L1-16 gate — logger, deferred formatting, no `print()` | L1-16 `gate` — no `print()` (ruff `T20` decides it) | **L1-28** `review` — module loggers, deferred formatting |
| L1-19 gate — locked environment | L1-19 `gate`, same **Lockfile** command | — |

The lockfile gap is closed by a **repository-state gate command** rather than by downgrading the
items: the consuming project declares `git ls-files --error-unmatch <lockfile>`, and `rubric-audit`
reports both items `UNVERIFIED` where no such command is declared — never a Pass inferred from a
lockfile seen on disk. [FRAMEWORK.md](../python/FRAMEWORK.md) now says nine gate items, not ten.

---

## Phase 2 — hardening

### 6. Limit brain and developer commits to owned files — rules text, no decision

**Verified.** [digest-brain:49-51](../brain/skills/digest-brain/SKILL.md#L49-L51),
[upgrade-brain:42-45](../brain/skills/upgrade-brain/SKILL.md#L42-L45), and
[developer:15](../sdlc/skills/developer/SKILL.md#L15) all commit. None instructs the agent to inspect
dirty state first or to stage only owned paths. `upgrade-brain` comes closest — it requires one
reviewable diff — but that is about diff shape, not about which files entered it.

- [x] Write the invariant once: inspect `git status` first; enumerate the exact paths this operation
      owns; stage those paths only, never `git add -A` or `git add .`; re-read the staged diff before
      committing; where an owned path already carried unrelated uncommitted changes, stop and report
      rather than committing them.
- [x] Put it in [RULES.md](../RULES.md) so all three components inherit it, and reference it by name
      from the three skills.
- [x] Add a `validate_repo.py` check that never lets a broad stage instruction into any document —
      the whole-worktree forms of `git add` and `git commit`.

**Done.** The invariant is stated as `brain/RULES.md` **rule 29** and again in `sdlc/RULES.md` for
the Developer — not in the root `RULES.md`, because [AGENTS.md](../AGENTS.md) forbids putting
component rules there and the root file's own scope line says it adds no rules of its own. Both
components write to the same worktree, so both carry it. The three skills that commit —
[digest-brain](../brain/skills/digest-brain/SKILL.md),
[upgrade-brain](../brain/skills/upgrade-brain/SKILL.md),
[developer](../sdlc/skills/developer/SKILL.md) — now say to read `git status` first, stage by
explicit path, and re-read the staged diff.

`check_commit_scope()` enforces both halves: no document may instruct a whole-worktree stage, and
every skill that commits must carry the invariant rather than merely omitting the broad form.

**It found a live false positive worth recording:** `python/README.md` runs
`git add .standards/python`, which stages one explicit path and is correct. Substring matching
flagged it because the bare-dot form is a prefix of that path. The check matches whole
arguments now.

### 5. Preserve initialized brain structure across a fresh clone — needs a decision

**Verified.** [init-brain:45-49](../brain/skills/init-brain/SKILL.md#L45-L49) writes the `raw/` and
`wiki/` READMEs **only** for a plain-language register and explicitly skips them for a technical one.
Git stores no empty directories, so a technical brain's declared structure does not survive a clone
while the `CLAUDE.md` declaration does.

| Option | Trade-off |
|---|---|
| A — write `.gitkeep` in each declared directory | Trivial, invisible, conventional. Adds a file the skill's own reasoning ("an unread README is one more file to keep true") does not object to, because nobody reads a `.gitkeep` |
| B — every brain skill repairs a missing declared directory and reports the repair | More robust, and covers directories deleted later. Spreads the same logic across nine skills |

**Recommendation: both, A first.** A closes the clone hole immediately at near-zero cost; B belongs
in `validate-brain` rather than in all nine skills — one place that detects and reports, with repair
offered rather than performed silently.

- [x] Add `.gitkeep` creation to `init-brain` for the technical register.
- [x] Add a missing-declared-directory check to `validate-brain`, reporting rather than repairing.
- [x] Decide whether any skill may create a missing directory on the spot, or whether all of them
      stop and point at `validate-brain`. **Decided: detect and report, never silent repair.**

**Done.** [init-brain step 3](../brain/skills/init-brain/SKILL.md) writes an empty `.gitkeep` in
`raw/`, `wiki/`, and `archive/` where the project is in a git working tree, so the declared structure
survives a clone. [validate-brain step 1](../brain/skills/validate-brain/SKILL.md) names any missing
declared folder, says the repair is safe and empty, and leaves it to the human — the skill stays
read-only.

### 4. Strengthen the task contract — needs a decision on validator ownership

**Verified, all four holes** in
[task-contract.schema.json](../sdlc/docs/sdlc/task-contract.schema.json): no
`additionalProperties: false` at any level, so `statte` passes; `risk_reason` has no `minLength`, so
High-risk work passes with `""`; `product_owner_decision` has no `required`, so `{}` satisfies the
`state: product_owner_decision` conditional; and nothing constrains `state: complete`.

Mechanically expressible in JSON Schema:

- [x] `additionalProperties: false` on the root and on every nested object.
- [x] `minLength: 1` on `risk_reason`, `review.reviewer`, `evidence[].location`,
      `product_owner_decision.*`.
- [x] `required` on `product_owner_decision` (`question`, `status`) and on `review`.
- [x] A conditional for `state: complete`: `review.status` must be `passed`, and no acceptance
      criterion may be `unverified` or `failing`.

Not expressible cleanly — needs a small semantic validator:

- [x] Evidence-to-criterion completeness: every objectively-verified criterion has at least one
      evidence entry, and every `evidence[].criterion` is in range. The in-range half already exists
      for the doc example at [validate_repo.py:172-178](../scripts/validate_repo.py#L172-L178) —
      it needs to become a reusable check, not one hard-wired to the example.
- [x] Legitimate state transitions: which prior state each state may be reached from.

**Resolved: option (a).** [sdlc/tools/validate_task_contract.py](../sdlc/tools/validate_task_contract.py)
is standard-library Python with no JSON Schema import, so it runs under any agent runtime or none.
The contract exists for machine consumers, so its check has to be runnable by them.

**Both halves verified.** The schema now rejects every hole the review found — a `statte` typo, an
empty `risk_reason` on High-risk work, an empty `product_owner_decision` object at that gate, and
`complete` with an unverified criterion or a review that is not `passed`. The script decides the
five rules a schema cannot state cleanly: evidence pointing at a criterion that exists, every
objectively-verified criterion carrying evidence at Complete, a High-risk item recording how its
decision resolved, an open decision holding the item at its gate, and whether a state was reached by
a legitimate route.

`check_contract_schema()` imports the script and runs it against the documented example, so a syntax
error or a stdlib violation fails CI. It also asserts the transition table names every state the
schema allows — otherwise a new state would be silently treated as reachable from nothing.

---

## Phase 3 — enhancements

### 11. Make model choice a project decision — needs a decision on the default

**Verified.** `model: opus` is hardcoded in all five templates and in
[python-auditor.md:4](../python/agents/python-auditor.md#L4).

- [ ] Decide the default: omit `model:` entirely so the agent inherits the session model, or keep an
      explicit value. Inheriting is the cheaper default and the one a project can override.
- [ ] Add a model question to `init-foundry`, with an optional per-role mapping.
- [ ] Have `create-agent` render the frontmatter line only where a model was chosen.
- [ ] Add a note where Code Review independence is described: independence is a *separate context*,
      not a *different model label*. Nothing in the repo currently confuses the two — this is
      pre-emptive, and worth one sentence.
- [ ] Confirm against Claude Code's agent frontmatter that an omitted `model:` inherits rather than
      falling back to a fixed default. **Unverified — I did not check this.**

### 12. Add a consuming-project doctor and fixture — needs a scope decision

Net-new feature, no defect blocking it. The review's proposed check list is sound and every item on
it is read-only.

- [ ] Decide the name: `doctor-foundry` reads as diagnostic; `validate-foundry` collides
      conceptually with `validate-brain` and `validate_repo.py`. I would use `doctor-foundry`.
- [ ] Build it strictly read-only — report and recommend, never repair. Repair belongs to the `init-*`
      skills that own each artifact.
- [ ] Add the minimal consuming-project fixture under a clearly non-product path, and a CI job that
      runs initialization against it and asserts the artifacts survive a fresh clone. That fixture is
      what would have caught finding 5.

Sequence this after Phase 1 and 2 — the doctor's value depends on knowing what "correct" is, and
findings 2, 3, 4, and 5 are still changing that definition.

### 10. Make generated-agent rendering deterministic — partly fixable, needs a decision

**Verified.** [create-agent:12](../sdlc/skills/create-agent/SKILL.md#L12) says outright: "You render
the template yourself — there is no Jinja2 engine."

Split this finding in two, because the halves have very different costs:

| Half | Fixable here? | Notes |
|---|---|---|
| Snapshot tests over the 20 combinations | **Yes** | Needs a renderer to produce the snapshots — see below |
| A packaged renderer | **Yes, but it is a change of kind** | The plugin currently ships prompts and config only. A renderer means shipping executable code plus a runtime assumption (Python 3 and a template engine, or a hand-written substitution routine with no dependency) |

**Open question, and the one I would most want answered before starting:** should Foundry ship
executable code that agents invoke? Finding 4's semantic validator asks the same question. Answering
it once, deliberately, is better than answering it twice by accident.

If the answer is no, the fallback that captures most of the value: keep model rendering, add a
`validate_repo.py` check that every template's conditionals and skill lists are structurally sound,
and add a post-generation self-check to `create-agent` — valid YAML, no `{{`/`{%` markers, no
`CLAUDE_PLUGIN_ROOT`, role card and template section in sync. Some of that already exists for the
templates at [validate_repo.py:118-146](../scripts/validate_repo.py#L118-L146); none of it exists for
the *rendered output* in a consuming project, which is where the defect would actually appear.

- [ ] Answer the executable-code question.
- [ ] Add rendered-output checks to `create-agent` regardless of the answer.
- [ ] Add role-card/template synchronization to `validate_repo.py` — the duty is currently manual and
      documented only as a note at [create-agent:97-99](../sdlc/skills/create-agent/SKILL.md#L97-L99).

---

## Phase 4 — cannot be completed in this session

These need something run outside a repository edit. Each has a piece I can do and a piece I cannot.

### 1. Release version and installed-cache integrity

**Verified.** [plugin.json:4](../.claude-plugin/plugin.json#L4) and
[marketplace.json:4](../.claude-plugin/marketplace.json#L4) both declare `1.3.0`. `git tag` lists only
`v1.0.0` and `v1.0.1` — no `v1.2.0` or `v1.3.0`.

| Step | Who |
|---|---|
| Bump both manifests to `1.3.1` (or higher if Phase 1–3 changes warrant a minor bump) | Me, on request |
| `git tag v1.3.1` and push | **You** — I do not tag, commit, or push unasked |
| Install into a clean cache and repeat the installed-copy smoke checks | **You** — requires an interactive Claude session against the installed plugin |

**Recommendation on sequencing:** bump last, after Phases 1–3 land, so one version covers the whole
fix set. If the pilot starts before that, cut `1.3.1` with Phase 1 only and `1.4.0` afterward.

Worth adding while we are here:

- [ ] A release checklist in the repo — bump both manifests, run `validate_repo.py`, tag, clean-cache
      install, smoke check — since the same class of defect has now occurred twice (1.0.0→1.0.1, and
      this).

### 14. Prove the plugin-owned auditor's path behavior

**Verified.** [python-auditor.md:7-8](../python/agents/python-auditor.md#L7-L8) contains a direct
`${CLAUDE_PLUGIN_ROOT}` link. The smoke evidence covers two cases and not this one:
[smoke-test-results.md:57](smoke-test-results.md#L57) records expansion **failing** in a project-local
agent definition, [line 61](smoke-test-results.md#L61) records it **passing** in preloaded skill text,
and [lines 132-133](smoke-test-results.md#L132-L133) conclude "the skill loader expands the variable;
the agent-definition loader does not." A *plugin-owned* agent body is a third case, untested. The
existing evidence points toward failure.

- [ ] **You:** run one installed-copy smoke test — ask `foundry:python-auditor` to read its Python
      rules and report the resolved path. I can write the exact prompt and the results-table row.
- [ ] **Me, and arguably regardless of the outcome:** remove the direct path dependency. If the
      agent-definition loader is what runs, the path is dead text today. Preloading an entry skill —
      the mechanism already proven to work — is strictly safer than a path that may or may not expand.

**Recommendation:** do the fix first and treat the smoke test as confirmation rather than a
prerequisite. The fix is cheap and the current state is probably broken.

### 13. Turn strict plugin validation into a hard CI gate

**Verified, and correctly blocked.** [validate.yml:23-28](../.github/workflows/validate.yml#L23-L28)
carries `continue-on-error: true` with a comment stating exactly why: `claude plugin validate` may
require a signed-in session in a fresh runner, and the comment names its own release condition —
"flip `continue-on-error` to false once a run confirms this works unauthenticated."

Flipping the flag is a one-line change. Deciding it is safe is not something this session can do: it
needs the output of an actual GitHub Actions run on a runner with no Claude credentials.

- [ ] **You:** check a recent workflow run's `plugin-manifest` job. `gh run list` and
      `gh run view --log` will show whether the step passed or failed on authentication.
- [ ] **Me, once that output exists:** flip the flag, or record the negative result in the comment so
      the next person does not re-investigate.

Leave it advisory until then. Making it blocking on an assumption would break `main` for everyone.

---

### 15. Sweep the descriptive `${CLAUDE_PLUGIN_ROOT}` mentions — **new, from the Phase 1 decision**

The adapter/portable rule enforced in Phase 1 forbids the variable **as a path** in portable files.
It deliberately allows a bare mention in prose, which is why these still pass:

| File | What it says | Portable? |
|---|---|---|
| [RULES.md:26-28](../RULES.md#L26-L28) | A table of component paths written as `${CLAUDE_PLUGIN_ROOT}/brain/` etc. | Yes — another runtime would consume the precedence chain |
| [sdlc/RULES.md:8](../sdlc/RULES.md#L8) | Where the SDLC docs live | Yes |
| [sdlc/RULES.md:82,84](../sdlc/RULES.md#L82-L84) | Change-log rows recording a Claude-specific defect | The rows are history — rewriting them destroys the record |
| [python/RULES.md:7](../python/RULES.md#L7) | "In a skill, reach them through `${CLAUDE_PLUGIN_ROOT}`" | Prose about the adapter; arguably correct where it is |
| [python/CLAUDE.md:17](../python/CLAUDE.md#L17), [python/FRAMEWORK.md:121](../python/FRAMEWORK.md#L121), [brain/README.md:75](../brain/README.md#L75) | Explaining the binding | Packaging documentation |

**Recommendation:** rewrite only [RULES.md:26-28](../RULES.md#L26-L28) and
[sdlc/RULES.md:8](../sdlc/RULES.md#L8), which are operative paths in governance documents another
runtime would read. Leave the change-log rows and the explanatory prose — a change log is a record,
and a sentence explaining the Claude binding is exactly where the binding *should* be described.

- [ ] Decide whether `*/RULES.md` joins the enforced portable set once those two are rewritten.

## Decisions needed from you

| # | Question | Blocks |
|---:|---|---|
| 1 | May Foundry ship executable code that agents or consumers invoke — a template renderer, a semantic contract validator — or does it stay prompts-and-config? | Findings 4 and 10 |
| — | *Answered 2026-08-23:* finding 2 splits rather than reclassifies; finding 3 uses declared audit scopes; finding 7 becomes the adapter/portable boundary | — |
| 7 | For finding 15, does `*/RULES.md` join the enforced portable set? | Finding 15 |
| 4 | For finding 11, is the default "omit `model:` and inherit"? | Finding 11 |
| 5 | For finding 5, may a brain skill create a missing declared directory on the spot, or must it stop and report? | Finding 5 |
| 6 | Cut `1.3.1` with Phase 1 only so the pilot can start, or hold one release for Phases 1–3? | Finding 1 |

## What I cannot do, and why

| # | Item | Reason | What I can do instead |
|---:|---|---|---|
| 13 | Make strict validation blocking | Needs the result of a real unauthenticated CI run | Prepare the change; flip it when you paste the run output |
| 14 | Prove plugin-agent path expansion | Needs an interactive session against the installed plugin | Write the smoke test, and remove the path dependency so the answer stops mattering |
| 1 | Tag and clean-cache install | Tagging and pushing are yours to authorize; the cache install is outside this session | Bump the manifests and write the release checklist |
| 10 | Snapshot tests over 20 rendered agents | Depends on decision 1 — no renderer means no deterministic snapshot to compare against | Add structural checks that need no renderer |

## Suggested order

1. ~~Findings 8, 7, 9 — mechanical, no decisions, immediate.~~ **Done 2026-08-23.**
2. ~~Findings 3 and 2 — the two that would produce false pilot results.~~ **Done 2026-08-23.**
3. ~~Finding 6 — highest consequence, rules text only.~~ **Done 2026-08-23.**
4. ~~Findings 5 and 4 — hardening.~~ **Done 2026-08-23.**
5. Findings 11, 12, 15, 10 — enhancements, after the definition of "correct" stops moving.
6. Finding 1 — version bump last, covering everything above.

## Phase 2 verification

```bash
python3 scripts/validate_repo.py     # ✔ passed, including two more new checks
claude plugin validate . --strict    # ✔ passed
```

Negative-tested rather than assumed: the commit-scope check flags the whole-worktree `-A` form
and allows
`git add .standards/python`; the hardened schema rejects all four documented holes and still accepts
the documented example; every semantic rule fires on a crafted contract; and adding a bogus state to
the schema makes the transition-alignment check fail.

## Phase 1 verification

```bash
python3 scripts/validate_repo.py     # ✔ passed, including three new checks
claude plugin validate . --strict    # ✔ passed
```

New checks added this phase: `check_skill_counts` (prose counts and the manifest registry match the
skills on disk), `check_template_links` (a template's links resolve from where it *lands*), and
`check_portability` (no plugin-root path in a portable file). Each was written because the defect it
catches had already shipped.
