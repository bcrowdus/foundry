---
name: brain-dump
description: Capture thoughts, pasted content, or dropped files into a brain's raw/ as dated files for the next digest. Use when the user wants to save, jot, note, or dump something into their brain or second brain.
argument-hint: [thought to capture]
---

# Brain Dump

Capture material into `<brain-root>/raw/` with minimal ceremony. This is the developer-facing
capture path — no interview, no back-and-forth. Take what's given, file it, confirm.

`<brain-root>` is defined by the consuming project's own `CLAUDE.md` — the repo root, or a
`brain/` subfolder, resolved under `${CLAUDE_PROJECT_DIR}`. The kernel's full ruleset is at
[${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md).

If `$ARGUMENTS` is non-empty, that text is the material to capture — file it directly without
asking anything further. Otherwise capture whatever the user just supplied in conversation.

1. **Freeform thoughts / pasted text:** write to `<brain-root>/raw/YYYY-MM-DD-<topic>.md` (today's
   date; short kebab-case topic inferred from the content). Allocate the name against both
   `<brain-root>/raw/` and `<brain-root>/archive/` — an earlier digest today may already have
   archived that name — and add `-2`, `-3` until it is free. Preserve the user's words; light
   cleanup of transcription artifacts is fine, rewriting is not.
2. **Dropped or referenced files:** copy them into `<brain-root>/raw/` as-is (keep original
   filenames; no conversion unless asked). Never move or delete the source. **Allocate the copy's
   name against both `<brain-root>/raw/` and `<brain-root>/archive/`** — a second `report.pdf`
   must not land on the first — and add `-2`, `-3` before the extension until it is free. This
   matters more here than for a dated capture: the file it would overwrite may not have been
   digested yet, so nothing has read it and nothing would notice. A later digest can only curate
   what it can read — Markdown, text, and other plain formats. Where a file is a PDF, an image, an
   office document, or a binary, say so when filing it and offer to extract the text into a
   companion `.md` capture beside it. An unreadable file is not lost: the digest leaves it in
   `raw/` and names it in its report rather than archiving it unread.
3. **Sensitive material** (or anything the user flags as private/local-only): put it in
   `<brain-root>/raw/local/` instead — nothing in the workflow commits, copies, or moves it, and
   it is gitignored where the brain is version-controlled. Say plainly that this is not the same as
   never being read: the digest and `consult-brain` read it, so its content does reach the model.
4. If the topic is genuinely unclear, ask **one** short question; otherwise just file it.
5. Do not digest — that's `digest-brain`'s job. Just confirm what was saved and where.
   Where the capture links to another file in the brain, **write the link relative to the capture
   itself, never brain-root-relative** (rule 30) — the digest will move this file to `archive/`,
   and a root-relative link breaks when it does.
6. Committing is optional here, and only applies where the brain is inside a git working tree. If
   the user asks to commit, **stage only the capture files this run wrote** — rule 29: read
   `git status` first, stage them by explicit path, and re-read the staged diff before committing.
   A capture is one or two new files; everything else in the worktree belongs to the human. Then
   use the consuming project's capture convention (see
   [${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md) rule 13) — e.g.
   `capture <topic>` or `brain: capture <topic>`. Never `git init` a brain that isn't already a
   repository.
