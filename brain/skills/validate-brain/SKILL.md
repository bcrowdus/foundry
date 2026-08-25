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

   **In `raw/`, also flag links that resolve today but will not survive archiving** — rule 30. A
   brain-root-relative link (`raw/youtube/talk.md`) breaks the moment the digest moves its file to
   `archive/`, and rule 1 bars repairing it there. Report these as warnings naming `digest-brain`
   as the fixer: it normalizes them before the move, which is the only window in which anyone may.

   **A broken link inside an already-archived capture is reported, not repairable.** Say so
   plainly: rule 1 forbids editing an archived capture, so retargeting it would break a stricter
   rule than the one it violates. Name the two honest options — leave it where the target is still
   discoverable, or have the human decide a documented exception — and pick neither.
3. Flag raw files that look already processed but are still in `raw/`, and local files already
   listed in `archive/DIGESTED-local.md` that a digest should skip. Do not move either kind.
4. Scan only for high-confidence secret indicators in wiki, project, and log pages — rule 8 reaches
   `logs/` too, and a `handling-policy: restricted` page is bound by it like any other. Report filenames and
   indicator types, never the matched secret or surrounding text. **Personal material is not a
   finding.** A journal entry, a health note, something said in confidence: rule 37 makes these
   legitimate brain content, and flagging them would train the reader to ignore this check. Warn on
   possible personal data only where the page is *not* marked `handling-policy: restricted` and its content
   suggests it should be — and say plainly that this is a judgement for the human, not a violation.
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
9. **Check every declared kind is real.** Report as an **error**: a `kind:` value outside `topic`,
   `procedure`, `thing`, `entity`, `log`, `system` (rule 31). A page with no `kind:` at all is a
   `topic` and is valid — say nothing. A brain where no page carries a `kind:` is a schema-2 brain
   and is check 7's finding, not this one's.
10. **Check every `handling-policy` value is real.** Report as an **error**: any `handling-policy:`
    value other than `restricted` (rule 37). This check fails **closed** on purpose. An unrecognised
    value — `handling-policy: privat`, `handling-policy: private`, `handling-policy: true` — reads as
    *not restricted* to every skill that enforces rule 37, so a single typo silently disables
    absorption, consultation, and query exclusions on the one page whose owner deliberately asked for
    them. That is the worst failure this kernel has: the protection disappears and nothing says so.
    An absent key is not a finding — no key means an ordinary page, which is the default.
11. **Check required slots are filled or visibly empty.** For each page's kind, confirm the slots
    named in `${CLAUDE_PLUGIN_ROOT}/brain/templates/kinds/<kind>.md` are present, marked unknown, or
    marked not applicable with a reason (rule 32). Report omissions as **warnings** — rule 32 permits
    *not applicable, with a reason*, and a validator cannot judge whether a reason is a good one.
    Name the slot, never guess at its value.
12. **Check logs are where logs go.** Report as an **error**: a page whose `kind: log` sits outside
    `<brain-root>/logs/`, or a page inside `logs/` whose kind is not `log` (rule 33). This one is an
    error rather than a warning because it is unambiguous and structural — nothing about it needs
    judgement. Also report as a **warning** a `logs/` filename that is not `YYYY-MM-DD-<topic>.md`,
    optionally suffixed `-2`, `-3` for a same-day, same-subject entry — that suffix is correct, not a
    defect.
13. **Check the system-of-record boundary.** Where a `system` page declares fields it owns, report as
    a **warning** any curated page that appears to restate one of them (rule 35). Report it as a
    *candidate*, not a violation: whether two pages say the same thing cannot be settled
    mechanically, and the cost of a false positive here is a human reading one page.
14. **Check procedures and systems have been reviewed.** Report as a **warning**: a `procedure` or
    `system` page with no `**Last reviewed:**` line, or one older than the project's declared
    **Review window** (default 12 months where undeclared). Rule 15 makes this required for these two
    kinds alone — a stale instruction is worse than an absent one. Also report as a warning a
    `procedure` whose step order is still marked unverified (rule 36), naming the human as the only
    one who can clear it.
15. **Check restricted pages against the remote.** Where the brain holds any
    `handling-policy: restricted` page, is inside a git working tree with a remote, and the project
    has not declared `Remote is private`, report a **warning**. **Never claim to know the remote's
    visibility** — this skill cannot determine it, and `Remote is private: yes` records the human's
    assertion rather than a verified fact. Report the combination, say plainly that the check is
    about a missing declaration and not about the remote itself, and let the human declare it once. Report **counts
    and paths only, never content**: rule 17 bars a validator from exposing what it matched, and that
    bar matters most on exactly these pages.
16. **Nudge on an unflagged log among flagged siblings.** Where a `logs/` page carries no `handling-policy`
    key and its neighbours do, report a **warning** that it may have been meant as restricted. Rule 37
    makes the flag explicit and never inherited, which is deliberate — and the cost of that choice is
    that it can be forgotten, so this check exists to catch the omission. **Never set the flag.**
    Guessing a page restricted is as wrong as guessing it unrestricted, and only the human decides.
17. Report `errors`, `warnings`, and `passed checks` concisely. State exactly what was not checked
   (for example, external links or semantic correctness). Do not claim that a successful
   validation proves the knowledge is true.

   **Name who repairs each finding.** A read-only report that leaves the reader to guess turns
   every finding into manual work, which is not the intent — most have an owning skill:

   | Finding | Who repairs it |
   |---|---|
   | Missing declared folder | `init-brain` created it; creating it is safe and empty |
   | Schema behind the kernel | `upgrade-brain` |
   | Undigested capture still in `raw/` | `digest-brain` |
   | Root-relative link in a `raw/` capture | `digest-brain`, before it archives the file |
   | Stale or orphaned `gaps.md` entry | `digest-brain` regenerates the sheet |
   | Broken link in an **archived** capture | **Nobody** — rule 1 bars editing it. A human decision |
   | `raw/local/` not gitignored | The human; it is one line and it is theirs |
   | Proposal citing, or cited as, a source | The human — rule 25 makes this a judgement, not a repair |
   | Unknown `kind:`, or a log outside `logs/` | `digest-brain` on its next run; a human where it was hand-written |
   | Unfilled required slot | `digest-brain`, or `interview-brain` where the answer is only in someone's head |
   | Restated system-owned field | The human — rule 35 makes this a judgement about two pages |
   | Missing or stale `**Last reviewed:**` | The human who performs the procedure; nobody else can attest to it |
   | Unverified reconstructed step order | **The human only** — rule 36 exists because nothing else can confirm an order |
   | Restricted page with an undeclared remote | The human; one declaration line and it is theirs |
   | `logs/` page missing `handling-policy` among restricted siblings | The human — rule 37 bars anyone else deciding |

   Where a finding has an owning skill, say so and stop. Do not run it: this skill validates, and
   a validator that repairs cannot be trusted about what it found.
