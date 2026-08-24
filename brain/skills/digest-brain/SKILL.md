---
name: digest-brain
description: Fold everything in a brain's raw/ into wiki/ and projects/, then archive the processed files. Use when the user explicitly asks to digest their brain.
disable-model-invocation: true
---

# Digest the Brain

Run the digest exactly as specified in
[${CLAUDE_PLUGIN_ROOT}/brain/prompts/digest.md](${CLAUDE_PLUGIN_ROOT}/brain/prompts/digest.md), under the rules
in [${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md) and the consuming project's own
`CLAUDE.md` (which is authoritative where the two differ — e.g. an added project-specific rule).
Read both kernel files before touching anything.

`<brain-root>` is defined by the consuming project's `CLAUDE.md`, resolved under
`${CLAUDE_PROJECT_DIR}`. Page structures live at
[${CLAUDE_PLUGIN_ROOT}/brain/templates/kinds/](${CLAUDE_PLUGIN_ROOT}/brain/templates/kinds/) — one file per
kind, each naming the slots that kind must fill or visibly leave empty (rule 32) — and
[${CLAUDE_PLUGIN_ROOT}/brain/templates/project-readme.md](${CLAUDE_PLUGIN_ROOT}/brain/templates/project-readme.md).

Working summary:

1. Read every file in `<brain-root>/raw/` (and `<brain-root>/raw/local/`, subject to rule 7 —
   read, never commit or move). Never read `<brain-root>/proposals/`: it holds inference, and
   folding it in would launder the brain's own guesses into curated fact (rule 25).
2. Before creating a new wiki page, search `<brain-root>/wiki/` for pages covering the same or an
   overlapping subject — by content, not just filename. A near-duplicate under a different name is
   still a duplicate; merge there instead of creating a new page.
3. Merge content into `<brain-root>/wiki/` topic pages and, where a note concerns an active
   project and `<brain-root>/projects/` exists, into that `projects/<name>/` folder. Read existing
   pages first; merge, never blind-overwrite.
4. When new material contradicts an existing entry, keep the old position and add a dated line
   under that page's `## Evolution` section. Note each curated claim's basis (source, decision,
   observation, or inference), and make clear which position is current versus historical. Where a
   capture carries a `continues:` header, read the file it names first and treat the differences as
   drift carrying its *why*, not as a correction. Where curation reveals a consequential gap, mark
   it in place with `*(Gap: … — askable | in-the-doing | blocked: <event>)*` (rule 20). Sparingly.
5. If a contradiction is consequential — costly or awkward to reverse, not an ordinary
   correction — don't resolve it. Record both positions as unresolved, flag the conflict
   clearly, and leave it for the human to decide.
6. **Before moving anything, normalize the links inside each curated capture** — rule 30. A link
   written brain-root-relative (`raw/youtube/talk.md`) resolves from the wrong place once the file
   sits in `archive/`, and rule 1 forbids editing it afterwards, so this is the only window in
   which it can be fixed. Rewrite each one relative to the capture itself, resolving it against
   where the target will be after this digest — a sibling moving to `archive/` alongside it keeps
   the same relative path. Leave a link that already resolves alone, and report every rewrite.

7. Move each **curated** `<brain-root>/raw/` file to `<brain-root>/archive/` — with `git mv` when
   the brain is inside a git working tree, otherwise an ordinary move. **Never overwrite.** Where
   the destination name already exists in `archive/`, add `-2`, `-3` until it is free: a silent
   overwrite is a deletion, and rule 1 forbids it. Log digested `raw/local/`
   files in `<brain-root>/archive/DIGESTED-local.md` instead of moving them.
8. **Regenerate `<brain-root>/gaps.md`** from every `(Gap:` marker in `wiki/` and `projects/`,
   grouped `askable` / `in-the-doing` / `blocked`, each entry linking the page it came from. Wholly
   rewritten each digest — it is derived, never hand-maintained. Where no markers exist, write
   `No open gaps as of YYYY-MM-DD.` if the file exists, and create nothing if it does not.
9. Where the brain is version-controlled, commit **only the files this digest wrote** — rule 29:
   read `git status` first, stage the curated pages, the moved captures, the gap sheet, and the
   ledger by explicit path, and re-read the staged diff before committing. Never `git add -A`; the
   worktree may hold a human's unrelated edits. Where a page you own already carried uncommitted
   changes this run did not write, leave everything unstaged and report it. Commit using the
   consuming project's convention (see
   [${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md) rule 13). Where it isn't, skip
   the commit and say so in the report — never `git init` on the human's behalf.
10. Report back briefly: which pages were created or updated, what moved to archive, **any file
   left in `raw/` because it could not be read**, whether a
   commit was made, how many gaps the sheet now carries, by kind, and any uncertainties or flagged
   conflicts noted in entries.
