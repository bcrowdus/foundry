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

   **Where the material's kind is obvious, add a `kind:` header** — `topic`, `procedure`, `thing`,
   `entity`, `log`, or `system` (rule 31). It is a hint for the digest, not an instruction, and the
   digest may split one capture across several kinds regardless. **Never ask for it.** Capture stays
   frictionless or it stops happening, which is why the kind is decided at digest time and not here.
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
3. **Personal, or genuinely un-committable — these are different, and the difference matters**
   (rule 37).

   **Personal but not secret** — a journal entry, a health note, something said in confidence: file
   it in `<brain-root>/raw/` like anything else and add `handling-policy: restricted` to its header. The digest
   carries the flag onto the curated page, which is then committed to repository history like any other page
   and is excluded from cross-brain absorption, from consultation, and from queries not plainly about
   its subject. **This is the default for personal material.** Say what it does not do: it is a usage
   boundary, not a storage boundary — an ordinary `git push` still sends the page to the remote.

   **Genuinely un-committable** — a document carrying credentials, account numbers, or anything the
   user says must not enter version control: `<brain-root>/raw/local/`, which nothing commits, copies,
   or moves, and which is gitignored where the brain is version-controlled.

   Say the cost out loud when filing to `raw/local/`: **it is gitignored, so no commit touches it and
   no clone, remote, or history can recover it.** That price is worth paying for a credential and is not worth paying
   for a diary, which is why personal material goes to `raw/` with a flag instead. Also say what
   `raw/local/` does not mean: the digest and `consult-brain` read it, so its content does reach the
   model.

   Where the user says only "this is private," take the first branch and tell them which you chose —
   people say "private", and the field is called `handling-policy` because it governs handling rather
   than promising secrecy.

   **A secret-bearing *source document* may sit in `raw/local/`; a secret may never reach a curated
   page.** That is the whole of rule 8's boundary, and it is worth stating because the two read alike.
   The digest may draw non-sensitive facts out of such a document and cite them as
   `source: local-only document`, and it may never carry the credential itself into `wiki/`, `logs/`,
   or an index — paraphrased or not. What you must not do is invent a third destination: a
   credential-bearing file belongs in `raw/local/` or nowhere, never in `raw/`.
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
