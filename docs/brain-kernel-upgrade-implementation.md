# Implementation plan — brain schema versions and `upgrade-brain`

**Status:** ready to implement. Written 2026-08-22.
**Source spec:** [brain-kernel-upgrade.md](brain-kernel-upgrade.md) — read it first for the argument
and the rejected alternatives. This file is the build order and the exact edits; it does not repeat
the reasoning.
**Scope:** the `brain/` component, `.claude-plugin/manifest.json`, `plugin.json`, `marketplace.json`,
and one clarifying line in the root `RULES.md`. No SDLC or Python changes.

> **Correction, 2026-08-24:** rule 23 is no longer reserved, and Feature D is no longer
> deferred. [brain-page-kinds.md](brain-page-kinds.md) spent rule 23 on per-kind derived
> indexes — which is what Feature D was held open for. Decision row 1 and constraint 1 below both reserve it; both were
> true when written.

## What changed from the spec

| # | Decision | Reason |
|---|---|---|
| 1 | **The new rule is 24, not 23.** | 23 stays reserved for Feature D per [brain-features-implementation.md](brain-features-implementation.md). This shifts the collaborator feature's rules to 25-29. |
| 2 | **Shipping this does *not* bump the schema.** Current schema stays 2; the plugin goes to 1.2.0. | The `Brain schema:` line records the schema — it is not part of it. A stamped and an unstamped schema-2 brain are the same schema. Bumping to 3 would make every brain need a migration whose only content is "now you have a stamp," which is circular. |
| 3 | **`upgrade-brain` carries `disable-model-invocation: true`.** | It edits `CLAUDE.md` in the consuming project and commits. `digest-brain` and `absorb-projects` are disabled for exactly this reason, and an unrequested restructuring of the human's own data is worse than either. |
| 4 | **`init-brain` step 1 stops offering to backfill `Register` / `Who reviews it` and names `upgrade-brain` instead.** | That path is the dead reference the spec cites as its evidence. Leaving it in place means two skills own the same migration and the unreachable one still claims it. |
| 5 | **`init-brain` writes the stamp on every new brain.** | A brain born at the current schema should say so, or the fallback has to guess about brains that never needed guessing. |
| 6 | **Root `RULES.md` gains one clarifying sentence** under Version Management, not a new rule. | Its existing rule stands. Without the sentence, "no per-component pinning" reads as forbidding a brain schema, and the two get conflated on first contact. |

## Constraints

1. **Rule numbers are an API.** Append only. New rule is **24**. **23 stays reserved for Feature D.**
2. **Component-scoped paths only.** Every path in a skill is `${CLAUDE_PLUGIN_ROOT}/brain/...`.
3. **Structure earns its existence** (rule 12) binds the *consuming brain*, not the kernel.
   `brain/migrations/` ships with one file in it on day one.
4. **Migrations are idempotent.** Every action is a no-op when already applied. This is not a
   quality goal; the evidence-based fallback under-guesses by design and idempotency is what makes
   that safe.

---

## Step 1 — declare the schema and append rule 24

### 1.1 — `brain/RULES.md`, header

After the existing two-paragraph preamble and before rule 1, add:

```markdown
**Current brain schema: 2.** A consuming project's `CLAUDE.md` records the schema its brain
conforms to (`Brain schema: 2`). This number versions the *brain in the consuming project*, not the
plugin — see root `RULES.md`, Version Management. Bump it here and add a
`brain/migrations/<n>-to-<n+1>.md` in the same change, never separately.
```

### 1.2 — `brain/RULES.md`, append rule 24

Text exactly as given in the spec's **Rule 24** section.

---

## Step 2 — the migration file

### 2.1 — `brain/migrations/1-to-2.md` (new file, new folder)

```markdown
# Migration 1 → 2

**Kernel release:** plugin 1.1.0, 2026-08-22.
**What changed:** rules 20, 21, and 22; the `Register` and `Who reviews it` declarations; gap
markers and the derived `gaps.md`.

## Detection

Skip this migration entirely where the brain's `CLAUDE.md` declares `Brain schema: 2` or higher.
There is no other reliable test — every schema-2 marker is positively detectable and negatively
ambiguous, so absence proves nothing.

## Actions

### 1. Stamp — unconditional

Add `- **Brain schema:** 2` to the `## Brain` block in the consuming project's `CLAUDE.md`,
immediately after the `<brain-root>` line. Where a `Brain schema:` line already exists, set its
value to 2 and change nothing else.

Apply this **even if the human declines every optional action below.** The stamp is what stops the
offer from recurring on the next run.

### 2. `Register` and `Who reviews it` — optional, offered once

Where either line is absent from the block, describe what it does and offer to add it, taking the
wording from
`${CLAUDE_PLUGIN_ROOT}/brain/templates/consuming-CLAUDE.md`.
Infer a suggested value the way `init-brain` step 5 does and say why. Ask for both in one question.

A decline is a legitimate end state — the template states both lines are independently deletable.
Record nothing about the decline; the stamp alone prevents a repeat.

### 3. `gaps.md` — no action

Do not create it, and do not scan pages for gaps. The sheet is derived from curation judgement that
`digest-brain` owns (rule 20); the next digest creates it if there is anything to record. Stated
here so nobody adds it.

## Must not

- Edit any file under `wiki/`, `projects/`, `raw/`, or `archive/`.
- Add gap markers to pages.
- Regenerate or create any derived file.
- Move, archive, or delete anything.

## Idempotency

Run twice, the second run finds `Brain schema: 2` in Detection and stops before any action. Run
against a brain that already followed schema 2 without a stamp: action 1 adds the stamp, action 2
finds both lines present and offers nothing, action 3 does nothing. Net effect is one line.
```

---

## Step 3 — `brain/skills/upgrade-brain/SKILL.md` (new file)

Frontmatter:

```yaml
---
name: upgrade-brain
description: Upgrade an existing brain to the current kernel schema — apply the authored migrations, add missing declarations, and stamp the schema, without touching any curated page. Use when the user asks to upgrade, migrate, or bring a brain up to date with the plugin, or after validate-brain reports a schema mismatch.
---
```

`disable-model-invocation: true`.

Body, in order:

1. **Read the schema on both sides.** The current number is declared at the top of
   [`${CLAUDE_PLUGIN_ROOT}/brain/RULES.md`](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md). The brain's is the
   `Brain schema:` line in the consuming project's `CLAUDE.md` under `${CLAUDE_PROJECT_DIR}`.
2. **Refuse to initialize.** Where there is no `<brain-root>` declaration and none of `raw/`,
   `wiki/`, or `archive/` exists, there is nothing to upgrade. Say so and name `init-brain`. This is
   the mirror of `init-brain` step 1, which refuses to re-initialize; neither skill is ever the
   answer to the other's job.
3. **Where the brain carries no stamp, determine what it behaves like — conservatively.** Look for
   positive evidence of each schema above 1: `Register` or `Who reviews it` in the declaration
   block, `(Gap:` markers in `wiki/` or `projects/`, a `gaps.md`. **Presence raises the floor;
   absence proves nothing** — the declaration lines are deletable and a brain with no gaps has no
   sheet. Assume the lowest schema consistent with the evidence, say which evidence you used and
   which you could not rule on, and rely on the migrations being idempotent. Never ask the human
   what schema they are on; they have no way to know.
4. **Stop if already current.** Report the schema and change nothing.
5. **Read every migration file from the brain's schema to the current one, in order**, from
   `${CLAUDE_PLUGIN_ROOT}/brain/migrations/`. **Show the human what each one will do before doing
   it** — this is the step that makes the "structural only" constraint reviewable rather than
   aspirational. Proceed only on a yes.
6. **Apply each migration in order**, following its Actions and its Must-not list exactly. Where a
   migration offers something optional, a decline is a complete answer; carry on.
7. **Structural only, always** (rule 24). You may add a declaration line, a folder, or an empty
   section heading. You may not rewrite, reflow, retitle, or summarize any curated wording, merge
   pages, resolve a contradiction, move or archive anything, or regenerate a derived file. The
   testable line: you may add an empty section header; you may not write its content.
8. **Commit separately**, where the brain is version-controlled: `upgrade brain schema <from> to
   <to>` (with the consuming project's prefix, per rule 13). Never fold an upgrade into a digest
   commit — an upgrade must be one reviewable diff. Where the brain is not version-controlled, skip
   the commit and say so; never `git init` on the human's behalf.
9. **Report** the schema before and after, whether it was stamped or inferred and from what
   evidence, each migration applied, every optional action offered and whether it was taken, the
   exact files changed, and — explicitly — that no curated page was touched. Then say what comes
   next: run `digest-brain` to pick up anything the new schema derives, such as `gaps.md`.

---

## Step 4 — `brain/skills/validate-brain/SKILL.md`

New check as step 7, renumbering the report step to 8:

> 7. **Check the brain's schema against the kernel's.** The current number is declared at the top
>    of [${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md); the brain's is
>    the `Brain schema:` line in the consuming project's `CLAUDE.md`. Report as a warning: a brain
>    whose schema is lower than the kernel's, or a brain with no `Brain schema:` line at all — in
>    both cases name `upgrade-brain` as the fix. A brain at the current schema is silent. Report
>    only; never upgrade, stamp, or edit anything.

---

## Step 5 — `brain/skills/init-brain/SKILL.md`

Two edits.

**Step 1** — replace the sentence added for Feature C:

> **The text as of 2026-08-22:** *"An existing declaration missing `Register` or `Who reviews it` is
> a gap of this kind: offer to add those two lines and nothing else."*

with:

> *"An existing declaration missing `Register`, `Who reviews it`, or `Brain schema` is not this
> skill's job — name `upgrade-brain` and stop. That skill owns migrating a brain that already
> exists; this one owns creating a new brain."*

**Step 5** — after the register/reviewer sentences, add:

> *"Write `Brain schema:` with the current number from
> [`${CLAUDE_PLUGIN_ROOT}/brain/RULES.md`](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md). A brain born at the
> current schema should say so."*

---

## Step 6 — `brain/templates/consuming-CLAUDE.md`

Add to the block, immediately after the `<brain-root>` line:

```markdown
- **Brain schema:** [the integer from the top of the kernel's RULES.md — written by `init-brain`,
  updated by `upgrade-brain`. Do not edit by hand.]
```

Add to **Notes**:

> - `Brain schema` records which kernel conventions this brain follows. It versions the brain, not
>   the plugin. `validate-brain` reports when it falls behind; `upgrade-brain` is the only thing
>   that changes it.

---

## Step 7 — root `RULES.md`

Under **Version Management**, after the existing text, one sentence — not a new rule:

> A consuming project's *brain schema* is a different axis and is not affected by this: it records
> which kernel conventions that project's brain data follows, and is governed by `brain/RULES.md`
> rule 24.

---

## Step 8 — registration

- **`.claude-plugin/manifest.json`** — add `"upgrade-brain"` to the `brain` component's `skills`
  array (nine skills). Inventory, not wiring, but `FOUNDRY.md` says to keep it current.
- **`plugin.json` and `marketplace.json`** — bump to **1.2.0**. New skill, new capability.
- **`brain/README.md`** — a row in the skills table:

  ```markdown
  | `/foundry:upgrade-brain` | Brings an existing brain up to the current kernel schema: applies the authored migrations, adds missing declarations, never touches a curated page. | **No** — `disable-model-invocation: true`, because it edits `CLAUDE.md` and commits. Run it deliberately. |
  ```

- **`brain/README.md`, folders-and-files table** — no new row. `migrations/` is a kernel folder, not
  something a consuming brain contains.
- **`brain/README.md`, "The loop"** — add a fifth item: *"When the plugin updates, run
  `validate-brain`; where it reports a schema mismatch, run `upgrade-brain`."*

---

## Does this affect `init-foundry`?

No. It delegates brain setup to `init-brain`, and every change here lands behind that boundary or in
a skill `init-foundry` does not call. Recorded so nobody goes looking.

## Does this affect the SDLC role agents?

No, and deliberately. `upgrade-brain` is `disable-model-invocation` and restructures the human's own
configuration; a role agent running a work item has no business invoking it. Do not add it to any
`create-agent` template — the same reasoning that kept `interview-brain` out.

---

## Build order

Strictly sequential; each step leaves the plugin valid.

| # | Step | Depends on | Rough size |
|---|---|---|---|
| 1 | Schema declaration + rule 24 | — | Two blocks in `RULES.md` |
| 2 | `migrations/1-to-2.md` | 1 | One new file |
| 3 | `upgrade-brain` skill | 1, 2 | One new skill |
| 4 | `validate-brain` check | 1 | One step |
| 5 | `init-brain` edits | 1, 3 | Two edits |
| 6 | Template | 1 | One line + one note |
| 7 | Root `RULES.md` sentence | — | One sentence |
| 8 | Registration + version bump | 3 | Manifest, two versions, README |

## Verification

Run after step 8.

1. `claude plugin validate . --strict`.
2. `claude --plugin-dir /path/to/foundry`; confirm `upgrade-brain` is present and, being
   `disable-model-invocation`, is not offered to the model.
3. Grep `brain/` for `${CLAUDE_PLUGIN_ROOT}/` not followed by `brain/` — constraint 2.
4. Grep `brain/` for `rule <n>` and confirm no cited number moved. 1-22 unchanged, 23 still uncited,
   24 new.
5. Confirm `manifest.json`'s brain `skills` array lists all nine.
6. Grep `sdlc/skills/create-agent/templates/` for `upgrade-brain` — must return nothing.
7. Grep `brain/migrations/` for any instruction naming `wiki/`, `projects/`, `raw/`, or `archive/`
   as an edit target — must return nothing outside the **Must not** section.
8. The scenario checks in the spec's **Verification** section, items 2-6, on scratch brains.

## Risks carried into implementation

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| 1 | A future migration quietly reaches into a wiki page | The single failure this design exists to prevent; rule 21 breaks and the owner stops recognising their own brain | The **Must not** section is mandatory in every migration file, and verification item 7 greps for it. Make item 7 part of the release check, not this feature's check |
| 2 | The fallback over-guesses instead of under-guessing | A brain skips a migration it needed and nothing ever tells it | The rule and the skill both state floor-only inference. The safety net is that `validate-brain` re-checks on every run, so a wrong stamp surfaces as a mismatch the next time — but only if the stamp is *lower* than truth, which is why the bias direction is load-bearing |
| 3 | A migration is added without bumping the schema in `RULES.md`, or vice versa | An upgrade that silently does nothing, or one that looks for a file that does not exist | Step 1.1's header text says to do both in the same change. There is no automated check; this is a convention, and conventions in this component have failed before |
| 4 | The human declines the optional lines, then wonders why they were never asked again | Confusion, and a brain that looks half-migrated | The report in step 9 names every optional action offered and whether it was taken, so the decline is on the record in the commit |
| 5 | `disable-model-invocation` means nobody ever runs it | Same dead-path failure as the `init-brain` backfill this replaces | `validate-brain` is the detector, and it is model-invocable. The prompt to upgrade arrives through a skill people already run |
