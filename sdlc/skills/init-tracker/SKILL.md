---
name: init-tracker
description: Set up or reconcile a GitHub Projects board against the SDLC board mapping — create the Stage and Risk fields, install the work-item issue form, and record the board-to-contract mapping in the project's CLAUDE.md. Use when the user asks to set up, check, or fix a project board or tracker for the SDLC flow.
argument-hint: [project number or URL]
disable-model-invocation: true
---

# Initialize the Tracker

Set up a GitHub Projects board that the SDLC roles can actually drive, or check an existing one for
drift. Writes to a live GitHub project, so this runs only when the user asks for it.

The authority for what a board should contain is
[${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/tracker-adapter.md](${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/tracker-adapter.md).
Read it first. This skill applies that mapping; it does not invent one.

Requires `gh`, authenticated with project scope. Check with `gh auth status` before anything else;
if project scope is missing, say so and stop rather than half-completing.

## Target state

One single-select field named **Stage**, carrying the board mapping. Note the vocabulary shift:
the board field is `Stage`, the contract property is `state` — these are the two sides the mapping
table exists to join.

| Stage option (board) | `state` value (contract) |
|---|---|
| Backlog | `backlog` |
| Architecture & Design | `architecture` |
| Development | `development` |
| Code Review | `code_review` |
| QA | `qa` |
| Product Owner Review | `product_owner_decision` |
| Complete | `complete` |

One optional single-select field named **Risk**, with `Normal` and `High-risk` — matching the
`risk` enum in `task-contract.schema.json` exactly. There are only two values. A third tier is not
part of this SDLC.

Plus `.github/ISSUE_TEMPLATE/work-item.yml` in the repository.

## Procedure

### 1. Find the board

`$ARGUMENTS` may hold a project number or URL. Otherwise `gh project list --owner @me` and ask
which one — never guess when more than one exists.

If there is no board, offer to create one:

```bash
gh project create --owner @me --title "<project name>"
```

### 2. Read what is there

```bash
gh project field-list <number> --owner @me --format json
```

### 3. Diff, and report before touching anything

Classify every difference. Do not apply anything yet.

| Finding | Severity | Why |
|---|---|---|
| `Stage` missing, or missing an option | **Blocking** | A role has nowhere to move work to |
| No **Product Owner Review** equivalent | **Blocking** | Every role routes High-risk decisions here |
| `Risk` field has values outside `Normal` / `High-risk` | **Blocking** | The contract enum cannot express them |
| Extra stages the SDLC does not define | **Informational** | `tracker-adapter.md` treats the board as a view; a richer board is allowed |
| Different names for the same stage | **Informational** | Record the mapping in step 6 rather than renaming |

Say plainly which findings are blocking and which are the board legitimately being richer than the
core flow. Do not describe an extra column as an error.

### 4. Apply only what the user approves

```bash
gh project field-create <number> --owner @me --name "Stage" --data-type SINGLE_SELECT \
  --single-select-options "Backlog,Architecture & Design,Development,Code Review,QA,Product Owner Review,Complete"

gh project field-create <number> --owner @me --name "Risk" --data-type SINGLE_SELECT \
  --single-select-options "Normal,High-risk"
```

One field at a time, confirming each. Report what was created.

**Do not delete a field that has items in it.** `gh project field-delete` destroys every value in
that field, and there is no undo. Where an existing field is wrong but populated, report it and
leave it for the user to migrate deliberately.

**`gh` cannot edit an existing single-select field's options** — there is no `field-edit`. Adding
an option to a field that already exists means either the web UI or `gh api graphql`. Say so rather
than appearing to succeed. This is also why the target is a new **Stage** field rather than the
built-in **Status**: Status ships with its own options and cannot be reshaped from the CLI.

### 5. Install the issue form

If the repository has no `.github/ISSUE_TEMPLATE/work-item.yml`, copy the plugin's:
`${CLAUDE_PLUGIN_ROOT}/.github/ISSUE_TEMPLATE/work-item.yml`. Never overwrite an existing one —
report the difference and let the user decide.

### 6. Record the mapping — the step that matters

Merge into the project's `CLAUDE.md`:

```markdown
## Tracker

Board: <project URL>

| Board stage | Contract value |
|---|---|
| Backlog | `backlog` |
| ... | ... |

Risk field: `Normal` → `normal`, `High-risk` → `high_risk`.
```

Where the board uses different names from the SDLC's, this table is what lets an agent and the
machine contract share a vocabulary. A board whose mapping is written down nowhere drifts from the
documents, and neither side notices — record it even when the names match today.

### 7. Report

Every field created, every finding left unapplied and why, and anything needing the web UI because
the CLI cannot do it.

## Boundaries

- Does not create, move, or edit board items.
- Does not configure workflows or automation. `tracker-adapter.md` warns specifically against
  automating an item to Complete on PR merge — QA confirms what happened.
- Does not delete anything without explicit approval, and never a populated field.
- Re-runnable: running it again on a correct board reports no findings and changes nothing.
