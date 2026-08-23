---
name: validate-brain
description: Perform read-only structural and safety checks on a brain before review or commit. Use when the user asks to validate, check, lint, or preflight their second brain.
---

# Validate the Brain

Read the consuming project's `CLAUDE.md` (under `${CLAUDE_PROJECT_DIR}`) and
[${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md) first. This is a read-only
preflight: do not edit, archive, delete, or commit anything.

1. Confirm the expected brain folders exist: `raw/`, `wiki/`, and `archive/`; `projects/` is
   optional. A newly initialized brain whose `wiki/` or `archive/` is empty or absent is valid,
   not broken — report that as a note saying it has not been digested yet. Treat a missing folder
   as an error only where other content shows the brain is in use (captures in `raw/`, pages in
   `wiki/`).

   **Where a declared folder is missing, name it and offer the repair — never perform it.** The
   common cause is a fresh clone: Git stores no empty directory, so a brain initialized before
   `init-brain` wrote `.gitkeep` placeholders arrives with its declaration intact and its structure
   gone. Say which folders are absent, say that creating them is safe and empty, and let the human
   run it. This skill stays read-only; a validation that silently changed the thing it validated
   would make its own next report untrustworthy.

   Where the brain is inside a git working tree and `raw/local/` exists, confirm it is gitignored —
   and report it as an error if it is not. A brain outside a git working tree is valid; note that
   git-dependent checks were skipped rather than failing them.
2. Check relative Markdown links in the brain's tracked Markdown files. Report the source file
   and broken target; ignore external URLs and anchors after confirming their base file exists.
3. Flag raw files that look already processed but are still in `raw/`, and local files already
   listed in `archive/DIGESTED-local.md` that a digest should skip. Do not move either kind.
4. Scan only for high-confidence secret indicators in wiki and project pages. Report filenames and
   indicator types, never the matched secret or surrounding text. Treat possible personal data as
   a warning requiring human judgement, not proof of a violation.
5. Check whether pages that assert an active decision, operating state, or preference expose both
   a current position and a source/basis. Report omissions as warnings, not errors; simple stable
   reference pages are exempt.
6. Check the gap sheet against the pages. Report as a warning: `(Gap:` markers present in `wiki/`
   or `projects/` but no `gaps.md`; a `gaps.md` entry naming a page that no longer carries that
   marker (a stale, likely hand-edited sheet); or a marker whose kind is not one of `askable`,
   `in-the-doing`, `blocked`. A brain with no markers and no `gaps.md` is valid, not broken — say
   nothing. Report only; never regenerate the sheet, which is `digest-brain`'s job.
7. **Check the brain's schema against the kernel's.** The current number is declared near the top
   of [${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md); the brain's is
   the `Brain schema:` line in the consuming project's `CLAUDE.md`. Report as a warning: a brain
   whose schema is lower than the kernel's, or a brain with no `Brain schema:` line at all — in
   both cases name `upgrade-brain` as the fix. A brain at the current schema is silent. Report
   only; never upgrade, stamp, or edit anything.
8. **Check the proposals quarantine.** Report as an **error**: any `wiki/` or `projects/` page
   citing a path under `proposals/` — a proposal is never a source (rule 25), and this is the
   failure with the worst blast radius and the least visible symptom. Report as **warnings**: a
   proposal file whose frontmatter has no `state`, or a `state` outside `open` / `accepted` /
   `hibernated` / `declined`; a `raisings` count above the project's declared budget; a
   `proposals/` folder in a brain that does not declare `Proposals: on`; a `hibernated` proposal
   whose `until` names a date rather than an event (rule 27 — time alone raises nothing). A brain
   with no `proposals/` and no declaration is valid — say nothing. Report only; never edit a
   proposal or change its state.
9. Report `errors`, `warnings`, and `passed checks` concisely. State exactly what was not checked
   (for example, external links or semantic correctness). Do not claim that a successful
   validation proves the knowledge is true.
