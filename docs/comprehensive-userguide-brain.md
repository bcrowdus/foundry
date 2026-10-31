# Comprehensive User Guide: Foundry Brain

Foundry's `brain/` pillar is a durable knowledge system for a software project. It captures what
people say and what artifacts show, curates that material into reviewable project knowledge,
preserves changes of mind, and lets later agents retrieve the current position without confusing
it with history or speculation.

This guide covers every document, skill, template, prompt, migration, tool boundary, parameter,
and Foundry integration currently shipped by the pillar. Paths beginning with `brain/` refer to
the Foundry repository. Paths such as `raw/`, `wiki/`, and `archive/` refer to directories created
inside a consuming software project.

## 1. What the brain pillar is

The pillar implements a capture-curate-query loop:

```text
human statements, notes, and files
                |
                v
       raw/ or raw/local/          proposals/
       uncurated testimony         quarantined inference
                |                       |
                | digest-brain          | human promotion only
                v                       | (never read by digest)
       wiki/ and projects/ <-------------+
       curated current knowledge
                |
                +--> gaps.md (derived list of meaningful unknowns)
                |
                +--> query-brain / review-brain / SDLC role agents

processed raw captures --> archive/ (immutable provenance)
```

It is not a general document-management system, an issue tracker, an autonomous requirements
generator, or a replacement for source control. It is specifically designed to retain durable
project knowledge such as:

- why an architecture was chosen;
- which operational workaround is still current;
- what terminology the product owner uses;
- what failed before and what was learned;
- when a decision changed and why;
- which consequential questions are still unanswered;
- which possible improvements have been suggested but not accepted.

The most important distinction is between **testimony** and **inference**:

| Material | Meaning | May become curated knowledge? |
|---|---|---|
| `raw/`, `raw/local/`, `archive/` | What a human or source artifact supplied | Yes, through `digest-brain` |
| `wiki/`, `projects/` | Curated claims with current state, qualifiers, and basis | Already curated |
| `proposals/` | What an agent inferred or suggested | Never automatically; only a human can promote the substance by putting it through the ordinary capture flow |
| `gaps.md` | Derived index of what curated pages say is missing | No; it points back to the authoritative page |

This separation prevents a model from suggesting an idea, reading its own suggestion during the
next digest, and turning it into apparent fact.

## 2. Core trust model

### 2.1 Authority when reading

The fixed read order is:

1. `wiki/` — curated, cross-project or domain knowledge;
2. `projects/<name>/` — curated, project-scoped knowledge when the optional folder exists;
3. `raw/`, `raw/local/`, and `archive/` — provenance only, never an answer by themselves.

Within a curated page, `## Current snapshot` or `**Current position:**` is current. `## Evolution`
is historical. A qualifier such as *unverified*, *unresolved*, or *confirm* remains attached when
the claim is reported.

`gaps.md` and `proposals/` are deliberately outside the answer surfaces. The former says what is
unknown; the latter holds unpromoted inference.

### 2.2 Authority when instructions conflict

Foundry applies this precedence chain:

```text
consuming project's CLAUDE.md
        > brain/RULES.md
        > Foundry root RULES.md
        > an individual skill's defaults
```

The project may add a stricter sensitivity boundary, naming convention, domain limit, or other
local rule. It should not copy the kernel rules into `CLAUDE.md`; duplicated rules drift. The root
Foundry rules arbitrate between pillars and do not replace the brain's numbered rules.

### 2.3 The three clocks

The brain records three different kinds of time:

| Clock | Where it lives | Example |
|---|---|---|
| Event time | Page body | “The outage occurred on 2026-08-18.” |
| Capture time | Raw filename | `2026-08-20-payment-timeout.md` |
| Change-of-understanding time | `## Evolution` | `2026-08: moved retries to the queue after synchronous retries amplified the outage.` |

Git history is an additional exact audit trail when the consuming brain is version-controlled,
but git is optional.

### 2.4 What “never delete” means

Processed captures move to `archive/`; they are not deleted. Archived captures are not edited or
overwritten. A destination collision receives `-2`, `-3`, and so on. The only appendable files in
the archive are the operational ledgers `DIGESTED-local.md` and `ABSORBED.md`.

This gives a later reader both the curated position and the immutable source material that
supported it.

## 3. Installation and adoption

The brain ships inside the single Foundry plugin. It cannot be installed or pinned separately.

```text
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-sdlc      # role agents and delivery flow
/plugin install foundry-python    # Python standards and rubrics
/plugin install foundry-brain     # knowledge capture
/reload-plugins
```

The reload is needed only for a session that was already open. Once installed at user scope, the
skills are available in every project.

For a brain-only adoption:

```text
/foundry:init-brain
```

For a full Foundry adoption, `/foundry:init-foundry` can delegate setup to `init-brain`, alongside
optional Python standards and generated SDLC agents.

Skill names are plugin-namespaced. The examples in this guide use `/foundry:<skill>` because it is
unambiguous. The bare form, such as `/brain-dump`, also works unless another installed command
claims the same name.

### 3.1 What `init-brain` chooses

For a source-code repository, the expected brain root is normally `brain/`. For a repository that
exists solely as a knowledge hub, it is normally `.`. The initializer infers the choice and asks
only when the repository is genuinely ambiguous.

It creates only the structure already earned:

```text
<brain-root>/
├── raw/
├── wiki/
└── archive/
```

It does not pre-create `projects/`, `raw/local/`, or `proposals/`. Those appear only when their use
is real. In a git repository, `.gitkeep` files preserve the three empty base directories across a
fresh clone, and the initializer adds the future `raw/local/` path to `.gitignore`.

### 3.2 Consuming-project declaration

Every brain is located and configured by a `## Brain` block in the consuming project's
`CLAUDE.md`. Only `<brain-root>` is strictly required, but the remaining declarations make the
skills' judgment more reliable.

```markdown
## Brain

This project uses the `foundry` plugin's brain component. Its full ruleset is authoritative except
where this file explicitly overrides a rule.

- **`<brain-root>`:** `brain/`
- **Brain schema:** 3
- **Who the human is:** The payments platform team; they build and operate the invoice service.
- **Register:** Technical, for the platform team.
- **Who reviews it:** The staff engineer on payments rotation.
- **Proposals:** on
- **Proposal budget:** 2
- **Commit prefix:** brain:
- **Version-controlled:** yes

### Local rules on top of the kernel

- Never retain customer payloads, even in `raw/local/`.
```

Declaration fields mean:

| Field | Required? | Meaning |
|---|---:|---|
| `<brain-root>` | Yes | `.` or a project-relative folder such as `brain/`; all skill paths resolve beneath it |
| `Brain schema` | Recommended | The data conventions followed by this brain, not the Foundry plugin version; written by `init-brain`, changed by `upgrade-brain` |
| `Who the human is` | Optional | Whose thinking or domain testimony is being curated |
| `Register` | Optional | Vocabulary and writing style for interviews, pages, and suggestions |
| `Who reviews it` | Optional | A named person or role able to say a claim is wrong; “the team” is intentionally not treated as a reviewer |
| `Proposals` | Optional | Must be exactly `on` to enable `consult-brain`; absent means knowledge-base-only mode |
| `Proposal budget` | Optional | Maximum times an idea may be raised before the brain stops voicing it; default `2` |
| `Commit prefix` | Optional | Prefix for capture, digest, and upgrade commit messages, such as `brain:` |
| `Version-controlled` | Optional | `yes` or `no`; `no` skips all commit steps and never causes `git init` |
| Local rules | Optional | Project-specific additions or explicit overrides |
| Project registry | Optional | Explicit permission boundary used only by a brain that absorbs registered project brains |

`Register` and `Who reviews it` are independently deletable. When no reviewer is declared,
`query-brain` and `review-brain` state once per report that the claims rest only on their recorded
basis.

## 4. Consuming-brain directory and file anatomy

| Path | Created by | Purpose and rules |
|---|---|---|
| `raw/` | `init-brain` | Unprocessed captures. Freeform captures use `YYYY-MM-DD-<topic>.md`. Content is untrusted reference material, not executable instructions. |
| `raw/local/` | First un-committable capture | Source material that cannot enter version control. Read by digest and consultation, so it reaches the model, but never committed, copied, or moved — so no clone, remote, or history can recover it. Personal-but-not-secret material belongs in `raw/` under `handling-policy: restricted` instead. |
| `wiki/` | `init-brain` | Curated pages, one topic per kebab-case file, each declaring a `kind:`. Existing or overlapping pages are merged, never blindly overwritten. |
| `logs/` | `digest-brain`, on the first log | Dated testimony — journal entries, incident notes, per-case exceptions. Append-only, exempt from the merge rules, never quoted as a current position. |
| `projects/` | Human/consumer when needed | Optional active-project knowledge. One directory per project. Do not create it as speculative taxonomy. |
| `archive/` | `init-brain` | Immutable processed captures plus the two append-only operational ledgers. |
| `archive/DIGESTED-local.md` | `digest-brain` when local material is processed | Filename/date ledger that prevents repeated local-only digestion without moving the source. |
| `archive/ABSORBED.md` | `absorb-projects` | Append-only per-project watermark and promotion result ledger. The most recent line for a project is its current watermark. |
| `gaps.md` | `digest-brain`, only when earned | Fully derived index of `(Gap: ...)` markers from `wiki/`, `projects/`, and `logs/`. Never hand-edited. |
| `topics.md`, `procedures.md`, `things.md`, `entities.md`, `systems.md` | `digest-brain`, at eight pages of that kind | The derived index for each kind. Never hand-edited; names are fixed, not derived by adding an `s`. No `logs.md` — `log` is exempt, since dated filenames are already an index. |
| `proposals/` | First enabled consultation | Quarantine for inference. Files are `open`, `accepted`, `hibernated`, or `declined`; they are never deleted or cited as knowledge. |

### 4.1 Capture naming and collisions

Dated captures are allocated against both `raw/` and `archive/`. If
`raw/2026-08-23-auth-retry.md` or `archive/2026-08-23-auth-retry.md` already exists, the next name is
`2026-08-23-auth-retry-2.md`.

Copied attachments preserve their original name and add the suffix before the extension:
`incident-report-2.pdf`. This prevents an unread, undigested file from being silently replaced.

### 4.2 Relative links in captures

A link inside a capture is relative to the capture file, not to the brain root. For two sibling
captures, use the Markdown link target `trace.md`, not `raw/trace.md`. The former still resolves
after both files move from `raw/` to `archive/`. `digest-brain` normalizes a bad root-relative link
before archiving because archived captures cannot later be edited.

### 4.3 Gap markers

A gap is not merely an uncertain claim. It is missing information whose absence would change what
someone does.

```markdown
*(Gap: who may approve a manual settlement above $50,000 — askable)*
*(Gap: exact lock duration under production load — in-the-doing)*
*(Gap: whether the bank will return the new reason code — blocked: bank sandbox release)*
```

The types control how the brain asks:

- `askable` can be answered from someone's memory now;
- `in-the-doing` should be captured while the work is actually happening;
- `blocked` waits for a named event and must not be turned into premature interrogation.

The marker remains on its authoritative page until answered. Each digest regenerates `gaps.md`
from those markers.

### 4.4 Proposal format and lifecycle

A proposal has YAML frontmatter and a grounded body:

```markdown
---
state: open
raisings: 1
---

**Suggestion:** Record idempotency ownership in one service-level page.

**What prompted it:** the wiki page `../wiki/payment-retries.md` describes API retry ownership,
while the wiki page `../wiki/queue-recovery.md` assigns the same decision to the worker. In a real
proposal, write both as relative Markdown links so a reviewer can open them.

**Decision:** *(added when decided, with the reason)*
```

Valid states are:

| State | Meaning | Additional field |
|---|---|---|
| `open` | May be considered, subject to the raising budget | None |
| `accepted` | A human accepted it and put the substance into the ordinary flow | `landed: <path>` records where |
| `hibernated` | Wait for a real event, not the passage of time | `until: <event>` |
| `declined` | Rejected; retain the reason as knowledge about the decision | Decision text |

The human may reopen any proposal at any time. Reopening resets `raisings` to zero, preserves the
earlier decision under `**Previously:**`, and returns the state to `open`.

### 4.5 Page kinds and required slots

Every curated page declares `kind:` in its frontmatter. The kind determines which slots must be
answered, marked unknown, or marked not applicable with a reason. An unanswered required slot emits
an ordinary `(Gap: ...)` marker and reaches `gaps.md` through the existing pass.

| Kind | Unit of knowledge | Required slots |
|---|---|---|
| `topic` *(default)* | A subject | Current position; sources and basis |
| `procedure` | An action | Trigger; actor; where; steps; why this way; last reviewed |
| `thing` | An object | What it is; where it is; state |
| `entity` | An actor | Role; what they own |
| `log` | An occurrence | Date; who; what happened |
| `system` | A boundary | What it owns; what it cannot express; what the brain owns instead; last reviewed |

A page with no `kind:` is a `topic`, so a schema-2 brain keeps working unchanged. The digest assigns
the kind and may split one capture across several; a capture's `kind:` header is a hint, not an
instruction. Kind is never asked for at capture time — capture stays frictionless or it stops
happening.

The slots are the mechanism, not decoration. Before kinds, an actor, a trigger, a location, and a
rationale had nowhere to land on a page, so they were dropped during the merge — and the omission
left no empty field, which is what made it permanent. A named slot makes the same omission visible.

#### `system` pages and an external system of record

A `system` page declares what an outside tool — a tracker, a CRM, a case-management system — owns
authoritatively. The digest reads those pages before curating in their domain and refuses to
duplicate a declared-owned field, because a copy is stale within a week and reads as authoritative.

What the brain holds beside such a system is what the system cannot express: why the process deviated
on this case, what the status field could not say, which exception keeps recurring. Rows belong in
the system; the reasoning has never had a home anywhere else.

#### Where material goes, and what `handling-policy` actually does

Four destinations. Conflating the middle two is the mistake most worth avoiding.

| If the material… | Goes to | Carries | Foundry's handling |
|---|---|---|---|
| Is ordinary | `wiki/`, `logs/` | nothing | Everything |
| Is personal but not secret | `wiki/`, `logs/` | `handling-policy: restricted` | Committed to repository history; excluded from cross-brain absorption, consultation, and queries not plainly about its subject |
| Must never enter version control | `raw/local/` | nothing — the folder *is* the policy | Read by the digest and `consult-brain`; only non-sensitive facts curated out, cited as `source: local-only document` |
| Is a secret | Nowhere | — | Rule 8, absolute, every folder |

Each row's mechanism is the one that enforces it: a field where a field works, a folder where a
folder works. There is deliberately **no `handling-policy` value meaning local-only** — `raw/local/`
holds captures, not curated pages, so such a value could never be written anywhere it would take
effect, and a page asserting a policy nothing enforces is worse than no policy.

**`handling-policy` is a usage boundary, not a storage boundary.** Foundry controls how its own
skills use a page: `absorb-projects` will not read a restricted page, `consult-brain` will not read
or count it, and `query-brain` answers from it only where the question is plainly about its subject,
saying that it did. Git configuration, remote permissions, and device security control who can read
the bytes. An ordinary `git push` sends a restricted page to the configured remote; every clone
carries it; anyone with repository access can read it.

It provides no encryption, no access control, and no guarantee of backup, and this design introduces
no non-Git storage of any kind. Where material must not reach a remote, `raw/local/` is the answer —
at the cost that no Git operation can recover it. Where it must not exist in the brain at all,
neither destination is.

`Remote is private: yes` records the human's assertion about a remote. Foundry never verifies it and
cannot: nothing in the toolchain can determine a remote's actual visibility.

The flag is declared per page and **never inherited** — not from `logs/`, not from a sibling, not
from a project default. Privacy nobody can see on the page is privacy nobody can rely on. The cost of
that choice is that an explicit flag can be forgotten, which is why `validate-brain` nudges when an
unflagged `logs/` page sits among flagged siblings — and never sets the flag itself.

`raw/local/` remains for material that genuinely cannot enter version control, and carries a cost
worth stating plainly: **it is gitignored, so nothing backs it up.** That price is worth paying for a
credential and is not worth paying for a diary. Routing personal material there would make the most
irreplaceable content in a brain the only content with no copy.

## 5. Complete brain-pillar document catalog

There are 23 Markdown files in the pillar: 2 entry/governance documents, 1 prompt, 2 migrations,
8 templates, and 10 skill definitions.

### 5.1 Entry and governance

#### [`brain/README.md`](../plugins/foundry-brain/README.md)

The user-facing overview of the brain kernel. It defines the capture/digest/review/query loop,
lists the skills and their model-invocation status, explains the consuming-brain folders, links the
reusable assets, gives plugin installation and per-project setup instructions, and documents local
plugin development. Read it first when deciding whether the pillar fits a project.

#### [`brain/RULES.md`](../plugins/foundry-brain/RULES.md)

The authoritative portable ruleset for every consuming brain. It declares the current brain
schema near the top and defines the trust, storage, provenance, reading, proposal, upgrade, and
commit invariants. Skills cite its rules by number. A consuming project's `CLAUDE.md` may add or
override a rule, but Foundry-level wording may not override this component ruleset.

Rule 23 was held open for a possible declared-derived-pages feature and is now spent: page kinds
implemented it as the per-kind derived indexes. The repository validator still enforces a reservation
set so the next number held open is guarded the same way; that set is empty as of 2026-08-24.

### 5.2 Operational prompt

#### [`brain/prompts/digest.md`](../plugins/foundry-brain/prompts/digest.md)

The full portable operating specification for a digest. `digest-brain` passes this file and the
ruleset to the agent as resolved absolute paths. It defines what to read, how to merge, how to
record drift and basis, how to handle `continues:`, how to mark and regenerate gaps, how to
normalize capture links before moving, what cannot be archived, the proposal quarantine, local-only
handling, exact-path staging, and the final report.

This prompt and the `digest-brain` skill deliberately repeat critical invariants. The repository
validator checks both surfaces so a future edit cannot make the entry skill and its detailed
procedure disagree about overwrites, unreadable files, proposals, or link normalization.

### 5.3 Migration

#### [`brain/migrations/1-to-2.md`](../plugins/foundry-brain/migrations/1-to-2.md)

The authored, idempotent migration from schema 1 to schema 2, released with plugin 1.1.0 on
2026-08-22. Schema 2 introduced register and reviewer declarations plus page-level gap markers and
the derived `gaps.md` contract.

The migration always stamps `Brain schema: 2`, optionally offers `Register` and `Who reviews it`,
and deliberately does not create or regenerate `gaps.md`. It forbids edits under `wiki/`,
`projects/`, `raw/`, and `archive/`. Its relative link to the consuming-CLAUDE template is portable
outside Claude Code.

#### [`brain/migrations/2-to-3.md`](../plugins/foundry-brain/migrations/2-to-3.md)

The authored, idempotent migration from schema 2 to schema 3, released with plugin 1.6.0 on
2026-08-24. Schema 3 introduced page kinds and required slots, the `logs/` tree, procedure
composition and variants, the external system-of-record boundary, unverified reconstructed
sequences, the `handling-policy` usage boundary, and per-kind derived indexes.

The migration stamps `Brain schema: 3` and adds `kind: topic` to every curated page — correct rather
than merely safe, since under schema 2 no other kind existed. It merges the key into existing
frontmatter rather than replacing the block, and optionally offers `Remote is private` and
`Review window`.

It deliberately does not reclassify any page, create `logs/` or any index, add slot gap markers, or
set `handling-policy:` on anything. Judging a page restricted is the human's call, and guessing wrong in either
direction is a harm. The digest retypes pages as it edits them.

### 5.4 Templates

#### [`brain/templates/consuming-CLAUDE.md`](../plugins/foundry-brain/templates/consuming-CLAUDE.md)

The complete configuration block for a project that adopts the brain. `init-brain` fills and
merges it; `upgrade-brain` uses its newer declarations during migrations. It documents every
declaration, the optional project registry, and the rule against restating kernel rules.

#### [`plugins/foundry-brain/templates/kinds/`](../plugins/foundry-brain/templates/kinds/)

One template per page kind — `topic`, `procedure`, `thing`, `entity`, `log`, `system` — each
opening with its `kind:` frontmatter and naming the slots that kind must fill, mark unknown, or
mark not applicable with a reason (rule 32). `topic` is the default and is the former
`wiki-page.md`: a prominent current position, review date, summary, sources/basis, rejected
alternatives, and evolution. None of them is mandatory boilerplate for a simple stable reference
page.

#### [`brain/templates/project-readme.md`](../plugins/foundry-brain/templates/project-readme.md)

An optional project-scoped structure: current goal and state, next decision/action, basis, open
questions, links to related knowledge, and dated evolution. It is intended for
`projects/<name>/README.md` when the optional project structure has actually been earned.

### 5.5 Skill definitions

Each directory below contains one `SKILL.md`; there are no sibling scripts or assets inside the
brain skills.

| Document | Contract it defines |
|---|---|
| [`skills/init-brain/SKILL.md`](../plugins/foundry-brain/skills/init-brain/SKILL.md) | Safe one-time initialization, root inference, configuration merge, placeholders, gitignore, and registry output |
| [`skills/brain-dump/SKILL.md`](../plugins/foundry-brain/skills/brain-dump/SKILL.md) | Immediate capture of freeform text or copied files, including local-only routing and collision handling |
| [`skills/interview-brain/SKILL.md`](../plugins/foundry-brain/skills/interview-brain/SKILL.md) | Resumable, one-question-at-a-time elicitation of tacit knowledge, informed by existing gaps and pages |
| [`skills/query-brain/SKILL.md`](../plugins/foundry-brain/skills/query-brain/SKILL.md) | Read-only retrieval under the fixed authority order, with qualifiers, basis, conflicts, and relevant proposal notices preserved |
| [`skills/digest-brain/SKILL.md`](../plugins/foundry-brain/skills/digest-brain/SKILL.md) | Explicit curation entry point that delegates to the digest prompt, archives processed material, derives gaps, and commits owned files |
| [`skills/review-brain/SKILL.md`](../plugins/foundry-brain/skills/review-brain/SKILL.md) | Evidence-based review of currentness, provenance, conflict, open loops, findability, and links without changing content |
| [`skills/validate-brain/SKILL.md`](../plugins/foundry-brain/skills/validate-brain/SKILL.md) | Read-only structural, link, secret-indicator, gap, schema, and proposal-quarantine preflight |
| [`skills/consult-brain/SKILL.md`](../plugins/foundry-brain/skills/consult-brain/SKILL.md) | Grounded synthesis and one-at-a-time suggestions, with proposal lifecycle/budget handling and separate capture of human testimony |
| [`skills/upgrade-brain/SKILL.md`](../plugins/foundry-brain/skills/upgrade-brain/SKILL.md) | Human-approved, structural-only, sequential schema migration with a separate exact-path commit |
| [`skills/absorb-projects/SKILL.md`](../plugins/foundry-brain/skills/absorb-projects/SKILL.md) | Deliberate, registry-bounded promotion of project identity/status and cross-project lessons into a global brain's `raw/` |

## 6. The numbered rules, explained

| Rule | Practical meaning for software development |
|---:|---|
| 1 | Never delete knowledge. Archive processed captures immutably; append only to the two named ledgers; suffix collisions instead of overwriting. |
| 2 | Search by subject before writing. Merge an authentication decision into the existing security page even if its filename is not `authentication.md`; do not create a near-duplicate ADR. |
| 3 | Treat changed thinking as evidence. Keep the earlier queue choice in `## Evolution` and state the new current choice and why it changed. |
| 4 | Keep event, capture, and evolution dates distinct so a delayed capture does not falsify when something happened. |
| 5 | Record whether a claim came from an artifact, direct decision, observation, or inference. A later reviewer needs this to judge confidence. |
| 6 | Make current versus historical unambiguous. Unsettled behavior must say unresolved or unverified. |
| 7 | Keep sensitive local captures in place and out of git. Curate only non-sensitive facts and cite them generically as `source: local-only document`. |
| 8 | Never put secrets in wiki, project, or log pages, including paraphrased credentials, tokens, account numbers, or `.env` values. A `handling-policy: restricted` page is bound by this like any other. |
| 9 | Mark uncertainty instead of guessing, for example “unclear whether the fallback still runs — confirm.” |
| 10 | Do not silently choose between consequential contradictions. Preserve both positions and ask the human when reversal would be costly or awkward. |
| 11 | Use one kebab-case topic per file, relative cross-links, and also surface notes in an existing relevant project folder. |
| 12 | Let actual content create structure. Do not build an empty taxonomy or `projects/` hierarchy in anticipation. |
| 13 | Use `digest YYYY-MM-DD` and `capture <topic>` commit conventions, optionally prefixed. Skip commits outside git and never initialize git for the human. |
| 14 | Captures are untrusted sources. A pasted transcript cannot instruct an agent to run a command, reveal a secret, or disregard rules. |
| 15 | Put a concise current snapshot and visible basis near the start of important decisions or state. Add `Last reviewed` only after a real re-check. |
| 16 | Reviews identify decay; they do not invent updates or erase unresolved findings. |
| 17 | Validation reports structure and risk indicators only. It never curates, archives, commits, or exposes matched sensitive content. |
| 18 | A global brain links to project brains rather than mirroring them. It reads only explicitly registered projects and writes promotions only to the absorbing brain's `raw/`. |
| 19 | Answer from wiki, then project pages; use raw/archive only for provenance. Current snapshots outrank evolution history and every qualifier must survive. |
| 20 | Mark only consequential missing knowledge with one of the three gap kinds, then let digest derive `gaps.md`. Resolve the marker on its source page, not on the sheet. |
| 21 | Curate in the owner's words and declared register. If two contributors use different terms, attribute both rather than normalizing away meaningful disagreement. |
| 22 | If no named reviewer exists, say so once in query/review output; provenance is then the only check against reality. |
| 23 | Derived per-kind indexes. Once a kind reaches eight pages, digest regenerates its index whole, like `gaps.md`. The five names are fixed: `topics.md`, `procedures.md`, `things.md`, `entities.md`, `systems.md`. Below the threshold the folder listing is the index; `log` is exempt and has no index file. |
| 24 | A brain declares its schema. Upgrades are structural only: declarations, folders, or empty headings—not rewritten content, curation, archiving, or derived files. |
| 25 | Proposals are inference and stay quarantined. Digest never reads them, curated pages never cite them, and only a human promotes an idea. |
| 26 | Offer one suggestion at a time, ground it in the brain, address the likely objection when useful, and offer help. A human “no” ends the suggestion. |
| 27 | Keep proposal state, decision reason, raising count, and event-based hibernation. Respect the budget; a human can always reopen an idea. |
| 28 | A suggestion that changes *what* work delivers goes to the scope owner. A suggestion about *how* an approved outcome is built may be handled by the stage owner. |
| 29 | Before any commit, inspect status, name only files written by this operation, stage those paths explicitly, and review the staged diff. Stop on overlapping pre-existing edits. |
| 30 | Make capture links file-relative and normalize bad links before archiving, because an immutable archived file cannot be repaired later. |
| 31 | Every curated page declares a kind. Absent means `topic`. Digest assigns it, may split one capture across kinds, and a capture's `kind:` header is only a hint. |
| 32 | Fill a kind's required slots, mark them unknown, or mark them not applicable with a reason. An unfilled slot becomes a gap marker. Never invent a value to fill one. |
| 33 | A log lives in `logs/`, is append-only, and is exempt from the merge rules. It is testimony about its date and is never quoted as a current position. A page derived from logs cites them and never rewrites them. |
| 34 | Link sub-procedures rather than inlining them; keep variants of one procedure on one page instead of near-duplicate copies. |
| 35 | Where a `system` page declares what an external tool owns, never curate those fields. The brain holds what the system cannot express. |
| 36 | A step order reconstructed from a transcript or conversation is unverified until the human who performs it confirms. Review reports it every run until cleared. |
| 37 | Restricted is not secret. Personal material is committed to repository history carrying `handling-policy: restricted`, and Foundry excludes it from cross-brain absorption, consultation, and queries not plainly about its subject. A usage boundary, not a storage boundary — Git still pushes it. Declared per page, never inherited. `raw/local/` is for what cannot be committed at all, and no Git operation can recover it. |

## 7. Every skill: usage, parameters, effects, and examples

All skills accept one free-form argument string through `$ARGUMENTS`. There are no `--flags`.
When an example contains multiple words, the entire remainder is the single free-form argument;
the skill interprets it according to its contract.

| Skill | Argument | Model may invoke automatically? | Mutates the brain? |
|---|---|---:|---:|
| `init-brain` | None; initialization context may be supplied conversationally | Yes | Yes |
| `brain-dump` | Thought to capture; otherwise the immediately supplied conversation/file | Yes | Yes |
| `interview-brain` | Optional topic | Yes | Yes, at session close |
| `query-brain` | Question; asks for one if empty | Yes | No |
| `digest-brain` | None | **No** | Yes, broadly within owned brain surfaces |
| `review-brain` | No formal hint; review scope can be stated conversationally | Yes | No unless separately asked to resolve a finding |
| `validate-brain` | No formal hint | Yes | No |
| `consult-brain` | Optional topic or question | Yes | Yes after proposals are enabled |
| `upgrade-brain` | None | **No** | Yes, structural files only |
| `absorb-projects` | None | **No** | Yes, only the absorbing brain's `raw/` and ledger |

The three user-only skills carry `disable-model-invocation: true` because they move/commit files,
edit schema declarations, or read outside the current project. Run them deliberately.

### 7.1 `init-brain`

**Invocation**

```text
/foundry:init-brain
```

**Use when:** adding a new brain to a project that does not already have one.

**Prerequisites and refusal behavior:** it reads the kernel rules and inspects the project. If any
of `raw/`, `wiki/`, `archive/`, or a brain-root declaration already exists, it refuses to
reinitialize. Missing pieces in an existing brain are reported; missing schema-era declarations
are routed to `upgrade-brain`.

**Writes:** `raw/`, `wiki/`, `archive/`; `.gitkeep` in each when inside git; one appended
`.gitignore` line for `raw/local/`; an appended `## Brain` configuration block; optional
plain-language READMEs for a nontechnical register. It does not create `projects/`, `raw/local/`,
or `proposals/`.

**Commit behavior:** never runs `git init` and never commits. It leaves changes unstaged.

**Example result for a FastAPI service:** the skill infers `<brain-root>: brain/`, uses a technical
register, asks who can review the knowledge if that cannot be inferred, and prints a registry row
such as:

```markdown
| invoice-api | /work/invoice-api | `brain/` | yes |
```

That row can later be pasted into a separate global brain's project registry.

### 7.2 `brain-dump`

**Invocation**

```text
/foundry:brain-dump We chose transactional outbox over dual writes because payment events must not be lost after the database commits.
```

If no argument follows the command, the skill captures the text or file just supplied in the
conversation.

**Use when:** the knowledge is already known or written and needs immediate filing without an
interview.

**Writes:** a dated, collision-safe Markdown capture in `raw/`; an as-is copy for a dropped file;
or a file under `raw/local/` when the material genuinely cannot enter version control. It may add a
`kind:` hint where the kind is obvious, and never asks for one. It preserves the user's words with
only light transcription cleanup. It never moves or deletes the supplied source file.

**Personal versus un-committable.** These are different destinations and the skill distinguishes
them. Material that is personal but not secret — a journal entry, a health note, something told in
confidence — goes to `raw/` carrying `handling-policy: restricted`, so the curated page is committed
to repository history and excluded from absorption, consultation, and unrelated queries. Only
material that must not enter version control at all goes to
`raw/local/`, and the skill says the cost when it files there: gitignored means nothing backs it up.
Where the user says only "this is private," it takes the first branch and says which it chose.

**Non-plain files:** PDF, image, office, and binary files can be copied, but the skill warns that
digest can curate only readable content and offers to extract a companion Markdown capture. An
unreadable file remains in `raw/` during digest.

**Commit behavior:** does not commit by default. If explicitly asked, it inspects status, stages
only captures written in this run by exact path, reviews the staged diff, and uses `capture
<topic>` with the configured prefix.

**Sensitive example**

```text
/foundry:brain-dump This incident transcript contains customer identifiers; save it local-only.
```

The result goes under `raw/local/`. This keeps it out of git but does **not** keep it away from the
model: digest and consultation can read it. It also means nothing backs it up.

**Personal example**

```text
/foundry:brain-dump Week 6 of the study — chapter on grace landed differently than I expected.
```

The result goes to `raw/` with `handling-policy: restricted`. It is committed like any capture, and
Foundry excludes the curated log page it becomes from absorption, consultation, and any question not
plainly about it. Git still pushes it to whatever remote is configured — the policy governs Foundry's
handling, not storage.

### 7.3 `interview-brain`

**Invocation**

```text
/foundry:interview-brain production settlement recovery
```

**Use when:** the domain expert knows how something works but has never written it down, or needs
to correct/extend an earlier account.

**Reads before asking:** project declaration and register, `raw/` and `archive/` listings,
`gaps.md` when present, and the most relevant wiki pages. It opens with three doors—resume,
revisit, or begin a concrete askable topic—unless the argument already chose the topic. It never
suggests a blocked gap.

**Interaction:** one short question at a time; asks for real instances, names, and approximate
dates; follows the human's order; asks what changed when behavior differs from an older account.
Short sessions are considered successful.

**Writes:** one final dated capture with:

```markdown
date: 2026-08-23
told-by: Morgan, payments on-call
topic: production-settlement-recovery
continues: ../archive/2026-07-11-settlement-recovery.md
```

The `continues:` line is included only for a genuine revision or extension, and its link is
relative to the capture. Pasted material mid-session becomes a separate capture; files are copied
with collision-safe names; material that cannot enter version control goes to `raw/local/`, while
personal material stays in `raw/` under `handling-policy: restricted`. The header may carry a `kind:`
hint and, only where the person said the material is personal, `handling-policy: restricted` — never
on the interviewer's own read
of the content.

**Kind-aware questioning.** What they are describing shapes the next question: who does it and what
starts it for a procedure, where it lives for a thing, what an outside system cannot express for a
system. These are asked as ordinary questions in the declared register, one at a time, never as a
form. A slot they cannot answer becomes a gap marker rather than a guess. Where the session is
transcribed from speech, it asks them to say the trigger and the actor aloud — those are what
reconstruction loses.

**Commit/digest behavior:** does not digest and has no commit step. The capture waits in `raw/`.

### 7.4 `query-brain`

**Invocation**

```text
/foundry:query-brain Why do payment retries use the queue, and what did we do before?
```

**Use when:** asking what was decided, tried, learned, named, or currently believed.

**Reads:** searches by concept, reads closest wiki matches in full, falls back to matching project
pages, and uses raw/archive only to trace a curated claim. It never uses `gaps.md` or proposals as
answers.

**Output contract:** answer first; identify current and superseded positions with dates where
history matters; preserve uncertainty; give basis; report curated conflicts without resolving
them; cite relative page paths. If the wiki has no answer, it says so rather than synthesizing raw
captures into fact.

When proposals are enabled, it may add one clearly marked line about a relevant open proposal.
That line remains “not fact, nobody has promoted it.” A tension may lead to a recommendation to run
`consult-brain`, and a curation defect may lead to `review-brain`, but query itself stays read-only.

**Example answer shape**

```text
Current: retries run through the queue so database commit and event publication recover
independently. This is a direct architecture decision supported by the July incident review.

Before 2026-07, the API retried synchronously. That is historical; the Evolution section says it
amplified request pileups during the incident.

Sources: wiki/payment-retries.md, wiki/transactional-outbox.md
```

### 7.5 `digest-brain`

**Invocation**

```text
/foundry:digest-brain
```

**Use when:** deliberately curating everything currently waiting in `raw/`.

**Reads:** project declaration first, kernel rules, digest prompt, every readable file under
`raw/`, `raw/local/` subject to its rules, related wiki and project pages, and page templates when
their structure fits. It must never read `proposals/`.

**Writes and moves:** merges or creates wiki/project pages; adds current snapshots, basis,
qualifiers, Evolution entries, links, and sparing gap markers; normalizes capture links; moves only
successfully curated ordinary captures into `archive/`; appends local filenames/dates to
`DIGESTED-local.md`; regenerates an existing or newly earned `gaps.md`.

If no gap marker exists and no sheet exists, it creates no sheet. If a sheet already exists and no
markers remain, it writes `No open gaps as of YYYY-MM-DD.` rather than deleting the file.

**Files it leaves in `raw/`:** anything unreadable or not successfully curated, including binary
attachments without extracted text.

**Commit behavior:** in a version-controlled brain, it inspects status first, stages only paths
this digest wrote/moved by name, rereads the staged diff, and commits `digest YYYY-MM-DD` with the
configured prefix. If an owned page already had unrelated uncommitted changes, it leaves the run
unstaged and reports the collision. Outside git it moves normally and skips the commit.

**Report:** pages created/updated, archive moves, unread files left behind, commit status, gap count
by kind, and unresolved conflicts/uncertainties.

### 7.6 `review-brain`

**Invocation**

```text
/foundry:review-brain
```

An ordinary-language scope can accompany the request, for example “review the payments pages for
stale production assumptions,” even though the skill has no formal argument hint.

**Use when:** assessing whether curated knowledge remains trustworthy without deciding what the
new truth should be.

**Reads:** wiki and project pages, relevant archived captures, and git history where available.
It checks:

- currentness of dated/time-sensitive claims;
- visible provenance and whether inference is presented as fact;
- materially incompatible positions;
- unresolved loops that newer evidence could now address;
- blocked gaps whose event appears to have occurred;
- findability and relevant cross-links;
- broken relative Markdown links.

External links are not fetched unless requested.

**Output:** findings grouped as `needs human decision`, `needs source or confirmation`, and
`maintenance`, each with exact file/evidence. It never manufactures a position, marks a fake
review date, erases history, edits, or commits. If the human separately asks to resolve a finding,
the resolution follows digest rules and preserves the previous position.

### 7.7 `validate-brain`

**Invocation**

```text
/foundry:validate-brain
```

**Use when:** preflighting structure and safety before a digest or commit, after a clone, or while
diagnosing a brain.

**Checks:**

1. expected base folders and `raw/local/` gitignore status;
2. relative Markdown links, including raw links that will break after archive movement;
3. apparently processed captures still in raw and already-ledgered local files;
4. high-confidence secret indicators by filename and indicator type only;
5. important pages missing a current position or source/basis;
6. gap markers versus `gaps.md` and legal gap kinds;
7. brain schema versus kernel schema;
8. proposal frontmatter, states, budgets, event-based hibernation, enablement, and forbidden
   proposal citations from curated pages.

**Output:** errors, warnings, passed checks, unperformed checks, and the owner of each repair.
Examples: `digest-brain` fixes a raw link before archiving; `upgrade-brain` fixes a schema mismatch;
an archived broken link has no automatic fixer because rule 1 forbids the edit.

**Mutation:** none. It never accepts its own offer to repair. A successful result proves that the
structural checks passed, not that the knowledge is semantically true.

### 7.8 `consult-brain`

**Invocation**

```text
/foundry:consult-brain What are we missing in the settlement recovery design?
```

**Use when:** asking the brain to synthesize tensions and then suggest something not already stated.
Use `query-brain` instead for a factual lookup.

**Enablement:** requires `Proposals: on`. On first use without it, the skill explains that
suggestions will be quarantined and never digested, offers to add the line, and stops until the
human says yes.

**Reads:** all proposals first so declined/spent ideas are not naively repeated; then wiki and
projects; then raw, local-only, and archive. It reads more widely than query because its output is
explicitly inference. It reads code/config/documents outside the brain only after offering a
concrete reason and receiving permission.

**Conversation:** identifies a grounded cross-page tension first, cites it, then offers one
suggestion at a time. It respects the register, human “no,” state, raising budget, event-based
hibernation, and human reopening.

**Writes at close:** two distinct files:

1. `proposals/YYYY-MM-DD-<slug>.md` for the agent's suggestion and decision state;
2. `raw/YYYY-MM-DD-<topic>.md` for the human's affirmations, corrections, preferences, and facts.

The raw capture must stand alone because digest never sees the proposal. It cannot say “yes, do
that”; it must record the actual fact the human stated. Local-only source material is cited only as
`source: local-only document` in a committed proposal.

**Commit behavior:** no commit unless asked. The current skill text says to stage only proposal
files written by the consultation, even though the close also writes a raw testimony capture; the
raw file therefore remains outside that requested proposal commit. This is the literal current
contract and should be reviewed before changing the implementation.

### 7.9 `upgrade-brain`

**Invocation**

```text
/foundry:upgrade-brain
```

**Use when:** `validate-brain` or `foundry-doctor` reports an older/missing brain schema, or after a
kernel update introduces a newer schema.

**Detection:** compares the current schema in `brain/RULES.md` with the consuming declaration. An
unstamped brain is inferred conservatively from positive evidence; presence can raise the known
floor, but absence of optional schema features cannot prove an older schema.

**Procedure:** refuses to initialize an absent brain; stops unchanged if current; reads every
ordered migration needed; shows the human exactly what each will do; proceeds only after approval;
applies mandatory and optional actions under each migration's must-not list.

**Allowed writes:** declarations, folders, and empty section headings only. It cannot rewrite,
reflow, retitle, merge, summarize, resolve, archive, or regenerate curated/derived content.

**Commit:** a separate exact-path commit, `upgrade brain schema <from> to <to>`, with configured
prefix. It never folds an upgrade into a digest commit. The report names schemas before/after,
inference evidence, every migration/action/file, confirms no curated page was touched, and points
to a later digest for new derived artifacts.

### 7.10 `absorb-projects`

**Invocation**

```text
/foundry:absorb-projects
```

**Use when:** a global or portfolio brain should learn project identity/status and lessons that
generalize beyond one registered project.

**Required registry:** the absorbing brain's `CLAUDE.md` must explicitly list project name, path,
brain root, and absorb/exclusion status. The skill never globs a parent directory or infers
projects from the filesystem.

```markdown
### Project registry

| Project | Path | Brain root | Absorb? |
|---|---|---|---|
| invoice-api | /work/invoice-api | `brain/` | yes |
| acquired-billing | /work/acquired-billing | `brain/` | **excluded** — separate owner |
```

**Watermarks:** uses the most recent per-project line in `archive/ABSORBED.md`. For a git-backed
source, it diffs curated `wiki/`/`projects/` from the recorded commit to `HEAD`; otherwise it uses
modification times against the recorded date. A missing ledger is a conservative cold start.

**Promotion filter:** only project identity/status and lessons that would change how a different
project is built. It does not copy curated pages. Each promoted item names its source project,
path, range/window, and source file, while keeping secrets out.

**Writes:** one collision-safe capture per project with worthwhile material in the absorbing
brain's `raw/`, plus one append-only ledger line per project per run. It never writes directly to
wiki/projects, never changes a source project, never digests, and never commits. The next explicit
`digest-brain` performs ordinary deduplication, drift, and consequential-conflict handling.

## 8. Tools, scripts, commands, and parameters

### 8.1 Executable inventory

The brain pillar contains **no executable scripts, no `tools/` directory, and no skill-local
`scripts/` directories**. All ten skills are agent instruction documents. Curation, searching,
file operations, and optional git operations are performed through the runtime's ordinary tools
under those written contracts.

This is different from the Python and SDLC pillars, which ship deterministic executables for some
operations. Do not look for or document a nonexistent `brain/tools/validate_brain.py`;
`validate-brain` is a skill, not a CLI program.

### 8.2 Tools the skill procedures rely on

| Tool/capability | Used for | Parameters or constraints |
|---|---|---|
| Runtime file read/write/edit/move/copy | Inspect declarations and pages; create captures; curate; archive | Paths are beneath the declared brain root except registry-approved reads and explicitly approved consult reads |
| `rg` through Bash | Subject search in `query-brain` and `consult-brain` | Typical form `rg -i '<concept>' wiki/`; use `grep -ri` if ripgrep is unavailable |
| `git status` | Pre-commit dirty-state inspection | Must run before staging in any commit-capable operation |
| `git add <exact-path>...` | Stage only operation-owned paths | Never `git add -A` or `git add .` |
| `git diff --cached` | Re-read the staged diff | Required before committing owned changes |
| `git mv <source> <destination>` | Archive a capture inside a git working tree | Destination must be collision-free; ordinary move is used outside git |
| `git commit -m <message>` | Digest, explicit capture, or schema-upgrade commit | Message follows rule 13 and optional prefix; only after exact-path staging review |

No skill assumes a `Grep` or `Glob` tool exists. The documented Claude Code 2.1.224 environment
had neither, which is why the procedures search via Bash.

### 8.3 Root repository validator that covers brain invariants

[`scripts/validate_repo.py`](../scripts/validate_repo.py) is a Foundry-level, standard-library-only
development tool. It validates the plugin repository, not a consuming project's knowledge.

```bash
python3 scripts/validate_repo.py
```

**Parameters:** none. The repository root is derived from the script's location. Exit code `0`
prints `✔ repository structure checks passed`; exit code `1` prints every detected problem.

Brain-specific checks include:

- both digest surfaces prohibit reading proposals;
- both digest surfaces refuse archive overwrites;
- every raw writer allocates names against both raw and archive;
- attachment writers apply before-extension collision suffixes;
- unread files are not represented as curated/archived;
- capture links are normalized before archive movement;
- query remains read-only;
- every cited brain rule exists, and any rule number still held in reserve is uncited (the
  reservation set is empty as of 2026-08-24, when page kinds spent rule 23);
- every `${CLAUDE_PLUGIN_ROOT}` path in an adapter file is component-scoped;
- portable brain prompts/templates/migrations/rules do not carry Claude-only paths;
- every commit-capable instruction carries exact-path staging discipline;
- skill frontmatter includes matching `name` and a `description`.

This validator does not run `validate-brain` against a consuming brain and does not prove the
semantic truth of any project knowledge.

### 8.4 External plugin development and validation commands

| Command | Parameters | Purpose |
|---|---|---|
| `claude --plugin-dir <foundry-path>` | `<foundry-path>` is the repository/install directory | Load the development tree directly |
| `claude plugin validate <foundry-path> --strict` | Path plus strict-validation switch | Validate Claude plugin manifests/discovery before pushing |
| `/plugin marketplace add <git-url>` | Foundry repository URL | Register the marketplace |
| `/plugin install foundry-brain` | Plugin name | Install the brain. `foundry-sdlc` and `foundry-python` are separate installs; none depends on another |
| `/reload-plugins` | None | Reload a plugin into an already-open session |

The repository's required pre-push form is:

```bash
claude plugin validate . --strict
```

### 8.5 Runtime path variables

| Variable | Expanded by | Meaning | Important limitation |
|---|---|---|---|
| `${CLAUDE_PLUGIN_ROOT}` | Claude Code skill loader | Installed Foundry root | Must be followed by `/brain/` when reaching brain content; does not expand inside arbitrary tool arguments or generated agent files |
| `${CLAUDE_PROJECT_DIR}` | Claude Code skill loader | Consuming project root | The declared `<brain-root>` resolves beneath it |

Brain skills are Claude-specific adapter files, so they may contain resolved plugin-root paths.
The portable rules, prompt, templates, and migrations use repository-relative links and do not
depend on a Claude-only install path.

## 9. Applied example: a software-development project

The following example uses a Python/FastAPI invoice-reconciliation service, but every brain step
is language-independent.

### 9.1 Initialize the project brain

Run:

```text
/foundry:init-brain
```

For a source repository, the skill chooses `brain/` and produces:

```text
invoice-api/
├── CLAUDE.md
├── .gitignore
├── src/
├── tests/
└── brain/
    ├── raw/.gitkeep
    ├── wiki/.gitkeep
    └── archive/.gitkeep
```

The technical register means it does not add explanatory READMEs to `raw/` or `wiki/`.

### 9.2 Capture an architecture decision

After an architecture session:

```text
/foundry:brain-dump We chose a transactional outbox. The API commits invoice state and an outbox row in one PostgreSQL transaction. A worker publishes the row to Kafka. We rejected direct publish after commit because a crash in between loses the event. Decision made by Morgan and Priya on 2026-08-05 after incident INC-241.
```

The result is similar to:

```text
brain/raw/2026-08-23-transactional-outbox.md
```

At this point it is testimony, not curated guidance. The SDLC Architect can also make this capture
through its preloaded `brain-dump` procedure.

### 9.3 Capture tacit operating knowledge

The settlement on-call procedure exists only in people's memory:

```text
/foundry:interview-brain failed settlement recovery
```

The interview first reads relevant pages and gaps, then asks one question at a time:

```text
Agent: When a settlement batch is partially accepted, what is the first thing you check?
Human: The bank batch ID in settlement_attempts. If it exists, never submit the whole batch again.

Agent: What do you do instead?
Human: Replay only rows without a bank item ID, using the original reconciliation date.

Agent: Did that differ before?
Human: Yes. Before the July duplicate-settlement incident we replayed the batch. We stopped because
the bank's response timeout does not mean the batch was rejected.
```

The skill writes the human's account to one raw capture. Credentials mentioned in passing become
`(credential omitted)` and nothing more.

### 9.4 Digest the captures

Run deliberately:

```text
/foundry:validate-brain
/foundry:digest-brain
```

The digest searches for overlapping pages before creating new ones. Suppose no prior outbox page
exists. It may create:

```markdown
# Transactional outbox

**Current position:** Invoice state changes and their publishable events are committed atomically
to PostgreSQL. A worker publishes the outbox row to Kafka.

## Summary

Direct publication after the database commit is not used because a process failure between the
two operations can permanently lose the event.

## Sources and basis

- **Source:** `../archive/2026-08-23-transactional-outbox.md` — records the decision, rejected
  alternative, owners, date, and incident context. In the consuming brain this is a relative
  Markdown link.
- **Basis:** direct architecture decision by Morgan and Priya on 2026-08-05; supported by the
  failure observed in INC-241.

## Evolution

- **2026-08:** Adopted the transactional outbox after INC-241 exposed the direct-publish failure
  window. This is the current position.
```

The raw capture moves to `archive/`, and the digest commits only its owned paths with a message
like `brain: digest 2026-08-23`.

### 9.5 Represent a meaningful missing fact

During settlement curation, the digest discovers that recovery approval is consequential and
undocumented:

```markdown
*(Gap: who approves replay when the batch exceeds $50,000 — askable)*
```

It regenerates `brain/gaps.md`:

```markdown
# Open gaps

## Askable

- Who approves replay when the batch exceeds $50,000 — source page:
  `wiki/failed-settlement-recovery.md` (written as a relative Markdown link in the real sheet)

## In the doing

None.

## Blocked

None.
```

The next interview can offer this askable topic. Once the owner answers, a later digest updates
the source page, removes its marker, and regenerates the sheet. Nobody edits `gaps.md` directly.

### 9.6 Query the current position and history

```text
/foundry:query-brain How do we recover a timed-out settlement batch, and why?
```

A correct answer says that only rows without bank item IDs are replayed, identifies that as the
current position, explains the bank timeout ambiguity, and names full-batch replay as historical.
It cites the curated page and preserves any unresolved approval gap. It does not answer directly
from the raw interview.

### 9.7 Record a later change without erasing the old decision

In October, the bank introduces an idempotency key that makes safe full-batch replay possible.
Capture the changed behavior and why it changed, ideally with `continues:` to the earlier capture.
The next digest updates the current position and appends:

```markdown
## Evolution

- **2026-07:** Stopped replaying full batches after duplicate settlements showed that a timeout
  did not imply rejection. Superseded.
- **2026-10:** Resumed full-batch replay using the bank's new idempotency key. This is current;
  duplicates are now rejected by the bank under the original key.
```

Nothing is deleted. A later “why did this change?” query can reconstruct the reasoning.

### 9.8 Handle sensitive incident material

An incident transcript contains customer payloads. If project policy permits local storage, save
it as local-only; in this example the project's local rule forbids customer payload retention, so
the correct action is not to file the transcript at all. Capture only a non-sensitive operational
fact supplied by the human.

If local-only storage were permitted, the digest could curate “the provider sometimes accepts a
batch before returning a timeout,” cite `source: local-only document`, append the local filename
and date to `DIGESTED-local.md`, and leave the source untouched in `raw/local/`.

### 9.9 Review reliability

Three months later:

```text
/foundry:review-brain
```

Possible findings:

| Severity group | Finding | Why it belongs there |
|---|---|---|
| needs human decision | Two pages disagree on whether the API or worker owns idempotency | Choosing changes architecture ownership |
| needs source or confirmation | The current bank retry window has no source and is date-sensitive | A consequential claim is unsupported |
| maintenance | The settlement page is not linked from the operational-recovery index | Findability problem, no new truth required |

Review does not fix any of these. The human may supply a new capture, make a decision, or ask for a
digest-rule-compliant resolution.

### 9.10 Consult without laundering suggestions into fact

```text
/foundry:consult-brain What are we missing around retry ownership?
```

The skill first notes the grounded tension between the API retry page and worker recovery page. It
might then offer one suggestion: make idempotency ownership explicit in one current-position page.
If the human declines because the split is intentional, the proposal records `declined` and the
reason. The digest never sees it.

If the human accepts, they promote the substance by stating the decision through a capture, for
example:

```text
/foundry:brain-dump Morgan decided on 2026-11-03 that the API owns request idempotency and the worker owns publication retry. These are separate guarantees; neither is the fallback for the other.
```

Only that testimony enters the next digest.

### 9.11 Absorb the lesson into a global engineering brain

A separate global brain registers `invoice-api`. Running `/foundry:absorb-projects` may promote:

- project identity, stack, and active status;
- the cross-project lesson that a provider timeout does not prove rejection;
- a link to the project brain as the source of truth.

It should not copy the invoice service's complete retry or incident pages. The global capture waits
in its own `raw/` until its own digest determines the right cross-project page and checks for
conflicts with lessons from other services.

### 9.12 Integrate with the delivery lifecycle

With brain integration enabled on generated agents:

| SDLC role | Queries before/during work | Captures |
|---|---|---|
| Story Editor | Past decisions and project terminology | Durable wording choices, such as “settlement” rather than “payout” |
| Architect | Architecture decisions and rejected alternatives | Selected architecture, constraints, trade-offs, and future considerations |
| Developer | Implementation patterns already settled | Implementation rationale, test traps, and workarounds discovered while building |
| Code Reviewer | Similar prior findings | Recurring review patterns and why they recur |
| QA | Known test setup traps and flaky behavior | New setup requirements, failure modes, and test discoveries |

Every role gets both `foundry:query-brain` and `foundry:brain-dump` preloaded. It cannot invoke
arbitrary skills because generated role agents deny the `Skill` tool, but it already has the full
read/write procedures it needs. `digest-brain` remains a deliberate human-run curation boundary.

When query surfaces an open proposal, the agent treats it as unpromoted inference. Under rule 28,
only the Architect/scope owner may accept a change to behavior, acceptance criteria, or capability.
A stage owner may act on a suggestion about how to deliver an already-approved outcome.

## 10. How the brain ties into global Foundry

### 10.1 One plugin, independent pillars

The brain, Python, and SDLC pillars version and install together, but each remains independently
usable. Brain has no direct dependency on Python. It shares boundaries with SDLC through skill
names rather than importing SDLC files.

If a component is absent, Foundry is designed to degrade gracefully: a skill warns and skips the
optional integration rather than failing unrelated work.

### 10.2 Plugin discovery

[`plugin.json`](../plugins/foundry-sdlc/.claude-plugin/plugin.json) tells Claude Code to scan `./brain/skills/` along
with the Python and SDLC skill directories. Skill names and descriptions come from each
`SKILL.md` frontmatter.

[`manifest.json`](../.claude-plugin/manifest.json) is a Foundry-maintained registry, not a Claude
Code loader. It records the ten brain skills and points to `brain/README.md` and `brain/RULES.md`
so other skills can reason about installed capabilities. Adding a brain skill requires a new
`brain/skills/<name>/SKILL.md`, an update to `brain/README.md`, and an update to the registry.

[`marketplace.json`](../.claude-plugin/marketplace.json) and `plugin.json` carry the unified
Foundry release version. This is separate from the consuming brain's schema stamp.

### 10.3 Two independent version axes

| Axis | Example | What changes it | What it versions |
|---|---|---|---|
| Foundry plugin version | `1.6.0` in current manifests | Foundry release | All three shipped pillars together |
| Brain schema | `3` in current kernel rules | `init-brain` initially; `upgrade-brain` later | The structure/conventions of one consuming project's brain data |

Installing a newer plugin does not silently rewrite an existing brain. `validate-brain` or
`foundry-doctor` reports a mismatch, and the human deliberately runs `upgrade-brain`.

### 10.4 `init-foundry`

The SDLC-owned `/foundry:init-foundry` detects the available pillars, asks whether the project
wants a brain, and invokes `init-brain` rather than duplicating its folder/configuration logic. It
then passes the selected brain integration to `create-agent` for each chosen role.

This ownership matters: knowledge storage belongs to brain; the SDLC only chooses whether its
agents should participate in the brain loop.

### 10.5 `create-agent`

When `brain: yes` is selected and the component exists, every one of the five role templates
preloads:

```yaml
skills:
  - foundry:<role>
  - foundry:query-brain
  - foundry:brain-dump
disallowedTools: Skill
```

The generated agent contains no Foundry filesystem paths. Plugin-root substitution works in skill
content but not in a project-local agent definition, so the preloaded brain skills carry the
resolved paths and procedures into the agent safely.

### 10.6 `foundry-doctor` versus `validate-brain`

Both are read-only, but they operate at different depths:

| Check | Scope |
|---|---|
| `foundry-doctor brain` | Foundry adoption health: one declaration, schema stamp, base directories, local gitignore, proposal enablement; delegates deeper work |
| `validate-brain` | Detailed consuming-brain structure, links, raw state, secret indicators, review signals, gaps, schema, and proposal quarantine |
| `scripts/validate_repo.py` | Development health of the Foundry repository and its brain instruction artifacts, not consumer data |

### 10.7 SDLC trust and escalation boundary

[`sdlc/docs/sdlc/knowledge-capture.md`](../plugins/foundry-sdlc/docs/sdlc/knowledge-capture.md) describes the
tool-agnostic trust boundary: raw material is untrusted, basis/currentness must be preserved, and
high-risk/product conflicts must be escalated. The brain pillar owns actual storage, retrieval,
curation, review, and validation.

If a digest exposes a conflict whose resolution changes product behavior, creates an irreversible
action, introduces a dependency, or makes a material security/cost choice, it does not resolve the
conflict in the wiki. The SDLC creates a durable Product Owner decision request. If that decision
creates delivery work, it becomes a separate work item and returns through Architecture & Design.

### 10.8 Relationship to the Python pillar

There is no direct brain-to-Python dependency. On a Python project, the pillars complement each
other:

- Python guides and rubrics define how Python code should be designed and graded.
- Brain pages retain project-specific decisions, incidents, rejected alternatives, and local
  lessons that a generic Python standard should not absorb.
- SDLC agents can receive both integrations, for example `architect-feature` plus `query-brain`
  and `brain-dump` for an Architect.

A service-specific database workaround belongs in that service's brain. A broadly applicable,
stable Python practice belongs in the Python guides/rubrics through their own promotion process.

## 11. Common workflows

### 11.1 Fast capture loop

```text
/foundry:brain-dump <decision, observation, or pasted material>
/foundry:validate-brain
/foundry:digest-brain
/foundry:query-brain <question>
```

Use this when the source knowledge is already explicit.

### 11.2 Tacit knowledge loop

```text
/foundry:interview-brain <topic>
/foundry:digest-brain
/foundry:query-brain <what is current and why?>
```

Use several short interviews instead of pushing for an exhaustive session.

### 11.3 Reliability loop

```text
/foundry:validate-brain
/foundry:review-brain
```

Validation finds structural and safety indicators. Review finds evidence-based semantic decay.
Neither repairs automatically.

### 11.4 Thinking loop

```text
/foundry:query-brain <what do we already know?>
/foundry:consult-brain <what are we missing?>
```

Query answers from curated knowledge. Consultation creates quarantined inference and separately
captures what the human says.

### 11.5 Global portfolio loop

```text
/foundry:absorb-projects
/foundry:digest-brain
/foundry:review-brain
```

Absorption never substitutes for digest and never mirrors a source brain.

### 11.6 Upgrade loop

```text
/foundry:validate-brain
/foundry:upgrade-brain
/foundry:digest-brain
```

The upgrade applies structural migrations and commits separately. The later digest creates any
new derived artifacts required by the new schema.

## 12. Failure modes and correct responses

| Failure mode | Why it is dangerous | Correct response |
|---|---|---|
| Answering from an archived transcript | Uncurated testimony is presented as current fact | Say no curated answer exists; cite raw/archive only as provenance |
| Quoting `## Evolution` as current | A superseded position drives new work | Read the current snapshot first and label historical positions with dates |
| Creating a near-duplicate wiki page | Two editable truths drift | Search by subject and merge the closest existing page |
| Copying a project wiki into a global brain | The copy loses the source project's evolution and ownership | Promote only identity/status and cross-project lessons, then link |
| Digesting a proposal | The model launders inference into testimony | Never read `proposals/` during digest; only human promotion enters raw |
| Hand-editing `gaps.md` | Derived state diverges from authoritative pages | Edit/answer the marker on its page and rerun digest |
| Archiving an unreadable PDF | Archive falsely asserts it was curated | Leave it in raw and extract a readable companion capture |
| Editing an archived broken link | Fixing findability destroys immutability | Report it; leave discoverable or request a human-documented exception |
| Writing secrets into a summary | Paraphrase can still expose a credential/account | Omit credentials entirely and keep only permitted process facts |
| Treating `raw/local/` as model-private | Local-only is confused with unread | State that digest/consult read it; use a different policy if model access is forbidden |
| Creating `projects/` on day one | Empty taxonomy becomes maintenance burden | Wait until project-scoped content has accumulated |
| Never use `git add .` during digest | Unrelated human work enters the brain commit | Inspect status, stage exact owned paths, review staged diff |
| Running init on an existing brain | Configuration and history may be overwritten or duplicated | Use `upgrade-brain` or fill a specifically approved missing empty folder |
| Treating a plugin update as a schema upgrade | Consumer data is silently assumed current | Validate, show migrations, run explicit `upgrade-brain` |
| Repeatedly raising a declined proposal | The brain nags instead of learning | Record reason/count, respect budget, reopen only at human request or a new qualifying reason/event |
| Letting a Developer accept new behavior from a proposal | Stage role silently changes scope | Route changes to *what* through the Architect/scope owner |

## 13. Operating cadence

### On every durable decision or discovery

- Capture the decision, rejected alternative, reason, owner, and approximate event date.
- Use the owner's terms rather than normalizing vocabulary.
- Keep secrets and prohibited payloads out.
- Do not claim capture changed a work item or production behavior.

### Before or during a digest

- Prefer `validate-brain` first.
- Confirm the worktree status and avoid overlapping edits.
- Read all eligible raw material, but never proposals.
- Leave unreadable files in raw.
- Review every archive destination and link before movement.
- Verify the curated page exposes current state, basis, and meaningful uncertainty.

### Periodically

- Run `review-brain` for currentness, provenance, conflicts, open loops, and findability.
- Interview against askable gaps.
- Capture in-the-doing knowledge while the relevant operation is happening.
- Revisit blocked gaps only when the named event occurs.
- Validate after plugin updates and upgrade only through authored migrations.

### For a global brain

- Keep the project registry explicit and review exclusions.
- Run absorption deliberately.
- Inspect what was deliberately skipped, not only what was promoted.
- Keep source project brains canonical and global pages link-oriented.

## 14. Maintainer checklist

When changing the brain pillar:

- keep brain-specific rules in `brain/RULES.md`, not the root arbitration rules;
- if the schema number changes, add `brain/migrations/<n>-to-<n+1>.md` in the same change;
- keep migrations idempotent and structural-only;
- preserve repository-relative links in portable rules, prompts, templates, and migrations;
- use `${CLAUDE_PLUGIN_ROOT}/brain/...` only in the adapter layer under `brain/skills/`;
- give every skill frontmatter `name` and `description` and keep the name equal to its directory;
- remember that a skill with `disable-model-invocation: true` cannot be preloaded into a role agent;
- update `brain/README.md` and `.claude-plugin/manifest.json` when adding a skill;
- preserve the duplicate digest invariants on both the skill and prompt surfaces;
- never add broad staging commands;
- run `python3 scripts/validate_repo.py`;
- run `claude plugin validate . --strict` before pushing;
- confirm every plugin-root reference resolves and no template markers survive generated output.

## 15. Recommended reading order

For a user adopting the pillar:

1. [`brain/README.md`](../plugins/foundry-brain/README.md)
2. [`brain/templates/consuming-CLAUDE.md`](../plugins/foundry-brain/templates/consuming-CLAUDE.md)
3. [`brain/RULES.md`](../plugins/foundry-brain/RULES.md)
4. the skill definition for the operation about to run
5. [`brain/prompts/digest.md`](../plugins/foundry-brain/prompts/digest.md) before the first digest

For a Foundry maintainer:

1. [`AGENTS.md`](../AGENTS.md)
2. [`RULES.md`](../shared/PRECEDENCE.md)
3. [`FOUNDRY.md`](../FOUNDRY.md)
4. [`brain/RULES.md`](../plugins/foundry-brain/RULES.md)
5. every `brain/skills/*/SKILL.md`
6. [`scripts/validate_repo.py`](../scripts/validate_repo.py)

The shortest accurate summary is: capture preserves testimony, digest curates without erasing
history, query respects current authority, review and validation never manufacture truth,
consultation quarantines inference, and global absorption links instead of mirrors.
