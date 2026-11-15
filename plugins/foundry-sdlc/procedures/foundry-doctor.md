# Foundry Doctor

Diagnose a **consuming project's** Foundry setup and report what is wrong, what is missing, and what
to do about each. It examines the project, never the plugin.

**Read-only, without exception.** Do not create, edit, move, or delete anything, and do not run any
command that writes. Repair belongs to the skill that owns the artifact — `init-foundry`,
`init-standards`, `init-brain`, `init-tracker`, `create-agent`, `upgrade-brain` — because each of
those knows what "correct" means for its own files and asks before overwriting. A doctor that edits
what it diagnoses makes its own next report untrustworthy.

Read [RULES.md](../RULES.md), then `SDLC-RULES.md` where it exists — at the project root, unless the
project's `CLAUDE.md` names another place: the project's own rules, added to the framework's. Where
it changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the report says so (*Locked rules* in [RULES.md](../RULES.md)).

Where the user names an area in the text the request came with (`declarations`, `agents`, `gate`, `brain`, `tracker`,
`scopes`), check only that one and say so. Otherwise check all six.

## What it checks

### 1. Declarations

- A `## Foundry Configuration` block exists in the project's `CLAUDE.md`, and only one.
- Where the Python component is in use, one `## Python Standards` block; where a brain is, one
  brain-root declaration. Duplicate blocks are an **error**: skills read the first match, so the
  second is silently ignored and drifts.
- Every path a declaration names actually exists.
- `Brain schema:` matches the kernel's current number — where it is lower, name `upgrade-brain`.
- Where `SDLC-RULES.md` exists, each `## Changed` entry names a rule that [RULES.md](../RULES.md)
  defines and that is not listed under its *Locked rules*. An entry naming a missing or a locked
  rule is an **error**: a locked rule may be added to, never replaced, so the entry is not applied
  and the project believes a rule is gone that still holds. An entry that gives no reason is a
  **warning**. A project with no `SDLC-RULES.md` is fine — say nothing. The entry is the project's
  to repair, not a skill's.

### 2. Generated agents

For each file in `.claude/agents/`:

- The frontmatter parses as YAML, and carries `name`, `description`, and `tools`.
- `disallowedTools: Skill` is present and `Skill` is absent from `tools:` — the pair is what keeps a
  role inside its role.
- No `Grep` or `Glob` in `tools:`; neither is a tool in Claude Code 2.1.x.
- The `skills:` preload list names skills that exist.
- No `{{ }}` or `{% %}` markers survived rendering, and no `${CLAUDE_PLUGIN_ROOT}` path appears —
  the variable is not expanded in an agent definition, so such a path is dead text.
- `model:` is reported as observed. An absent line is **not** an error and **not** the same as
  `inherit`; say which agents carry which, so a surprise on the bill is visible before it arrives.

### 3. Gate

- The commands in the `### Gate` table exist and are runnable — check availability only; **do not
  run the test suite**, which is neither read-only in effect nor fast.
- `pyright` is configured with `typeCheckingMode = "strict"`, which L1-02 grades directly.
- A `Lockfile` check is declared, and the lockfile it names is tracked. Without it, L0-11 and L1-19
  can only be reported `UNVERIFIED`.
- The coverage floor in the declaration matches the `--cov-fail-under` value in the command.

### 4. Brain

- Every declared directory exists — `raw/`, `wiki/`, `archive/`. A missing one usually means a fresh
  clone of a brain created before `.gitkeep` placeholders; the repair is safe and empty.
- `raw/local/` is gitignored where it exists. Not being ignored is an **error**: local-only material
  is one commit from being published.
- `proposals/` exists only where the project declares `Proposals: on`.
- Deeper structural and quarantine checks belong to `validate-brain`; name it rather than repeating
  it here.

### 5. Tracker

- Where a tracker mapping is recorded, its stage names match the contract's vocabulary exactly:
  `backlog`, `architecture`, `development`, `code_review`, `qa`, `product_owner_decision`,
  `complete`. A renamed stage is how an item goes missing between two tools.
- `risk` is two-valued: `Normal` and `High-risk`.

### 6. Audit scopes

- Where the repository holds more than one kind of Python — a FastAPI service and a Streamlit or
  other synchronous UI — an `### Audit scopes` table exists. Without one, an L1 audit of the UI
  produces false failures.
- Every scope names paths that exist, and every exception carries a concrete reason rather than
  "does not apply".
- No source path falls outside every declared scope without being named as unaudited.

## Output

One table per area that has anything to report. **Skip an area with no findings entirely** — an
empty table is noise, and a doctor whose report is mostly blank tables stops being read.

Each table: an index column first, then what was found, then the recommendation and why. Keep the
group heading bold, short, and plain.

```markdown
**Declarations**

| # | Finding | Severity | Recommendation | Why |
|---:|---|---|---|---|
| 1 | Two `## Python Standards` blocks in `CLAUDE.md` (lines 40, 118) | Error | Delete the second block after merging anything unique into the first | Skills read the first match, so the second is already being ignored — the drift is invisible until an audit grades the wrong layers |
| 2 | `Brain schema: 1`, kernel is at 2 | Warning | Run `upgrade-brain` | A schema-1 brain has no `gaps.md` contract, so `digest-brain` will not regenerate the sheet |

**Gate**

| # | Finding | Severity | Recommendation | Why |
|---:|---|---|---|---|
| 1 | No `Lockfile` command declared | Warning | Add `git ls-files --error-unmatch uv.lock` to the Gate table | Without it L0-11 and L1-19 can only be reported `UNVERIFIED`; a lockfile on disk is not evidence it is committed |
```

Severity is `Error` (something is already wrong), `Warning` (will bite under a condition you can
name), or `Note` (worth knowing, no action required). **A recommendation that says to do nothing is
a legitimate recommendation** — say so and give the reason, rather than inventing work.

Close with one line: how many areas were checked, how many had findings, and anything you could not
check with the reason. Never imply that a clean report proves the project is correct — it proves
these checks passed.
