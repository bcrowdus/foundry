# Foundry findings — fix plan and TODO

**Created:** 2026-08-23
**Source:** [foundry-review-and-test-projects.md](foundry-review-and-test-projects.md), "Findings and
recommended fixes"
**Repository state:** `1.3.0` at commit `e43976f`

Every finding below was re-checked against the files before it was planned. Where the review's claim
was confirmed, the verifying file and line is cited. No finding was found to be wrong.

**Status:** All 15 findings are addressed (2026-08-23). Phases 1–3 are complete; Phase 4 findings 13
and 14 are closed, and finding 1 is bumped to `1.4.0` with a release checklist — the tag and the
clean-cache reinstall are yours to run. Two things are deliberately not built: the consuming-project
fixture (finding 12) and the role-card prose comparison (finding 10). Completed steps are marked `[x]`; the
Summary table carries a Status column per finding.

## Decisions recorded

| # | Decision | Date | Reason |
|---|---|---|---|
| 1 | `${CLAUDE_PLUGIN_ROOT}/<path>` is confined to the **adapter layer** — `*/skills/`, `*/agents/`, `.claude-plugin/`. Portable files link repository-relative, enforced by `validate_repo.py` | 2026-08-23 | The repository must be able to become runtime-agnostic. A portable file carrying a Claude-only variable is dead text in Claude and unusable elsewhere. See [AGENTS.md](../AGENTS.md) |
| 2 | Undecidable `verify: gate` items are **split**, never reclassified. The mechanical half keeps its ID and gate verdict; the judged half becomes a new item | 2026-08-23 | A blocker that silently degrades to a judgement call loses the property that made it a rubric item |
| 3 | The Streamlit boundary is a **declared audit scope**, not a new rubric layer and not a new pillar | 2026-08-23 | UI is not a fourth kind of concern; it is the same stack rubric over narrower paths. The layer split has a cost and a trigger — see "The UI question" below |
| 4 | A brain skill **detects and reports** a missing declared directory; it never repairs silently. `init-brain` writes `.gitkeep` placeholders | 2026-08-23 | One place owns detection. A skill asked to answer a question must not quietly change the brain's shape, and a validator that edits what it validates makes its own next report untrustworthy |
| 5 | Foundry **may ship executable code** — standard library only, with prompt-side instructions that still work where it cannot run | 2026-08-23 | A script runs under any agent runtime; a skill runs only under Claude Code. For the agent-agnostic goal, an executable is the more portable artifact, not the compromise |
| 6 | `*/RULES.md` **joins** the enforced portable set, with change-log sections exempt | 2026-08-23 | A ruleset is what another runtime consumes; a change log is a record of what was true, and rewriting history to satisfy a present-tense rule destroys why anyone believed the old thing |
| 7 | `model: opus` **stays** on `python-auditor` as a documented recommendation. `create-agent` asks per agent; `init-foundry` records an optional project default | 2026-08-23 | The plugin's own agent lives in a versioned cache, so no skill can usefully edit it — the honest move is to document it as a default and name the override path. Per-agent is the right granularity because roles differ in how much judgement they need |
| 8 | A skill-bound executable lives **beside its skill**; a consumer-facing one lives in `<component>/tools/` | 2026-08-23 | The renderer sits with the templates it renders, the way `templates/` already does. Separating them means a grammar change has to remember two directories |

## The UI question — Streamlit, Next.js, and whether UI is a fourth pillar

**Short answer: keep Streamlit for the pilot, and do not make UI a fourth pillar.**

The three pillars are *kinds of concern* — durable knowledge, language standards, delivery process.
UI is not a fourth kind. It is another instance of the second one. The structure that already
anticipates this is in [L1's header](../plugins/foundry-python/rubrics/L1-python-fastapi.md): *"A future Next.js or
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
| 11 | `model: opus` hardcoded in six agents | ✅ Done — Phase 3 | 3 | Yes | Answered: opus stays a recommendation; asked per agent |
| 12 | No consuming-project doctor | ✅ Done — Phase 3 | 3 | Yes | Answered: `foundry-doctor`, six areas |
| 15 | Descriptive plugin-root mentions in governance docs | ✅ Done — Phase 3 | 3 | Yes | Answered: yes, with a change-log exemption |
| 10 | Generated-agent rendering is model-interpreted | ✅ Done — Phase 3 | 3 | Yes | Answered: stdlib renderer, no dependency |
| 1 | Release version and installed-cache integrity | 🔨 Bumped to `1.4.0` — awaiting tag and reinstall | 4 | Bump and checklist done | Answered: `1.4.0` |
| 14 | Plugin-agent path expansion unproven | ✅ Done — Phase 4 | 4 | Yes, once you ran it | Answered: it resolves; no change needed |
| 13 | `claude plugin validate --strict` not a hard gate | ✅ Done — Phase 4 | 4 | Yes, once you supplied the run | Answered by evidence |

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
[sdlc/README.md:62](../plugins/foundry-sdlc/README.md#L62) makes "copy or mount `docs/sdlc/`" the ordinary setup step;
[sdlc/skills/init-foundry/SKILL.md:96-99](../plugins/foundry-sdlc/skills/init-foundry/SKILL.md#L96-L99) says the docs
stay in the plugin and a pinned copy is the exception.

- [x] Correct both skill counts to 25 and list the ten brain skills including `upgrade-brain` and
      `consult-brain`.
- [x] Rewrite the Getting Started tool sentence to name the tools the templates actually declare.
- [x] Reframe [sdlc/README.md:62](../plugins/foundry-sdlc/README.md#L62) as the legacy/pinned alternative, pointing at
      `init-foundry` as the ordinary path.
- [x] Add a skill-count check to `validate_repo.py` so the number cannot drift again: count
      `*/SKILL.md` under the declared skill directories and assert every prose count matches.

**Done when:** the count check fails if a skill is added without touching the README.

### 7. Correct dead or unreliable paths — mechanical, one open choice

**Verified, all four.**

| Location | Problem | Fix |
|---|---|---|
| [python/templates/L2-integration-rubric.md:11](../plugins/foundry-python/templates/L2-integration-rubric.md#L11) | `${CLAUDE_PLUGIN_ROOT}` link survives the copy into a project rubric | Replace the link with plain text naming the plugin file — see the open question below |
| [python/templates/L3-feature-rubric.md:7](../plugins/foundry-python/templates/L3-feature-rubric.md#L7) | Links `../docs/architecture/`, but the file lands in `rubrics/L3/` per [init-standards:40](../plugins/foundry-python/skills/init-standards/SKILL.md#L40) while the blueprint lands in `docs/architecture/` per [architect-feature:35](../plugins/foundry-python/skills/architect-feature/SKILL.md#L35) | `../../docs/architecture/` |
| [brain/migrations/1-to-2.md:27](../plugins/foundry-brain/migrations/1-to-2.md#L27) | Plugin-root path inside a document read by the `Read` tool, where no expansion happens ([smoke-test-results.md:200-201](smoke-test-results.md#L200-L201)) | Repo-relative `../templates/consuming-CLAUDE.md` |
| [work-items.md:30](../plugins/foundry-sdlc/docs/sdlc/work-items.md#L30), [tracker-adapter.md:29](../plugins/foundry-sdlc/docs/sdlc/tracker-adapter.md#L29) | Same — dead text when read as Markdown | Repo-relative `../../../.github/ISSUE_TEMPLATE/work-item.yml` |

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

**Verified.** [init-standards:53-57](../plugins/foundry-python/skills/init-standards/SKILL.md#L53-L57) reports the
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
The layer model at [python/rubrics/README.md:55](../plugins/foundry-python/rubrics/README.md#L55) has no
path-scoping field; `applies:` is a cross-reference between rubric items
([README.md:45](../plugins/foundry-python/rubrics/README.md#L45)), not a file selector. So an L1 audit of a
FastAPI + Streamlit repo has no legitimate way to exempt the UI package today.

Two ways to fix it, and they are not exclusive:

| Option | What it is | Cost | Verdict |
|---|---|---|---|
| A | Document the boundary: the consuming project's `CLAUDE.md` declares audit scopes (FastAPI paths get L0+L1; Streamlit paths get L0 plus named L1 exceptions with reasons), and `rubric-audit` reads it | Small — prose in the rubric README, the consuming-CLAUDE template, and `rubric-audit` | **Do this now.** It unblocks the pilot |
| B | Add a real `applies_to:` path-glob field per rubric layer, or split L1 into Python-core / FastAPI / Streamlit stack layers | Large — schema change, audit change, migration of the L1 file | Defer until a second stack proves the shape |

- [x] Add a "Scope" subsection to [python/rubrics/README.md](../plugins/foundry-python/rubrics/README.md) defining
      audit scopes and the rule that a synchronous-I/O exception is written down with a concrete reason.
- [x] Add a scope block to [python/templates/consuming-CLAUDE.md](../plugins/foundry-python/templates/consuming-CLAUDE.md)
      and have `init-standards` fill it in.
- [x] Add a step to `rubric-audit`: read the declared scopes, state which scope each audited path
      falls in, and never silently apply an out-of-scope item.
- [x] Record option B as a deliberately deferred enhancement with its trigger — a second stack.

**Built:** an `### Audit scopes` table in
[python/templates/consuming-CLAUDE.md](../plugins/foundry-python/templates/consuming-CLAUDE.md), a
[How scope is decided](../plugins/foundry-python/rubrics/README.md) section carrying the reference architecture, a
new step 2 in [rubric-audit](../plugins/foundry-python/skills/rubric-audit/SKILL.md) that grades each file against
its own scope and names the paths it did **not** audit, and a pointer in L1's header saying a second
kind of Python is not a second stack. Option B's trigger is recorded: an exception list past roughly
three items.

### 2. Split the undecidable `verify: gate` items — needs a per-item decision

**Verified, all five.** The vocabulary is `gate` / `test` / `review`
([python/rubrics/README.md:55-64](../plugins/foundry-python/rubrics/README.md#L55-L64)), and `verify: gate` means the
audit reads tool output rather than code.

| Item | Text that the gate cannot decide | Proposed split |
|---|---|---|
| [L0-08](../plugins/foundry-python/rubrics/L0-universal.md#L73) | "covering the happy path and each failure mode named in the feature's Layer 3 rubric" | `L0-08` stays `gate` for "tests run green"; new `L0-08b` `verify: test` for L3 failure-mode coverage |
| [L0-11](../plugins/foundry-python/rubrics/L0-universal.md#L85) | "lockfile committed to the repository" — the declared gate has no repo-state check | Reclassify to `review`, or add a deterministic lockfile check the audit consumes |
| [L1-02](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L63) | "Any use of `typing.Any` carries a justification comment on the same line" — pyright does not check this and the ruff template ignores `ANN401` | `L1-02` stays `gate` for strict pyright; new `L1-02b` `verify: review` for the `Any` justification |
| [L1-13](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L120) | Exact L3 test names *and* mocked boundaries | Split: names → `test`; mocked boundaries and no live network → `review` |
| [L1-16](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L140) | Module-level logger and deferred `%s` formatting | `gate` for `print()` (ruff catches it); `review` for the logger and formatting halves |
| [L1-19](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L154) | Lockfile committed — same gap as L0-11 | Follow whatever L0-11 does |

- [x] Decide per item: split, reclassify, or add a repository check.
- [x] Apply, bumping the L0 and L1 layer versions and adding change-log rows. **Do not reuse or
      renumber existing IDs** — the L1 file states IDs are stable across conversions
      ([L1:52](../plugins/foundry-python/rubrics/L1-python-fastapi.md#L52)), so new obligations get suffixed or new IDs.
- [x] Until this lands, make `rubric-audit` report the undecidable portion `UNVERIFIED`. The rule
      already exists at [rubric-audit:128](../plugins/foundry-python/skills/rubric-audit/SKILL.md#L128); what is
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
lockfile seen on disk. [FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md) now says nine gate items, not ten.

---

## Phase 2 — hardening

### 6. Limit brain and developer commits to owned files — rules text, no decision

**Verified.** [digest-brain:49-51](../plugins/foundry-brain/skills/digest-brain/SKILL.md#L49-L51),
[upgrade-brain:42-45](../plugins/foundry-brain/skills/upgrade-brain/SKILL.md#L42-L45), and
[developer:15](../plugins/foundry-sdlc/skills/developer/SKILL.md#L15) all commit. None instructs the agent to inspect
dirty state first or to stage only owned paths. `upgrade-brain` comes closest — it requires one
reviewable diff — but that is about diff shape, not about which files entered it.

- [x] Write the invariant once: inspect `git status` first; enumerate the exact paths this operation
      owns; stage those paths only, never `git add -A` or `git add .`; re-read the staged diff before
      committing; where an owned path already carried unrelated uncommitted changes, stop and report
      rather than committing them.
- [x] Put it in [RULES.md](../shared/PRECEDENCE.md) so all three components inherit it, and reference it by name
      from the three skills.
- [x] Add a `validate_repo.py` check that never lets a broad stage instruction into any document —
      the whole-worktree forms of `git add` and `git commit`.

**Done.** The invariant is stated as `brain/RULES.md` **rule 29** and again in `sdlc/RULES.md` for
the Developer — not in the root `RULES.md`, because [AGENTS.md](../AGENTS.md) forbids putting
component rules there and the root file's own scope line says it adds no rules of its own. Both
components write to the same worktree, so both carry it. The three skills that commit —
[digest-brain](../plugins/foundry-brain/skills/digest-brain/SKILL.md),
[upgrade-brain](../plugins/foundry-brain/skills/upgrade-brain/SKILL.md),
[developer](../plugins/foundry-sdlc/skills/developer/SKILL.md) — now say to read `git status` first, stage by
explicit path, and re-read the staged diff.

`check_commit_scope()` enforces both halves: no document may instruct a whole-worktree stage, and
every skill that commits must carry the invariant rather than merely omitting the broad form.

**It found a live false positive worth recording:** `python/README.md` runs
`git add .standards/python`, which stages one explicit path and is correct. Substring matching
flagged it because the bare-dot form is a prefix of that path. The check matches whole
arguments now.

### 5. Preserve initialized brain structure across a fresh clone — needs a decision

**Verified.** [init-brain:45-49](../plugins/foundry-brain/skills/init-brain/SKILL.md#L45-L49) writes the `raw/` and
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

**Done.** [init-brain step 3](../plugins/foundry-brain/skills/init-brain/SKILL.md) writes an empty `.gitkeep` in
`raw/`, `wiki/`, and `archive/` where the project is in a git working tree, so the declared structure
survives a clone. [validate-brain step 1](../plugins/foundry-brain/skills/validate-brain/SKILL.md) names any missing
declared folder, says the repair is safe and empty, and leaves it to the human — the skill stays
read-only.

### 4. Strengthen the task contract — needs a decision on validator ownership

**Verified, all four holes** in
[task-contract.schema.json](../plugins/foundry-sdlc/docs/sdlc/task-contract.schema.json): no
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

**Resolved: option (a).** [sdlc/tools/validate_task_contract.py](../plugins/foundry-sdlc/tools/validate_task_contract.py)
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

### 11. Make model choice a project decision — done

**Verified.** `model: opus` was hardcoded in all five templates and in
[python-auditor.md:4](../plugins/foundry-python/agents/python-auditor.md#L4).

**The premise needed correcting first.** The earlier step read "omit `model:` so the agent inherits."
The installed Claude Code 2.1.224 documents the field as *"Model override (`haiku`, `sonnet`,
`opus`, `fable`, or a full ID). Use `inherit` to match the parent conversation."* So `inherit` is an
**explicit value**; an omitted line is resolved through the subagent-model setting
(`CLAUDE_CODE_SUBAGENT_MODEL`), which is a different thing. I did not establish precisely what
omission resolves to — only that it is not the same as `inherit`, which is enough to stop treating
the two as interchangeable.

- [x] Decide the default. **`python-auditor` keeps `opus`** as a documented recommendation: the
      plugin's own agent lives in a versioned install cache, so no skill can usefully edit it and an
      edit there is lost on upgrade. The file now says so and names the override path — copy it into
      the project's `.claude/agents/`, which `init-standards` already offers.
- [x] Add a model question to `init-foundry`, recording `Default agent model:` in the Foundry block.
      Options: `opus`, `inherit`, `sonnet`, or *decide per agent*, which records nothing.
- [x] Have `create-agent` resolve the model per agent — argument, then project default, then ask —
      and render the frontmatter line only where one was chosen.
- [x] Add the independence note: Code Review's independence is a **separate context**, not a
      different model label. Two agents on the same model in separate contexts are independent; two
      on different models in one context are not.
- [x] Confirm the inheritance semantics. **Done, and the answer changed the design.**

### 12. Add a consuming-project doctor — done

- [x] Decide the name. **`foundry-doctor`**, on your reading: `doctor-foundry` parses as a title, as
      though the skill were Dr. Foundry, while `foundry-doctor` names what it does — a doctor for the
      Foundry setup. It also sorts beside the other `foundry`-prefixed things.
- [x] Build it strictly read-only. It reports and recommends; repair belongs to the `init-*` skills
      that own each artifact and know what "correct" means for their own files.
- [ ] The consuming-project fixture and its CI job. **Deliberately not built** — see below.

**Six areas**, each checked only where the project uses that component:

| # | Area | What it decides |
|---:|---|---|
| 1 | Declarations | One block each, no duplicates (skills read the first match, so a second silently drifts), declared paths exist, brain schema current |
| 2 | Generated agents | Frontmatter parses, `disallowedTools: Skill` intact, no `Grep`/`Glob`, preloaded skills exist, no surviving template markers or plugin-root paths, model reported as observed |
| 3 | Gate | Commands exist and are runnable, strict pyright, a declared lockfile check, coverage floor matching the command. It does **not** run the test suite |
| 4 | Brain | Declared directories present, `raw/local/` gitignored, `proposals/` only where declared — deeper checks defer to `validate-brain` |
| 5 | Tracker | Stage names match the contract vocabulary exactly, `risk` two-valued |
| 6 | Audit scopes | A scopes table where the repo holds more than one kind of Python, every exception carrying a concrete reason, no unnamed unaudited path |

**Output format**, as you specified: one bold, short group heading per area that has findings; a
table with an index column first, then the finding, severity, recommendation, and why. An area with
no findings is skipped entirely rather than printing an empty table. "Do nothing, because …" is an
explicitly legitimate recommendation.

**The fixture is not built, and that is a real gap.** A checked-in minimal consuming project plus a
CI job running initialization against it is what would have caught finding 5 mechanically. It is
larger than the doctor — it needs a fixture that stays representative as the artifacts change, and a
CI job that can run `init-*` skills without Claude Code. Left open deliberately rather than done
badly; the doctor covers the same ground on a real project today.

### 10. Make generated-agent rendering deterministic — done

**Verified.** [create-agent:12](../plugins/foundry-sdlc/skills/create-agent/SKILL.md#L12) said outright: "You render
the template yourself — there is no Jinja2 engine."

**The templates need far less than Jinja2.** The whole grammar across all five, counted:

| Construct | Occurrences |
|---|---|
| `{% if %}` / `{% else %}` / `{% endif %}` | 36 blocks, 9 with an else |
| Conditions | a bare name, or two names joined by one `and` or one `or` |
| `{{ var }}` | three variables, all plain strings |
| Loops, filters, inheritance, macros | none |

So the dependency question answers itself: [render_agent.py](../plugins/foundry-sdlc/skills/create-agent/scripts/render_agent.py)
is ~130 lines of standard library.

**On `string.Template`, `str.format`, and f-strings** — none of the three works here, for the same
reason: they substitute, and the templates need *conditionals*. `string.Template` does `$name` only.
`str.format` treats `{` and `}` as its own syntax, which collides with both the Jinja markers and
any YAML or JSON brace in the output. F-strings need `eval` on template text, which is arbitrary
code execution over a file. The renderer is a small purpose-built parser instead — and being
purpose-built, it **fails loudly** on an unknown directive, an undefined variable, or an unbalanced
block, where a general engine would emit an empty string and let the defect surface three projects
later.

**On shipping Jinja2 anyway — the blocker is not philosophical.** A Claude Code plugin has no
install step: nothing runs `pip install` when someone adds the marketplace entry. A third-party
dependency means every consumer installs it by hand, and every skill handles its absence. Python
itself is the same problem one level down — it is present on macOS and most Linux, not guaranteed on
Windows, which Claude Code supports. That is why `create-agent` keeps the by-hand fallback and says
in its report when it used it, and why `AGENTS.md` requires stdlib-only for anything shipped.

- [x] Answer the executable-code question. **Yes, stdlib only** — recorded as decision 5.
- [x] Add rendered-output checks. `check_agent_templates()` now renders **40 combinations**
      (5 roles × python/generic × brain/no-brain × model/no-model) and asserts on each.
- [x] Add role-card/template synchronization to `validate_repo.py`. **Partly** — the rendered checks
      cover the frontmatter contract and marker survival; the role-card prose comparison is still
      the manual duty noted at [create-agent](../plugins/foundry-sdlc/skills/create-agent/SKILL.md).

**Stored snapshots were considered and rejected.** Twenty checked-in rendered agents would need
regenerating on every prose edit, and a diff nobody reads gets approved. Asserting the *contract*
on every combination catches the same defects — a marker that survived, a missing `disallowedTools`,
a tool that does not exist, a hardcoded model — without a review burden that decays.

**It caught a real one immediately.** Making the model line conditional broke the old source-parsing
check silently: `{% if model %}model: …` is not a `tools:` line, so every tool assertion would have
passed vacuously. Rendering first is what exposed it.

---

## Second-round review — 2026-08-23

An independent review of the completed work found six issues. All six reproduce; five are fixed
here, and one is a status rather than a defect. **Nothing was declined.**

| # | Finding | Verdict | State |
|---:|---|---|---|
| 1 | Contract accepts invalid completion states | **Agree — High.** It contradicted `work-items.md` | Fixed |
| 2 | Finding 2 incomplete: L0-08, L1-19, L1-20 still exceed their gate | **Agree — High, and worse than stated.** The check that should have caught it was marked done and never written | Fixed |
| 3 | Release/cache integrity open: 1.4.0 untagged, no clean-cache evidence | **Agree — accurate status, not a defect.** Both steps are yours; the bump and checklist are in | Yours |
| 4 | Commit-scope hardening misses `brain-dump`, `consult-brain`, the digest prompt | **Agree — Medium.** My check enumerated three committers and failed open | Fixed |
| 5 | `_previous_state` documented but rejected by the schema | **Agree — Medium.** The two checks contradicted each other on one file | Fixed |
| 6 | Renderer silently accepts a second `{% else %}` | **Agree — Medium.** Its own docstring claims it rejects everything loudly | Fixed |

### 1 — completion states

Two holes, both reproduced against schema and validator:

- An `objective` criterion could sit at `awaiting_product_owner`. That is a category error: an
  objective criterion is settled by evidence, not by a person. The schema now forbids the pairing.
- A **Normal** item could reach Complete with a passing `product_judgement` criterion and no Product
  Owner decision — directly contrary to [work-items.md:47](../plugins/foundry-sdlc/docs/sdlc/work-items.md#L47):
  *"Product judgement … is High-risk and requires a Product Owner decision before completion."* The
  schema now requires `high_risk` wherever such a criterion appears, and the semantic check requires
  the recorded decision. **This was the machine-readable contract silently disagreeing with the core
  document it serializes** — the worst kind, because both look authoritative.

### 2 — the split that did not finish, and the check that did not exist

The reviewer is right, and the underlying failure is worse than the three items:

| Item | What the gate actually observed | Residue | Now |
|---|---|---|---|
| L0-08 | The suite passed | "every new module ships with a happy-path test" — a module with no test is invisible to the runner | Split again → **L0-19** (`test`) |
| L1-19 | The lockfile is tracked | "Python version is pinned" — no repository-state command observes the interpreter | Split → **L1-29** (`review`) |
| L1-20 | ruff + pyright over the linted paths | "every signature", while the shipped config exempts `tests/` `ANN201` and `alembic/versions/` entirely | Text scoped to the gate's reach, exemptions named |

**The systemic part.** Phase 1 recorded a checkbox — *"add a `validate_repo.py` check that no
`verify: gate` item names an obligation outside the declared gate commands"* — and marked it `[x]`.
It was never written. Had it existed, it would have caught all three at the moment they were edited.
That is now [`check_gate_coverage()`](../scripts/validate_repo.py), backed by a mapping table in
[rubrics/README.md](../plugins/foundry-python/rubrics/README.md) that names, for every `gate` item, the command that
decides it and what that command actually observes. A `gate` item missing from the table fails the
build; a table row for an item that is no longer `gate` fails too. It cannot judge whether prose has
outgrown a command — a person does that when writing the row, which is the point of making the row
mandatory. L0 → v1.3.0, L1 → v2.2.0.

### 4 — a check that failed open

`COMMITTING_SKILLS` enumerated three files. Enumeration fails open: the three the reviewer found
were commit-capable the whole time and simply were not on the list.

The check now **discovers** commit-capable files across every skill, prompt, and agent, and fails
**closed**: a file that mentions committing must carry the staging invariant, state an unqualified
refusal, or appear in a short exemption list with a reason. A refusal *with an exception* —
"do not commit unless asked" — does not count, which is precisely how `brain-dump` and
`consult-brain` slipped through. Verified by adding a new committing skill and watching it fail.

`brain-dump`, `consult-brain`, and `brain/prompts/digest.md` now carry rule 29, each naming the files
that run owns — captures, proposals, and curated pages respectively.

### 5 — a document that could not pass both checks

The doc said to pass `_previous_state` inside the contract; the schema's `additionalProperties: false`
rejected it. A transition-bearing file could not clear shape validation, so the documented
shape-then-semantics order was impossible to follow.

Fixed by moving it out of the document: `--previous-state qa` is a CLI flag. Where an item came from
is the caller's knowledge, not the item's, so it never belonged in the file.

### 6 — a renderer that swallowed a block

`{% if x %}1{% else %}2{% else %}3{% endif %}` rendered `1` or `2` and silently dropped `3`. The
second `else` overwrote the frame's "branch taken" flag rather than erroring, contradicting the
module docstring's claim to reject unknown constructs loudly. Each frame now tracks whether an
`else` was seen and raises on the second. No current template has one; this was latent.


---

## Third-round review — 2026-08-23

Three residual mismatches reported against finding 2's fix, all reproduced and all fixed. Sweeping
the remaining `gate` items afterward turned up two more of the same shape, fixed in the same pass.

| # | Item | The claim | What its command observes | Now |
|---:|---|---|---|---|
| 1 | L1-01 | A justification comment on every `noqa` | ruff's exit status. `RUF100` catches an *unused* suppression; nothing reads whether one is *explained* | Split → **L1-30** (`review`) |
| 2 | L1-19 | Dependencies managed by `uv` or `poetry` | A named file is tracked — never which tool produced it | Split → **L1-31** (`review`) |
| 3 | `python/RULES.md` rule 1 | Annotations "always", enforced as L1-20 | L1-20 is scoped to the paths the gate lints | Enforcement column narrowed, and the rule/rubric relationship stated |
| 4 | L0-11 | "All third-party dependencies are version-pinned" | A named file is tracked — the command never opens it | Split → **L0-20** (`review`) |
| 5 | L1-16 | `print()` allowed in entry points | ruff selects `T20` everywhere, with no exemption | Corrected; the exemption moved into `per-file-ignores` |

**#2 also exposed a contradiction between two shipped files.** The rubric named `uv` or `poetry`
while [consuming-CLAUDE.md](../plugins/foundry-python/templates/consuming-CLAUDE.md) offered `requirements.lock` as
an example — a lockfile the rubric would fail. The template no longer suggests it, and says plainly
that a hand-maintained requirements file is a project override with a stated reason, not a silent
substitution.

**#5 is the inverse of the others, which is why it survived four rounds.** Every other mismatch had
the item claiming *more* than its command decides — the audit reports Pass for something unchecked.
L1-16 claimed *less*: a `print` in a CLI entry point failed a gate the item said permitted it. That
fails closed, so it never produced a false Pass — but it put the audit in an impossible position,
since `rubric-audit` is forbidden from re-judging a gate item by eye **in either direction**. The
exemption now lives in the committed ruff config, the one place the audit is allowed to read.

**On why `check_gate_coverage()` did not catch any of these.** It verifies that every `gate` item
*names* a deciding command and that no stale row lingers. It cannot judge whether an item's prose has
outgrown its command — that is a reading task, and the check's own documentation says so. The
mapping table's value is forcing the question at edit time; a reviewer still has to answer it. Three
of these five were caught by review and two by sweeping the rest afterward, which is the right
division of labour and worth not pretending otherwise.

Layer versions after this pass: **L0 v1.4.0**, **L1 v2.4.0**.


---

## Found in use — 2026-08-23, first real brain on 1.4.0

Running `validate-brain` against a live second-brain surfaced one Foundry defect. The other two
findings in that report were the project's own — a judgement call about third-party personal data,
and an uncommitted worktree that rule 29 correctly refused to sweep into a commit.

### 16. The digest breaks links it is then forbidden to repair

**The symptom.** Two links in an archived capture pointed at `raw/youtube/…` while the transcripts
now live at `archive/youtube/…`.

**Why it is not a one-off.** Both the capture *and* its transcripts moved the same distance, `raw/`
to `archive/`. A link written **relative to the capture** would have survived that untouched. It
broke only because it was written **brain-root-relative**, so changing the file's depth changed what
the path meant. Any brain that captures a file containing root-relative links hits this.

**Why it could not be repaired afterwards.** Rule 1: an archived capture is never edited. The digest
creates the broken link and then permanently bars itself from fixing it. Nothing in either digest
surface mentioned links at all — verified before writing the fix.

**The fix is a rule and a window, not a repair.** New **rule 30**: a link inside captured material is
relative to the file that holds it, and where a capture arrives with root-relative links the digest
rewrites them **before** moving the file — while it is still in `raw/` and rule 1 does not yet apply.
After the move nobody may touch it, so before the move is the only window there is.

| Surface | Change |
|---|---|
| [brain/RULES.md](../plugins/foundry-brain/RULES.md) | Rule 30 |
| [digest-brain](../plugins/foundry-brain/skills/digest-brain/SKILL.md), [digest.md](../plugins/foundry-brain/prompts/digest.md) | New step: normalize links, then move. Both surfaces, enforced by a sentinel check |
| [brain-dump](../plugins/foundry-brain/skills/brain-dump/SKILL.md) | Write file-relative links at capture time |
| [validate-brain](../plugins/foundry-brain/skills/validate-brain/SKILL.md) | Flag root-relative links **in `raw/`**, where repair is still legal; report an archived one as not repairable, naming the two honest options and picking neither |

**`validate-brain` now names who repairs each finding.** The live run prompted the question of
whether a validation finding is always the human's to fix by hand. It is not, and the report should
not leave that to be inferred: most findings have an owning skill — `digest-brain` for undigested
captures, stale gap entries, and now root-relative links; `upgrade-brain` for a schema behind the
kernel; `init-brain` for a missing declared folder. A few are genuinely the human's, and one is
**nobody's** — a broken link in an archived capture, where rule 1 bars the repair. That table is now
in the skill, so a report routes each finding instead of ending at "here is what is wrong."


---

## Phase 4 — cannot be completed in this session

These need something run outside a repository edit. Each has a piece I can do and a piece I cannot.

### 1. Release version and installed-cache integrity — **confirmed in the wild, now the last blocker**

**Verified originally.** Both manifests declared `1.3.0`; `git tag` listed only `v1.0.0` and
`v1.0.1`.

**Confirmed empirically 2026-08-23.** The same session that ran the M6 smoke test diffed the
installed cache against the working tree:

> 10 files differ, including both rubrics (`L0-universal.md`, `L1-python-fastapi.md`),
> `rubric-audit/SKILL.md`, `init-standards/SKILL.md`, and `python-auditor.md`. Cache snapshot is
> Aug 22 16:39; commits `cecc868`, `21d70c5`, `ab73355` landed Aug 23.

This is exactly the failure the review predicted, now observed rather than argued: **an installed
`1.3.0` and a working-tree `1.3.0` are different software.** An audit run from the cache today grades
against the pre-split rubrics — no `L0-18`, no `L1-26`/`27`/`28`, no lockfile gate command, no audit
scopes — while citing item IDs that read as current.

**A correction to the conclusion drawn in that session.** It said "refreshing the plugin cache fixes
it." Refreshing helps only if the version string changes: Claude caches by version, so a reinstall
that still reads `1.3.0` can legitimately keep the directory it already has. That is the 1.0.0 →
1.0.1 lesson repeating. The fix is **bump first, then reinstall** — in that order.

| # | Step | Who | State |
|---:|---|---|---|
| 1 | Bump both manifests to `1.4.0` — new rubric items and a new skill make this a minor bump, not a patch | Me | ✅ done |
| 2 | Run both validators | Me | ✅ both pass |
| 3 | Tag the bump commit and push the tag | **You** — releasing is outward-facing | ⬜ |
| 4 | Install into a clean cache and diff it against the working tree | **You** | ⬜ |

- [x] A release checklist in the repo — [releasing.md](releasing.md). The same class of defect has
      now occurred three times (1.0.0→1.0.1, the 1.3.0 fix commits, and the stale cache measured
      2026-08-23), so the order is written down with the incident behind each step.

**The tag is not what refreshes an installed copy — the version field is.** Worth stating plainly,
because conflating them is how someone tags a release, reinstalls, and finds the cache unchanged.
The tag is for people: diffing two releases, checking out what a machine runs, answering "what was
in 1.3.0?" later. Both are worth doing, for different reasons.

`v1.2.0` and `v1.3.0` are deliberately not backfilled — `1.3.0` was carried by three different
trees, so a retroactive tag would have to pick one and imply a boundary that never existed.

### 14. Prove the plugin-owned auditor's path behavior — done, and the fix is not needed

**Run 2026-08-23.** The auditor resolved its rules to
`~/.claude/plugins/cache/foundry-marketplace/foundry/1.3.0/python/RULES.md` and read all 9,314 bytes.
`RULES.md`'s own relative links (`guides/`, `rubrics/`, `skills/`) resolve from there and all exist.

- [x] **You:** run the installed-copy smoke test.
- [x] **Me:** decide what to change. **Nothing.** The recommendation was to remove the direct path
      dependency on the expectation that it was dead text. It is not — the agent reached its rules.
      Removing a working path would be churn justified by a prediction the evidence contradicts.

Recorded as **M6** in [smoke-test-results.md](smoke-test-results.md), including what the run does
*not* establish: whether the loader handed the agent an expanded path, or the agent reconstructed one
by looking around the cache. The first is a clean pass; the second means it recovered by inference,
which is not something to depend on. The question that settles it is written down for the next run.

**Two more findings came out of that session, and both mattered more than the path.**

**Their finding 3 — `CLAUDE_PLUGIN_ROOT` is empty in a Bash session** (`echo "[$…]"` → `[]`).
Correct, expected, and it exposed a fragility I introduced in Phase 3: `create-agent`'s renderer
invocation passed the variable *inside a shell command*, which expands to `/sdlc/skills/…` and
fails. The command now carries a resolved path, the skill says explicitly that the shell will not
substitute it, and `check_shell_commands()` fails any skill that puts the variable in a shell fence.
The observation was made without checking how skills consume the variable — but it was right anyway,
about a case they had not looked at.

**Their finding 2 — no `## Python Standards` block in force here.** Agreed, leave it. This
repository is the plugin, not a consuming project; three utility scripts do not justify adopting the
standards. Worth noting the behaviour is correct by design: `rubric-audit` step 1 says to report the
missing block and grade L0+L1 only, rather than guessing silently.

### 13. Turn strict plugin validation into a hard CI gate — done

**Verified, and it was correctly blocked.** [validate.yml](../.github/workflows/validate.yml) carried
`continue-on-error: true` with a comment naming its own release condition: *"flip
`continue-on-error` to false once a run confirms this works unauthenticated."*

**The run confirms it.** [claude-plugin-validate.log](claude-plugin-validate.log), a
`plugin-manifest` job on `ubuntu-24.04` at commit `21d70c5`:

| # | Evidence | Line |
|---:|---|---|
| 1 | `npm install -g @anthropic-ai/claude-code` succeeded — "added 2 packages in 5s" | 128 |
| 2 | `claude plugin validate . --strict` ran and printed **"✔ Validation passed"** | 133–135 |
| 3 | No Claude credentials were present: the job sets no `ANTHROPIC_API_KEY`, and `GITHUB_TOKEN` carries only `Contents: read`, `Metadata: read`, `Packages: read` | 21–25 |
| 4 | No auth prompt, no login step, no failure between install and result | 128–135 |

- [x] **You:** supply the workflow run output.
- [x] **Me:** flip the flag, and record the evidence in the comment so nobody re-investigates.

**The CLI is deliberately left unpinned, and that is a knowing trade-off.** Catching platform-level
manifest drift is this job's entire purpose, so pinning the CLI would silence the signal the job
exists to raise. The cost is that a breaking CLI release fails `main` until someone reacts. The
workflow comment says that plainly, and says the response is to re-add `continue-on-error` rather
than to pin — pinning would leave the job green while it had stopped checking anything real.

**One limit of this evidence, stated rather than glossed:** the run validated the *marketplace
manifest* (log line 133), which is the same thing the local invocation validates. It is not evidence
about any other subcommand or about an authenticated-only code path.

---

---

### 15. Sweep the descriptive `${CLAUDE_PLUGIN_ROOT}` mentions — **new, from the Phase 1 decision**

The adapter/portable rule enforced in Phase 1 forbids the variable **as a path** in portable files.
It deliberately allows a bare mention in prose, which is why these still pass:

| File | What it says | Portable? |
|---|---|---|
| [RULES.md:26-28](../shared/PRECEDENCE.md#L26-L28) | A table of component paths written as `${CLAUDE_PLUGIN_ROOT}/brain/` etc. | Yes — another runtime would consume the precedence chain |
| [sdlc/RULES.md:8](../plugins/foundry-sdlc/RULES.md#L8) | Where the SDLC docs live | Yes |
| [sdlc/RULES.md:82,84](../plugins/foundry-sdlc/RULES.md#L82-L84) | Change-log rows recording a Claude-specific defect | The rows are history — rewriting them destroys the record |
| [python/RULES.md:7](../plugins/foundry-python/RULES.md#L7) | "In a skill, reach them through `${CLAUDE_PLUGIN_ROOT}`" | Prose about the adapter; arguably correct where it is |
| [python/CLAUDE.md:17](../plugins/foundry-python/DELIVERY.md#L17), [python/FRAMEWORK.md:121](../plugins/foundry-python/FRAMEWORK.md#L121), [brain/README.md:75](../plugins/foundry-brain/README.md#L75) | Explaining the binding | Packaging documentation |

**Recommendation:** rewrite only [RULES.md:26-28](../shared/PRECEDENCE.md#L26-L28) and
[sdlc/RULES.md:8](../plugins/foundry-sdlc/RULES.md#L8), which are operative paths in governance documents another
runtime would read. Leave the change-log rows and the explanatory prose — a change log is a record,
and a sentence explaining the Claude binding is exactly where the binding *should* be described.

- [x] Decide whether `*/RULES.md` joins the enforced portable set once those two are rewritten.

## Decisions needed from you

**None.** Every decision is answered and recorded in the table at the top.

Outstanding actions, all yours rather than mine:

| # | Action | Why it needs you |
|---:|---|---|
| 1 | Tag `v1.4.0` on the bump commit and push it | Releasing is outward-facing |
| 2 | Reinstall into a clean cache and diff it against the working tree — [releasing.md](releasing.md) step 4 | Needs the installed copy; it is what closes the stale-cache defect |
| 3 | Settle the M6 mechanism: ask the auditor whether its own system prompt holds the literal `CLAUDE_PLUGIN_ROOT` or a path starting `/Users/` | One question in an interactive session, and it decides whether the path works or was recovered by inference |
| 4 | Decide whether the consuming-project fixture (finding 12) is worth building | It is the one deliberate gap left in Phase 3 |

## What I cannot do, and why

| # | Item | Reason | What I can do instead |
|---:|---|---|---|
| 14 | Prove plugin-agent path expansion | Needs an interactive session against the installed plugin | Write the smoke test, and remove the path dependency so the answer stops mattering |
| 1 | Tag and clean-cache install | Tagging and pushing are yours to authorize; the cache install is outside this session | Bump the manifests and write the release checklist |
| 10 | Snapshot tests over 20 rendered agents | Depends on decision 1 — no renderer means no deterministic snapshot to compare against | Add structural checks that need no renderer |

## Suggested order

1. ~~Findings 8, 7, 9 — mechanical, no decisions, immediate.~~ **Done 2026-08-23.**
2. ~~Findings 3 and 2 — the two that would produce false pilot results.~~ **Done 2026-08-23.**
3. ~~Finding 6 — highest consequence, rules text only.~~ **Done 2026-08-23.**
4. ~~Findings 5 and 4 — hardening.~~ **Done 2026-08-23.**
5. ~~Findings 11, 12, 15, 10 — enhancements.~~ **Done 2026-08-23**, except the consuming-project
   fixture, left open deliberately.
6. Finding 1 — version bump last, covering everything above.

## Phase 3 verification

```bash
python3 scripts/validate_repo.py     # ✔ passed
claude plugin validate . --strict    # ✔ passed
```

Negative-tested: adding `Grep` to a template, re-hardcoding the model line, removing an `{% endif %}`,
and renaming a variable each fail the rendered-agent check with a precise message; a plugin-root path
outside a change log fails the portability check while the change-log rows pass.

**The Phase 1 skill-count check caught its own first real case** — adding `foundry-doctor` failed
the build until the manifest, README, and Getting Started all agreed on 26.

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
