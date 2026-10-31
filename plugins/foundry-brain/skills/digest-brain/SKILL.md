---
name: digest-brain
description: Fold everything in a brain's raw/ into wiki/ and projects/, then archive the processed files. Use when the user explicitly asks to digest their brain.
disable-model-invocation: true
---

# Digest the Brain

Run the digest exactly as specified in
[${CLAUDE_PLUGIN_ROOT}/prompts/digest.md](${CLAUDE_PLUGIN_ROOT}/prompts/digest.md), under the rules
in [${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md) and the consuming project's own
`CLAUDE.md` (which is authoritative where the two differ — e.g. an added project-specific rule).
Read both kernel files before touching anything.

`<brain-root>` is defined by the consuming project's `CLAUDE.md`, resolved under
`${CLAUDE_PROJECT_DIR}`. Page structures live at
[${CLAUDE_PLUGIN_ROOT}/templates/kinds/](${CLAUDE_PLUGIN_ROOT}/templates/kinds/) — one file per
kind, each naming the slots that kind must fill or visibly leave empty (rule 32) — and
[${CLAUDE_PLUGIN_ROOT}/templates/project-readme.md](${CLAUDE_PLUGIN_ROOT}/templates/project-readme.md).

Working summary:

1. Read every file in `<brain-root>/raw/` (and `<brain-root>/raw/local/`, subject to rule 7 —
   read, never commit or move). Never read `<brain-root>/proposals/`: it holds inference, and
   folding it in would launder the brain's own guesses into curated fact (rule 25).
2. Before creating a new wiki page, search `<brain-root>/wiki/` for pages covering the same or an
   overlapping subject — by content and by `also-called:` frontmatter, not just filename (rule 2).
   A near-duplicate under a different name is still a duplicate; merge there instead of creating a
   new page.
3. Merge content into `<brain-root>/wiki/` topic pages and, where a note concerns an active
   project and `<brain-root>/projects/` exists, into that `projects/<name>/` folder. Read existing
   pages first; merge, never blind-overwrite.

   **Give every page you write or merge into a kind** (rule 31) — `topic`, `procedure`, `thing`,
   `entity`, `log`, or `system` — as `kind:` in its frontmatter. **Required on everything you
   write.** An untyped page is still read as a `topic`, so type an old one when you are already
   editing it, not before. One capture may yield several pages of several kinds. A `kind:` header on
   a capture is a hint, not an instruction.

   **Record alternate names in `also-called:`** (rule 21). Where a merge crosses a naming
   difference, add the capture's term to the page you merged into — that decision is the evidence,
   and there is no sweep of the wiki or archive to run. Keep who-says-what in the page body. Never
   infer an alias the material does not show. `log` pages carry none.

   **Fill the system back-pointers** (rule 35) — `lives-in:` on `entity` and `thing`, `reads-from:`
   and `submits-into:` on `procedure`. Values are a `kind: system` page's filename stem, optionally
   `/` plus a free-text location inside it. **Never create a page for what follows the slash.**

   **Fill that kind's required slots or leave them visibly empty** (rule 32), per
   `${CLAUDE_PLUGIN_ROOT}/templates/kinds/<kind>.md`. A slot with no answer is marked unknown,
   or not applicable with a reason. **Never invent a value to fill one.** Emit the rule 20 gap marker
   **only on a page you curated this run** — an upgrade leaves empty slots brain-wide by design, and
   marking them all would bury `gaps.md`. Leave an untouched page's empty slots alone.

   **A `log` goes to `<brain-root>/logs/YYYY-MM-DD-<topic>.md`, never `wiki/`** (rule 33) — created
   on the first one, not before. **Allocate the name against `<brain-root>/logs/` and add `-2`, `-3`
   until it is free**: two entries on one subject in one day is ordinary for a journal, and a log is
   never merged into, so the second cannot be folded into the first. Never merge into a log and never merge one into anything; it is
   appended to, not rewritten. Its capture still archives normally. Carry `handling-policy: restricted` across from
   the capture where the material is personal (rule 37) — never add it on your own judgement, never
   infer it from the folder, never drop it from a page that has it.

   **Link sub-procedures rather than inlining them, and put variants on one page** (rule 34).
   **Read the `system` pages before curating in their domain and never curate a field one declares
   owned** (rule 35). **Set `**Step order:**` on every `procedure` you write or merge into**
   (rule 36). Write `stated in sequence — <who>, <when>` **only** where the source genuinely stated
   the steps in order; everything else gets `reconstructed — unverified`. **Never write the
   `reconstructed — confirmed by <who> on <YYYY-MM-DD>` form** — only a human may. Absent or empty means
   *not yet assessed* and is never trusted, so leaving it out is not neutral — but that is a weaker
   statement than `reconstructed — unverified`, which you are entitled to make because you have the
   source in hand. Make it.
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
8. **Regenerate `<brain-root>/gaps.md`** from every `(Gap:` marker in `wiki/`, `projects/`, and
   `logs/`, grouped `askable` / `in-the-doing` / `blocked`, each entry linking the page it came from.
   Wholly rewritten each digest — it is derived, never hand-maintained. Where no markers exist, write
   `No open gaps as of YYYY-MM-DD.` if the file exists, and create nothing if it does not. Rule 32's
   unfilled slots are ordinary gap markers on the pages, so this pass collects them — no second
   sweep. Then **regenerate the per-kind indexes** (rule 23): rewrite the index for **every kind
   holding at least one curated page** — `topics.md`, `procedures.md`, `things.md`, `entities.md`,
   `systems.md`, names fixed rather than derived — from what exists, each entry giving title, link,
   and `also-called:` terms, same derived-never-hand-edited terms as the gap sheet. **No page-count
   threshold.** `log` is exempt. A `handling-policy: restricted` page is listed by title alone, no
   aliases.
9. **Report stale back-references** (rule 6). Where this run changed a page's **Role**, **Owns**,
   **Actor**, or **Status**, search `wiki/`, `projects/`, and `logs/` for pages referencing it and
   list them in the report. **Never edit them** — who holds the role now is a fact nobody has
   stated, and writing it would be rule 9's invention.
10. Where the brain is version-controlled, commit **only the files this digest wrote** — rule 29:
   read `git status` first, stage the curated pages, any new log pages, the moved captures, the gap
   sheet, the per-kind indexes, and the ledger by explicit path, and re-read the staged diff before
   committing. Never `git add -A`; the
   worktree may hold a human's unrelated edits. Where a page you own already carried uncommitted
   changes this run did not write, leave everything unstaged and report it. Commit using the
   consuming project's convention (see
   [${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md) rule 13). Where it isn't, skip
   the commit and say so in the report — never `git init` on the human's behalf.
11. Report back briefly: which pages were created or updated, what moved to archive, **any file
   left in `raw/` because it could not be read**, which indexes were rewritten, any stale
   back-references found under step 9, whether a
   commit was made, how many gaps the sheet now carries, by kind, and any uncertainties or flagged
   conflicts noted in entries.
