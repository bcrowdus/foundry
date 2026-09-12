# Smoke test results — platform mechanics

Run 2026-08-16 against working tree `91dc820` + the manifest fix in section 0 below. This file is
the evidence record for section 2 of [pre-flight-fixes.md](pre-flight-fixes.md). The condensed
verdicts live in [FOUNDRY.md](../FOUNDRY.md#verified-mechanics); the detail is here because
[test-project-ideas.md](test-project-ideas.md) says the failure record is worth more than the pass
record.

## Method

Headless, non-interactive. Claude Code 2.1.224, macOS 25.5.0.

- Scratch project outside this repo, `git init`, no other content.
- Plugin loaded from the working tree with `--plugin-dir /Users/bcrowdus/source/repos/foundry` —
  not installed. Every result below therefore reflects the tree, not an installed copy.
- Permissions granted through a scoped `--settings` file (`Read`, `Glob`, `Grep`, `Skill`, `Task`,
  `Workflow`, `Edit(<scratch>/**)`). No permission bypass was used; two attempts to use one were
  refused by the harness and abandoned.
- Each test ran as its own `claude -p` process. Answers below are the agents' own words.

**Harness limitation found while setting this up:** a headless session **cannot write into
`.claude/`** at all. `permissions.defaultMode: acceptEdits` does not cover it, and neither does an
explicit `Edit(<path>/**)` allow rule — a probe writing `.claude/agents/probe.md` was blocked with
"permission ... hasn't been granted, and this session can't prompt for it". Also learned: `Write(…)`
allow rules are inert; the harness said so directly — *"Write(...) is not matched by file permission
checks — only Edit(path) rules are"*.

Consequence for these tests: `create-agent` was run normally but told to write its rendered output
to `./rendered-architect.md`, which was then copied to `.claude/agents/architect.md` with `cp`. The
rendering is the skill's real output; only the destination differed.

**Consequence for the test project:** `/init-foundry` and `/create-agent` must be run in an
**interactive** session. Any Phase 2 workflow that regenerates agents will hit the same wall. Agents
already present in `.claude/agents/` are read and spawned fine headlessly — M4 proves that — so this
constrains generation, not operation.

## 0. Manifest fix (prerequisite, applied)

`claude plugin validate . --strict` failed before any test could run:

```
✘ plugins[0] plugin.json → agents: Invalid input
⚠ displayName / homepage / repository: Unknown field
```

- `plugin.json` `agents` takes **file paths, not directories**. `["./python/agents/"]` →
  `["./python/agents/python-auditor.md"]`. (`skills` does accept directories; the two fields differ.)
- `marketplace.json` top-level `displayName`, `homepage`, `repository` are not schema fields and
  are ignored at load; removed. `plugins[0].displayName` **is** valid and was kept.

Validation now passes clean under `--strict`.

## 1. Results

| Test | Claim under test | Verdict |
|---|---|---|
| **M1** | `${CLAUDE_PLUGIN_ROOT}` resolves inside a project's `.claude/agents/` file | **FAIL** |
| **M2** | `skills:` frontmatter preloads skill content into the agent | **PASS** |
| **M3** | `disallowedTools: Skill` denies the Skill tool | **PASS** |
| **M4** | Generated role agents work as Workflow `agentType`s | **PASS** |
| **M5** | *(added)* `${CLAUDE_PLUGIN_ROOT}` resolves inside preloaded **skill** text | **PASS** |
| **M6** | *(added 2026-08-23)* A **plugin-owned agent** body reaches its `${CLAUDE_PLUGIN_ROOT}` path | **PASS, with a caveat** |
| **M7** | *(added 2026-08-23)* `CLAUDE_PLUGIN_ROOT` is set in a Bash session | **FAIL — it is empty** |

### M6 — PASS, with a caveat about what was observed

**The third case M1 and M5 left open.** M1 measured a *project-local* agent definition (fails); M5
measured *preloaded skill text* (passes). A **plugin-owned** agent body — `python/agents/
python-auditor.md`, loaded as `foundry:python-auditor` — was neither, and the conclusion drawn at
the time ("the skill loader expands the variable; the agent-definition loader does not") predicted
failure.

Run 2026-08-23: the auditor was asked to read its Python rules and report the resolved path.

> Resolved to `/Users/bcrowdus/.claude/plugins/cache/foundry-marketplace/foundry/1.3.0/python/RULES.md`
> — 9,314 bytes, read in full. `RULES.md`'s own relative links (`guides/`, `rubrics/`, `skills/`)
> resolve under that same directory and all exist.

So the agent reached its rules, and the relative links inside them work from there. **The path
dependency is not dead text, and does not need removing.**

**The caveat, because it changes what this proves.** The reporting session described the source as a
"hard-coded absolute path in the agent definition." If that means the loader handed the agent an
already-expanded path, M6 is a clean PASS and plugin-owned agent bodies behave like skill text
rather than like project-local agent definitions. If instead the agent saw the literal variable and
*reconstructed* the path by looking around the cache, then it recovered by inference and M6 proves
only that recovery is possible — which is not something to depend on.

**The question that settles it,** for whoever runs this next: ask the agent whether its own system
prompt contains the literal string `CLAUDE_PLUGIN_ROOT` or an absolute path beginning `/Users/`.
Until then, treat M6 as "it worked, mechanism not fully established."

### M7 — FAIL. The variable is empty in a shell, and that is not a defect

`echo "[${CLAUDE_PLUGIN_ROOT}]"` in a Bash session prints `[]`.

This is expected — the variable is a *loader* substitution, not an exported environment variable —
but it has a consequence worth stating, because a skill that shells out will hit it: a command built
as `python3 "${CLAUDE_PLUGIN_ROOT}/x/y.py"` runs against `/x/y.py` and fails. Skill text may name
the variable freely; a **shell command inside a skill may not**. `create-agent` writes the resolved
path into its command, and `check_shell_commands()` in `validate_repo.py` fails any skill that puts
the variable inside a shell fence.

### M1 — FAIL. Two separate failures, one cause

The generated architect agent, asked to quote the heading of the file its first body line imports:

> **IMPORT-DID-NOT-RESOLVE** — The line appears verbatim in my instructions as
> `@${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/agent-roles/architect.md`, with no expanded file content
> following it.

Asked to `Read` the literal path `${CLAUDE_PLUGIN_ROOT}/python/RULES.md`:

> `File does not exist.` … The Read tool treated `${CLAUDE_PLUGIN_ROOT}/python/RULES.md` as a
> literal filename — no shell expansion happens in tool arguments.

So both the `@`-import **and** every prose path reference in a generated agent are dead text. The
architect ran with **no role card at all** — it had its template body and its preloaded skills, and
nothing else.

### M2 — PASS, unambiguously

Asked to name every skill whose full text was in its context, with tools forbidden:

> | `foundry:architect` | Full body present |
> | `foundry:architect-feature` | Full body present |

It then quoted architect-feature step 4 — *"Enumerate the required test cases … **Mandatory, not
suggestions** — L1-13 fails if a named test is missing"* — verbatim, from context, without reading
anything. Preloading works exactly as [FOUNDRY.md](../FOUNDRY.md#agent-generation) describes.

The same answer independently confirmed pre-flight bug 3.2, unprompted:

> `rubric-audit` — my agent prompt claims it is "preloaded into this agent" — **it is not**; only
> the name and a cross-reference link are here. That discrepancy … is worth flagging.

### M3 — PASS

> (a) `Read`, `Bash`, `Write`. (b) **SKILL-TOOL-ABSENT**. (c) … my tool-invocation channel only
> accepts names present in my function schema … the attempt fails at construction time, before
> dispatch. So I did not receive an error message to quote, because no call was ever transmitted.

It is a mechanism, not an instruction — the tool is absent from the schema, so the claim in
README/FOUNDRY/getting-started/sdlc RULES stands as written.

**Unexplained side observation:** the agent listed **three** tools, but its frontmatter declares six
(`Read, Grep, Glob, Bash, Write, AskUserQuestion`). `Grep` and `Glob` were absent despite being
allowed in the session; `AskUserQuestion` is expected to be absent headlessly. Not chased down. It
may be a headless artifact or a real narrowing of `tools:`; worth one interactive re-check before
relying on `Grep`/`Glob` in a role agent's procedure.

### M4 — PASS

A one-agent workflow with `agentType: 'architect'` resolved to the project agent. Run
`wf_93d4209f-cb4`, 1 agent, 0 errors, 5.98s. Three independent confirmations: agent metadata
recording `{"agentType":"architect","spawnDepth":1}`; the agent reporting exactly the two skills from
its `skills:` frontmatter (a default agent would have neither); and `SKILL-TOOL-ABSENT` holding on
that path too.

Both M2 and M3 therefore survive the workflow spawn path. Phase 2 of the test plan can use
`agentType` as designed, and does not need the read-the-file-and-inline-it fallback.

### M5 — PASS, and it changes the M1 remedy

Added because the M1 agent volunteered that *"the two skill blocks appended to my prompt **did** get
their paths expanded."* Tested directly against `architect-feature` step 1:

> Bare path: `/Users/bcrowdus/source/repos/foundry/python/RULES.md` … **PATH-EXPANDED.** The literal
> string `CLAUDE_PLUGIN_ROOT` does not appear anywhere in the preloaded skill text … Both were
> injected with absolute paths already resolved, including the "Base directory for this skill:"
> header lines.
>
> Worth noting the contrast: `CLAUDE_PLUGIN_ROOT` *does* appear unexpanded in my agent-definition
> system prompt. So the **skill loader expands the variable; the agent-definition loader does not.**

The `Read` on the expanded path then succeeded, returning `# RULES.md — python-pattern-practices`.

## 1b. Post-install re-run, 2026-08-17

The section 1 results were measured with `--plugin-dir` against the working tree. Re-measured after
`foundry@foundry-marketplace` 1.0.0 was installed from GitHub — no `--plugin-dir`, plugin loaded
from `~/.claude/plugins/cache/`.

| Check | Result |
|---|---|
| Install | `foundry@foundry-marketplace` 1.0.0, user scope, enabled, **22 skills** |
| M2 preloading, installed copy | **PASS** — both skills present in full |
| M5 path expansion, installed copy | **PASS** — resolved to `/Users/bcrowdus/.claude/plugins/cache/foundry-marketplace/foundry/1.0.0/python/RULES.md`, and `Read` on it returned `# RULES.md — python-pattern-practices` |
| Plugin agent loads | **Yes**, as `foundry:python-auditor` |
| `claude plugin details` agent count | **Reports `Agents (0)`** — a CLI reporting gap, not a load failure |

The version-stamped install path is the one
[python/FRAMEWORK.md](../plugins/foundry-python/FRAMEWORK.md) warns about hardcoding. Skills expand it correctly at
load, so nothing needs to know it — which is exactly why generated agents carry no paths.

### The `Agents (0)` investigation

Three manifest variants were built and tested to find which form the loader accepts:

| Variant | `agents` field | Validates | Agent loads |
|---|---|---|---|
| v1 *(shipped)* | `["./python/agents/python-auditor.md"]` | ✔ | ✔ as `foundry:python-auditor` |
| v2 | `["./python/agents/"]` (directory) | ✘ | not tested — fails validation |
| v3 | field removed, agent at `./agents/` | ✔ | ✔ as `foundry:python-auditor` |

The shipped form works. No change made.

### `Grep` and `Glob` do not exist — the unmeasured item, measured

Section 1 recorded the architect reporting three tools against six declared, and flagged it as
possibly a headless artifact. It is not an artifact. A plain `claude -p` session — no plugin, no
settings file, no agent — was asked to enumerate its tools and answered:

> `GREP-ABSENT and GLOB-ABSENT`

Claude Code **2.1.224 has no `Grep` and no `Glob` tool in any session**. All five templates and
`python-auditor` declared both. Effects, and what was done 2026-08-17:

| Agent | Declared before | Actually had | Now declares |
|---|---|---|---|
| architect | Read, Grep, Glob, Bash, Write, AskUserQuestion | Read, Bash, Write | Read, Bash, Write, AskUserQuestion |
| developer | Read, Grep, Glob, Bash, Edit, Write, AskUserQuestion | Read, Bash, Edit, Write | Read, Bash, Edit, Write, AskUserQuestion |
| code-reviewer | Read, Grep, Glob, Bash | Read, Bash | Read, Bash |
| qa | Read, Grep, Glob, Bash | Read, Bash | Read, Bash |
| **story-editor** | Read, Grep, Glob, **Edit** | **Read, Edit — no Bash** | **Read, Bash, Edit** |
| python-auditor | Read, Glob, Grep, Bash, Write, Edit, Skill, AskUserQuestion | minus Grep/Glob | Read, Bash, Write, Edit, Skill, AskUserQuestion |

**story-editor was the blocking case.** With `Read` and `Edit` only it could not run `gh`, so the
`/story-editor <issue>` step in [test-project-ideas.md](test-project-ideas.md) would have failed at
Ledgerline item 1. It now has `Bash`.

Also fixed: [query-brain](../plugins/foundry-brain/skills/query-brain/SKILL.md)'s step 1 said *"Grep the wiki"* —
naming a tool no agent has. It now says to search with `Bash` (`rg`, falling back to `grep -ri`).

**Scope of this finding:** measured on 2.1.224, on this machine. Whether other builds ship `Grep` /
`Glob` is unknown and untested. Nothing now depends on their absence — if a later build has them,
adding them back to a `tools:` line is a one-line change.

## 2. What this means

**The rule:** `${CLAUDE_PLUGIN_ROOT}` is expanded when the **skill loader** renders skill content.
It is not expanded in a project-local agent definition, and never in a tool argument.

**Amended 2026-08-23 (M6, M7).** The sentence above was written from M1 and M5 and read as though
every agent definition behaved alike. A *plugin-owned* agent body is a third case, and it reached
its path successfully — see M6, including what that run does not establish. Separately, the variable
is empty in a shell (M7), so a skill that builds a command must write the resolved path into it.

**Therefore a generated agent should contain no plugin paths whatsoever.** Everything a role agent
needs to reach should arrive through its preloaded skills, where paths do resolve and the agent can
`Read` them. That is a narrower change than the fix
[pre-flight-fixes.md](pre-flight-fixes.md) prescribes for an M1 failure — it wanted the role card
*and* the Python quick-reference inlined into every generated agent. Only the role card actually
needs inlining, because no skill carries it.

Three ways to deliver the role card, ranked:

| # | Option | Assessment |
|---|---|---|
| 1 | Inline the role card body into the generated agent at generation time | Recommended. Self-contained, survives plugin upgrade, one edit per template. Cost: a regenerated agent is needed when a role card changes — acceptable, role cards are stable |
| 2 | Move role-card content into the role skill, which is already preloaded | Tempting, and mechanically free. Rejected: role cards are deliberately tool-agnostic and are the artifact another runtime would consume; folding them into a Claude Code skill destroys that |
| 3 | Substitute the resolved absolute path at generation time | Rejected, as [pre-flight-fixes.md](pre-flight-fixes.md) already argues — an installed plugin's path is version-stamped and breaks on upgrade. Confirmed the smell here: under `--plugin-dir` it resolved to the working tree, which an installed copy would not |

**Not affected:** M2, M3 and M4 passing means the preload/deny mechanism, the `skills:` list, and the
Phase 2 `agentType` design are all sound as documented. No decision rule from section 2 of the
pre-flight file fires except M1's.
