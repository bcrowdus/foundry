# Validate the Brain

Read the consuming project's `CLAUDE.md` (under the project root) and
[RULES.md](../RULES.md) first. This is a read-only
preflight: do not edit, archive, delete, or commit anything.

Then read `<brain-root>/BRAIN-RULES.md` where it exists: the brain's own rules, added to the
kernel's. Where it changes a rule, it wins, unless that rule is locked; a `## Changed` entry
naming a locked rule is not applied, and the report says so (*Locked rules* in
[RULES.md](../RULES.md)).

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
   of [RULES.md](../RULES.md); the brain's is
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
9. **Check every page declares a real kind.** Report as an **error**: a `kind:` value outside
   `topic`, `procedure`, `thing`, `entity`, `log`, `system` (rule 31). Report as a **warning**: a
   curated page with no `kind:` at all, naming `digest-brain` as the fixer. Such a page is still
   *read* as a `topic`, so nothing breaks — but it is counted as a topic and never appears in its
   real kind's index, which is an index wrong by omission and read as complete. That silence was the
   defect this warning exists to end. A brain where *no* page carries a `kind:` is a schema-2 brain
   and is check 7's finding, not this one's — say it once there rather than once per page.
10. **Check every `handling-policy` value is real.** Report as an **error**: any `handling-policy:`
    value other than `restricted` (rule 37). This check fails **closed** on purpose. An unrecognised
    value — `handling-policy: privat`, `handling-policy: private`, `handling-policy: true` — reads as
    *not restricted* to every skill that enforces rule 37, so a single typo silently disables
    absorption, consultation, and query exclusions on the one page whose owner deliberately asked for
    them. That is the worst failure this kernel has: the protection disappears and nothing says so.
    An absent key is not a finding — no key means an ordinary page, which is the default.
11. **Check required slots are filled or visibly empty.** For each page's kind, confirm the slots
    named in `templates/kinds/<kind>.md` are present, marked unknown, or
    marked not applicable with a reason (rule 32). **A required slot may be a frontmatter key rather
    than a section heading** — `lives-in:` on `entity` and `thing`, `reads-from:` and `submits-into:`
    on `procedure`. Check both kinds of slot the same way. Report omissions as **warnings** — rule 32
    permits *not applicable, with a reason*, and a validator cannot judge whether a reason is a good
    one. Name the slot, never guess at its value.

    **Separate the two states, and aggregate the second.** A slot that is **absent** from the page is
    the invisible omission rule 32 exists to end: report it per page, naming `upgrade-brain` or
    `digest-brain` as the fixer. A slot that is **present and empty** is a complete, honest state —
    the page is admitting what it does not know — so report those as **counts by kind and slot**
    ("14 `entity` pages carry an empty `lives-in:`"), with the paths listed once beneath, never as
    one finding per page. After an upgrade most of a brain's slots are present and empty by design,
    and a validator that emitted a warning for each would bury every other finding in the report on
    exactly the run where the other findings matter most. Say plainly that an empty slot is a
    backlog, not a defect.

    **One slot is exempt from this aggregation: `**Step order:**` on a `procedure`.** Empty there
    carries a meaning of its own — rule 36 reads it as *not yet assessed*, which is untrusted — so
    check 16 reports it per page and this check leaves it out of the counts entirely.
12. **Check logs are where logs go.** Report as an **error**: a page whose `kind: log` sits outside
    `<brain-root>/logs/`, or a page inside `logs/` whose kind is not `log` (rule 33). This one is an
    error rather than a warning because it is unambiguous and structural — nothing about it needs
    judgement. Also report as a **warning** a `logs/` filename that is not `YYYY-MM-DD-<topic>.md`,
    optionally suffixed `-2`, `-3` for a same-day, same-subject entry — that suffix is correct, not a
    defect.
13. **Check the system-of-record boundary.** Where a `system` page declares fields it owns, report as
    a **warning** any curated page that appears to restate one of them (rule 35). Report it as a
    *candidate*, not a violation: whether two pages say the same thing cannot be settled
    mechanically, and the cost of a false positive here is a human reading one page. Where the
    restating page carries a `lives-in:`, `reads-from:`, or `submits-into:` naming that system, say
    so — the page has already admitted where the data is owned, which makes the candidate a much
    stronger one.
14. **Check the system back-pointers resolve.** For every `lives-in:`, `reads-from:`, and
    `submits-into:` value, take the part **before the first `/`** and confirm it is the filename stem
    of a page whose `kind:` is `system` (rule 35). Report as a **warning**: a stem matching no page,
    or matching a page that is not a `system`. **Never check what follows the slash** — a board, a
    table, or a queue name is deliberately not a link and has no page by design, and flagging it
    would push someone into creating exactly the mirror pages rule 35 forbids. A value reading *not
    applicable* with a reason is correct and is not a finding.
15. **Check no source cites a curated page.** Report as a **warning**: a link into `wiki/` or
    `projects/` appearing under a `## Sources and basis` section (rule 5). A source names an archived
    capture, a log entry, a named person, or a direct observation; a wiki link is a relation and
    belongs under `## Related`. Cited as a source it makes a claim look grounded when it was only
    passed along, and the real source is a hop further away or nowhere. A link into `logs/` is
    **correct** and is not a finding — a log is testimony, the same category as a capture (rule 33).
16. **Check procedures and systems have been reviewed, and check every step order's provenance.**
    Report as a **warning**: a `procedure` or `system` page with no `**Last reviewed:**` line, or one
    older than the project's declared **Review window** (default 12 months where undeclared). Rule 15
    makes this required for these two kinds alone — a stale instruction is worse than an absent one.

    Then check `**Step order:**` on every `procedure` (rule 36). The three recognised forms are
    `stated in sequence — <who>, <when>`, `reconstructed — unverified`, and
    `reconstructed — confirmed by <who> on <YYYY-MM-DD>`:

    - **Absent or empty** → **warning**, fixer `digest-brain` or `upgrade-brain`. This is *not yet
      assessed*: nobody has had the source in hand and judged it, so the order **is not trusted
      meanwhile** — say that plainly, because a reader who is not told will read a blank slot as
      neutral. **Do not call these unverified**: the digest clears this state on its own the next time
      it edits the page, and labelling it with the form only a human can clear puts the wrong owner on
      what is usually most of a brain's procedures. Report them together as a count with the paths
      beneath, since after an upgrade every procedure is in this state by design.
    - **`reconstructed — unverified`** → **warning**, fixer **the human only**. This is the stronger
      statement: someone looked, the material was unordered. Rule 36 exists because nothing else can
      confirm an order. Report these **per page**, never folded into the count above — there are
      normally few of them and each one is a real request for someone's time.
    - **Any value outside the three forms** → **error**. This fails **closed** for the same reason
      check 10 does: an unrecognised value reads as *not confirmed* to everything that enforces rule
      36, which is the safe direction — but a typo in the confirmed form (`reconstruced — confirmed
      by …`, `reconstructed – confirmed by …` with an en dash) silently discards a real human
      confirmation, and a typo in the stated form quietly leaves a trusted order reading as
      reconstructed. Either way the page now says something nobody wrote. Report the value and the
      page; never guess which form was meant.

    **`**Step order:**` is the one required slot check 11 does not aggregate.** Check 11 counts an
    empty slot as a backlog line because empty there means only *the answer is missing*. Here empty
    says something about the page — the order is not trusted and nobody has assessed it — so it is
    reported here and left out of check 11's counts. Reporting it in both places would state the same
    thing twice at two different severities, and the aggregated version would be the one that reads as
    harmless.

    **The two states are counted separately and never summed into one number.** "11 not yet assessed,
    1 reconstructed and unverified" is the report; "12 unverified" is the report that wastes someone's
    afternoon confirming eleven orders nothing had yet looked at.

    A `procedure` carrying `stated in sequence` with a who and a when is correct and silent. **Never
    infer reconstruction from the sources a page cites**: a speaker narrating work while performing it
    legitimately produces a stated order from a voice transcript, so a source-based heuristic would be
    wrong exactly where it felt most confident. The declaration is the only evidence.
17. **Check restricted pages against the remote.** Where the brain holds any
    `handling-policy: restricted` page, is inside a git working tree with a remote, and the project
    has not declared `Remote is private`, report a **warning**. **Never claim to know the remote's
    visibility** — this skill cannot determine it, and `Remote is private: yes` records the human's
    assertion rather than a verified fact. Report the combination, say plainly that the check is
    about a missing declaration and not about the remote itself, and let the human declare it once. Report **counts
    and paths only, never content**: rule 17 bars a validator from exposing what it matched, and that
    bar matters most on exactly these pages.
18. **Nudge on an unflagged log among flagged siblings.** Where a `logs/` page carries no `handling-policy`
    key and its neighbours do, report a **warning** that it may have been meant as restricted. Rule 37
    makes the flag explicit and never inherited, which is deliberate — and the cost of that choice is
    that it can be forgotten, so this check exists to catch the omission. **Never set the flag.**
    Guessing a page restricted is as wrong as guessing it unrestricted, and only the human decides.
19. **Check the per-kind indexes exist and match.** Rule 23 carries no page-count threshold, so
    report as a **warning**: a kind holding at least one curated page with no index file
    (`topics.md`, `procedures.md`, `things.md`, `entities.md`, `systems.md` — names fixed, not
    derived by adding an `s`); an index listing a page that no longer exists or no longer carries
    that kind; or a page of that kind missing from its index. All three name `digest-brain` as the
    fixer, which regenerates every index wholly each run. There is no `logs.md` and its absence is
    never a finding — `log` is exempt. **Never write or repair an index**: it is derived, and a
    validator that regenerates what it checks cannot be trusted about what it found.
20. **Check the brain's own rules file.** Where `<brain-root>/BRAIN-RULES.md` exists, report as an
    **error**: a `## Changed` entry naming a rule number that [RULES.md](../RULES.md) does not
    define, or naming a rule listed under its *Locked rules* — a locked rule may be added to, never
    replaced, so the entry is not applied. Report as a **warning**: a `## Changed` entry that gives
    no reason. A brain with no `BRAIN-RULES.md` is valid — say nothing. Report only; never edit the
    file.
21. Report `errors`, `warnings`, and `passed checks` concisely. State exactly what was not checked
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
   | Unknown `kind:`, missing `kind:`, or a log outside `logs/` | `digest-brain` on its next run; a human where it was hand-written |
   | Unfilled required slot | `digest-brain`, or `interview-brain` where the answer is only in someone's head |
   | Restated system-owned field | The human — rule 35 makes this a judgement about two pages |
   | `lives-in` / `reads-from` / `submits-into` naming no `system` page | `digest-brain`, or the human where the `system` page has simply never been written |
   | A curated page cited under `## Sources and basis` | The human — moving it to `## Related` is a judgement about what the real source was |
   | Missing, stale, or incomplete per-kind index | `digest-brain` regenerates every index each run |
   | Missing or stale `**Last reviewed:**` | The human who performs the procedure; nobody else can attest to it |
   | `**Step order:**` absent or empty | `digest-brain` on its next run, or `upgrade-brain`; *not yet assessed* and not trusted until then — **not** the human's to clear |
   | `**Step order:**` reads `reconstructed — unverified` | **The human only** — rule 36 exists because nothing else can confirm an order |
   | `**Step order:**` outside the three recognised forms | The human — a typo here either discards a real confirmation or hides a trusted order, and only its author knows which was meant |
   | Restricted page with an undeclared remote | The human; one declaration line and it is theirs |
   | `logs/` page missing `handling-policy` among restricted siblings | The human — rule 37 bars anyone else deciding |
   | `BRAIN-RULES.md` changing a locked or missing rule | The human; the entry is theirs, and only they know what was meant |

   Where a finding has an owning skill, say so and stop. Do not run it: this skill validates, and
   a validator that repairs cannot be trusted about what it found.
