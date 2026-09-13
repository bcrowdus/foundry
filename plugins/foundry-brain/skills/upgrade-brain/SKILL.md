---
name: upgrade-brain
description: Upgrade an existing brain to the current kernel schema — apply the authored migrations, add missing declarations, and stamp the schema, without ever altering curated wording. Use when the user asks to upgrade, migrate, or bring a brain up to date with the plugin, or after validate-brain reports a schema mismatch.
disable-model-invocation: true
---

# Upgrade the Brain

Bring an existing brain up to the conventions the current kernel expects. This skill is
**structural**: it adds declarations and scaffolding, and **never alters curated wording**. It may
add a declaration *to* a curated page — a `kind:` line in frontmatter is a declaration, not
content — but never a word of what the page says. Read
[${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md) first — rule 24 governs
this skill.

`<brain-root>` is declared by the consuming project's `CLAUDE.md`, resolved under
`${CLAUDE_PROJECT_DIR}`.

1. **Read the schema on both sides.** The kernel's current number is declared near the top of
   [${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md). The brain's is the
   `Brain schema:` line in the consuming project's `CLAUDE.md`.
2. **Refuse to initialize.** Where there is no `<brain-root>` declaration and none of `raw/`,
   `wiki/`, or `archive/` exists, there is nothing to upgrade. Say so and name `init-brain`. This is
   the mirror of that skill's refusal to re-initialize; neither is ever the answer to the other's
   job.
3. **Where the brain carries no stamp, work out what it behaves like — conservatively.** Look for
   positive evidence of each schema above 1: `Register` or `Who reviews it` in the declaration
   block, `(Gap:` markers in `wiki/` or `projects/`, a `gaps.md` (schema 2); `kind:` frontmatter on a
   curated page, a `logs/` folder, a per-kind index (schema 3); `also-called:`, `lives-in:`,
   `reads-from:`, or `submits-into:` frontmatter on a curated page (schema 4); a `**Step order:**`
   line on a `kind: procedure` page (schema 5). **Presence raises the
   floor; absence proves nothing** — those lines are deletable, a brain with no gaps has no sheet, a
   schema-3 brain that has never journalled has no `logs/`, a schema-4 brain whose pages have no
   alternate names and touch no external system carries none of that schema's keys, and a schema-5
   brain with no procedures at all carries none.
   Assume the lowest schema consistent with the evidence, say which evidence you used and what you
   could not rule on, and rely on the migrations being idempotent. Never ask the human what schema
   they are on; they have no way to know.
4. **Stop if already current.** Report the schema and change nothing.
5. **Read every migration from the brain's schema to the current one, in order**, from
   `${CLAUDE_PLUGIN_ROOT}/migrations/`. **Show the human what each one will do before doing
   it** — this is what makes "structural only" reviewable rather than aspirational. Proceed only on
   a yes.
6. **Apply each migration in order**, following its Actions and its Must-not list exactly. Where a
   migration offers something optional, a decline is a complete answer; carry on.
7. **Structural only, always** (rule 24). You may add a declaration line, a folder, or an empty
   section heading — including a required slot a page's kind names but the page does not have,
   added empty (rule 32). You may not rewrite, reflow, retitle, or summarize curated wording, merge
   pages, resolve a contradiction, move or archive anything, or regenerate a derived file. The
   testable line: you may add an empty section header; you may not write its content. **Adding a
   slot is never filling one**, and an empty slot is never a gap marker — markers are the digest's
   to write, on pages it curated.
8. **Commit separately, and only what the migration wrote** — rule 29: read `git status` first,
   stage the migrated files by explicit path, and re-read the staged diff. A migration touching an
   unrelated dirty file stops and reports instead of committing it.
   Where the brain is inside a git working tree: `upgrade brain schema <from>
   to <to>`, with the consuming project's prefix (rule 13). Never fold an upgrade into a digest
   commit — it must be one reviewable diff. Where the brain is not version-controlled, skip the
   commit and say so; never `git init` on the human's behalf.
9. **Report** the schema before and after, whether it was stamped or inferred and from what
   evidence, each migration applied, every optional action offered and whether it was taken, the
   exact files changed, and — explicitly — that no curated wording was altered, naming any page whose
   frontmatter gained a declaration. **Where a migration added empty required slots, report them as
   counts by kind and slot**, not one line per page, and say plainly that an empty slot is a backlog
   rather than a defect — it is the brain admitting what it does not know. Then say what comes
   next: run `digest-brain` to pick up anything the new schema derives, such as `gaps.md` and the
   per-kind indexes, and `validate-brain` to keep counting the slots still unanswered.
