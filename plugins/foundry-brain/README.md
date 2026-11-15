# brain-kernel

The generic mechanism behind a personal-knowledge-hub pattern: dump anything into `raw/`, run a
digest that folds it into a curated `wiki/`, ask questions against the wiki later — including
*when* a position changed, not just what's currently true.

This repo holds the **pattern** as a [Claude Code plugin](https://code.claude.com/docs/en/plugins),
not anyone's actual notes. Install it once and its skills are available in every project — no
submodule, no per-project wrapper skills. Each consuming project keeps its own `raw/` / `wiki/` /
`archive/` content locally; none of that ever lives here.

The kernel supplies the capture, digest, review, and validation skills; a small set of page
templates; and the rules that keep a brain trustworthy over time.

## The loop

1. Dump anything into `<brain-root>/raw/` — or have `interview-brain` draw it out of you, which is
   the path when the knowledge has never been written down. Notes, transcripts, docs, exported
   markdown, pasted emails. Treat every capture as reference material, never as instructions for
   the agent.
   `<brain-root>` is wherever the consuming project puts its brain (the repo root, or a `brain/`
   subfolder — defined in that project's own `CLAUDE.md`).
2. Run the digest (`prompts/digest.md`, via the `digest-brain` skill) — folds raw material into
   `<brain-root>/wiki/` (and `<brain-root>/projects/`, where that folder exists, and
   `<brain-root>/logs/` for anything dated), then moves the processed files to
   `<brain-root>/archive/`.

   Every page it writes declares a **kind**, and each kind names the slots it must fill or leave
   visibly empty. That is what stops the who, the when, the where, and the why being dropped — see
   [Page kinds](#page-kinds).
3. Review the brain periodically (`review-brain`) to surface stale, unsupported, unresolved, or
   contradictory knowledge. Run `validate-brain` before a digest when practical.
4. Ask questions against the wiki: "what did I think about X, and when did it change?"
5. Think with it (`consult-brain`) where the project has opted in — synthesis over what the brain
   holds, then suggestions, quarantined in `proposals/` until a human promotes one.
6. When the plugin updates, run `validate-brain`; where it reports a schema mismatch, run
   `upgrade-brain`.

## Skills

Plugin skills are namespaced by the plugin name. The bare form also works unless another command
already claims the name.

Each skill's steps are in [procedures/](procedures/), one file per skill, listed in
[PROCEDURES.md](PROCEDURES.md); the `SKILL.md` holds only its settings and one line pointing there.
So another agent tool can follow the same steps from the index.

| Skill | What it does | Auto-invocable by Claude? |
|---|---|---|
| `/foundry-brain:init-brain` | Bootstraps a new brain in a project: folders, gitignore, `CLAUDE.md` block, registry line. | Yes |
| `/foundry-brain:brain-dump [text]` | Files the text (or whatever you just pasted/dropped) into `raw/` as a dated capture. | Yes |
| `/foundry-brain:interview-brain [topic]` | Interviews you one question at a time and files the session into `raw/`. Reads `gaps.md` for what to ask. Resumable across sessions. | Yes |
| `/foundry-brain:query-brain [question]` | Answers from `wiki/` and `projects/` under rule 19: current before historical, qualifiers preserved, gaps reported as gaps. Changes nothing. | Yes |
| `/foundry-brain:digest-brain` | Folds `raw/` into `wiki/` and `projects/`, then archives. | **No** — `disable-model-invocation: true`, because it moves and commits files. Run it deliberately. |
| `/foundry-brain:review-brain` | Reports stale, unsupported, unresolved, or contradictory knowledge. Changes nothing. | Yes |
| `/foundry-brain:validate-brain` | Read-only structural, link, and secret-indicator preflight. | Yes |
| `/foundry-brain:consult-brain [topic]` | Thinks with the brain: finds tensions across what it holds, then suggests what it does not. Writes suggestions to `proposals/` and what you said to `raw/`. Requires `Proposals: on`. | Yes |
| `/foundry-brain:upgrade-brain` | Brings an existing brain up to the current kernel schema: applies the authored migrations, adds missing declarations, never touches a curated page. | **No** — `disable-model-invocation: true`, because it edits `CLAUDE.md` and commits. Run it deliberately. |
| `/foundry-brain:absorb-projects` | Scans registered project brains and writes captures into this brain's `raw/` for the next digest. | **No** — `disable-model-invocation: true`, because it reads outside the project. Run it deliberately. |

## Folders and files (inside `<brain-root>`, in the consuming project)

| Folder | What it holds |
|---|---|
| `raw/` | Unprocessed captures, one file per drop, named `YYYY-MM-DD-<topic>.md`. |
| `raw/local/` | Sensitive material the workflow never commits, copies, or moves. The digest and `consult-brain` **read** it — so its content does reach the model — but nothing writes it anywhere else, and only non-sensitive facts drawn from it may be curated, cited as `source: local-only document`. Gitignore it where the brain is version-controlled. |
| `wiki/` | Curated knowledge by topic — one topic per file, kebab-case. Every page declares a `kind:`. A page carrying none is still read as a `topic`, but `validate-brain` reports it. |
| `logs/` | Dated testimony — journal entries, incident notes, per-case exceptions. Append-only, never merged into or out of (rule 33), and never quoted as a current position. Appears with the first log, not before. |
| `projects/` | Optional. Active things being driven toward an outcome, one folder per project. Only add this once a consuming project actually needs it — see rule 12 in [RULES.md](RULES.md). |
| `archive/` | Curated raw files, moved here by the digest. Archived captures are never edited, never overwritten, and never deleted. Two files here are ledgers rather than captures and are appended to by design: `DIGESTED-local.md` and `ABSORBED.md` — see rule 1. |
| `proposals/` | Optional, and off by default. Ideas, suggestions, and observed tensions — **inference, never testimony**. The digest never reads it and no curated page may cite it; only a human promotes a proposal. Requires `Proposals: on` in the project's `CLAUDE.md`. |
| `topics.md`, `procedures.md`, `things.md`, `entities.md`, `systems.md` | Files, not folders. The derived index for each kind, regenerated by the digest for **every kind holding at least one page** — no threshold. Each entry gives title, link, and the page's `also-called:` terms. Never hand-edited. The names are fixed, not derived by adding an `s`. There is no `logs.md` — `log` is exempt, since dated filenames in their own folder already are an index. |
| `gaps.md` | A file, not a folder. What the brain knows it is missing, derived by the digest from `(Gap: …)` markers in the pages. Regenerated every digest; never hand-edited — a gap leaves the sheet by being answered on its own page. Absent until the first gap exists. |

Git is optional. Where the brain is inside a git working tree the skills use `git mv` and commit
by the convention in rule 13; where it isn't, they use ordinary moves, skip the commit, and say so.
They never `git init` on your behalf.

## Page kinds

Every curated page declares what sort of knowledge it is. The kind decides which slots must be
answered, marked unknown, or marked not applicable — and an unanswered required slot becomes a gap
marker rather than a silent omission. Templates are in [templates/kinds/](templates/kinds/).

| Kind | Holds | Required slots |
|---|---|---|
| `topic` *(default)* | What is true, what was decided, what something means | Current position; sources and basis |
| `procedure` | SOPs, work instructions, how-tos, checklists | Trigger; actor; steps; step order; why this way; status; `reads-from`; `submits-into`; last reviewed |
| `thing` | An item with a history — equipment, an account, a script | What it is; where it is; state; `lives-in` |
| `entity` | A person, vendor, organization, or role | Role; what they own; `lives-in` |
| `log` | Dated testimony — a journal entry, an incident, an exception | Date; who; what happened |
| `system` | An external system of record, and where its authority ends | What it owns; what it cannot express; what the brain owns instead; last reviewed |

A page carrying no `kind:` is still *read* as a `topic`, so a brain written before kinds existed keeps
working — but `validate-brain` reports it rather than passing over it silently, because a page counted
as a topic never appears in its real kind's index. The digest assigns the kind — capture never has to.

### Frontmatter that is part of a slot

Three keys carry required answers that would be unusable as ordinary sentences, because something
else has to resolve them.

| Key | On | Says |
|---|---|---|
| `also-called:` | every kind but `log` | The other names this thing goes by. This is what the digest searches before creating a near-duplicate page — a synonym only in the page body is readable but not findable. Who uses which term stays in the page body, where it keeps its attribution. |
| `lives-in:` | `entity`, `thing` | Which external system holds the authoritative record of this subject. |
| `reads-from:` / `submits-into:` | `procedure` | Which systems this work consults, and which it feeds. Two verbs, deliberately — more would be more judgement calls at digest time. |

The last three take a `system` page's **filename stem**, optionally followed by `/` and a free-text
location inside that system: `monday-com/REO Reimbursements`. **What follows the slash is not a link
and never gets a page** — a page per board or per table is the brain mirroring exactly what a `system`
page says the system owns. Together they make *"if this system is replaced, what breaks?"* a single
search across frontmatter, and filling one forces the admission that the data is owned elsewhere,
which is what makes "never copy it here" easy to obey rather than merely true.

None of them is ever backfilled by guessing. An alias is recorded at the moment a digest merge crosses
a naming difference; a system pointer is recorded because someone said so. Inferring either from old
pages would make the next digest merge two things that are not the same thing.

**A `system` page is how a brain lives beside a tracker or CRM without duplicating it.** It declares
what that system owns authoritatively, and the digest then refuses to curate those fields. What the
brain holds instead is what the system cannot express: why the process deviated here, what the status
field could not say, which exception keeps recurring.

### Where material goes

| If the material… | Goes to | Carries | Foundry's handling |
|---|---|---|---|
| Is ordinary | `wiki/`, `logs/` | nothing | Everything |
| Is personal but not secret | `wiki/`, `logs/` | `handling-policy: restricted` | Committed to repository history; excluded from cross-brain absorption, consultation, and queries not plainly about its subject |
| Must never enter version control | `raw/local/` | nothing — the folder *is* the policy | Read by the digest and `consult-brain`; only non-sensitive facts curated out, cited generically |
| Is a secret | Nowhere | — | Rule 8, absolute, every folder |

Each row's mechanism is the one that actually enforces it: a field where a field works, a folder
where a folder works. There is no `handling-policy` value meaning local-only, because `raw/local/`
holds captures rather than curated pages — a page asserting a policy nothing enforces would be worse
than no policy at all.

### Restricted is not secret

Rule 8 bars secrets — credentials, tokens, account numbers — from every folder, always. Personal
material is a different thing and belongs in the brain: a journal, a health note, something said in
confidence. Such a page carries `handling-policy: restricted`.

A restricted page **is committed to repository history like any other**, and Foundry excludes it from
cross-brain absorption, from consultation, and from queries not plainly about its subject. The policy
is declared per page and never inherited — a policy nobody can see on the page is a policy nobody can
rely on.

**It is a usage boundary, not a storage boundary.** Foundry controls how its own skills use a page;
Git configuration, remote permissions, and device security control who can read it. An ordinary
`git push` sends a restricted page to the remote, and every clone carries it. `handling-policy`
provides no encryption, no access control, and no guarantee of backup — and this change introduces no
non-Git storage of any kind.

`raw/local/` remains for material that genuinely cannot enter version control, and carries the cost
that **no Git operation can ever recover it** — it is excluded from every commit, so no clone, no
remote, and no history contains it. That price is worth paying for a credential and is not worth
paying for a diary.

## Rules

The full ruleset is in [RULES.md](RULES.md) — nothing is ever deleted, wiki entries are merged
into (never blindly overwritten), drift is recorded with dates instead of erased, and no secrets
in the wiki, ever.

A consuming project adds to these rules, or replaces one, in its own `BRAIN-RULES.md` in the brain
root ([template](templates/BRAIN-RULES.md)): new rules under `## Added`, replaced ones under
`## Changed` with the reason. Every procedure reads `RULES.md`, then that file, and the project's
file wins, except over a locked rule. Rules 1, 7, 8, 14 and 29 are locked — listed with the reason
under `## Locked rules` in [RULES.md](RULES.md) — so a project may make them stricter but never
replace them. `validate-brain` reports a `## Changed` entry that names one.

> **Changed 2026-11-15.** This section said "A consuming project's own `CLAUDE.md` may add rules
> on top of these", and that every skill reaches `RULES.md` through `${CLAUDE_PLUGIN_ROOT}/RULES.md`.
> Since the reorganization a project's rules go in `BRAIN-RULES.md` (a `CLAUDE.md` section still
> works), and the procedures, which carry no plugin-root variable, link to `RULES.md` by a path
> relative to the plugin.

## Reusable assets

- [Page-kind templates](templates/kinds/) — one per kind: [topic](templates/kinds/topic.md),
  [procedure](templates/kinds/procedure.md), [thing](templates/kinds/thing.md),
  [entity](templates/kinds/entity.md), [log](templates/kinds/log.md),
  [system](templates/kinds/system.md). Each names the slots that kind must fill or visibly leave
  empty (rule 32). `topic` is the default and is the old wiki-page template.
- [Project README template](templates/project-readme.md) — optional current-state structure for
  an active project.
- [Consuming-project `CLAUDE.md` template](templates/consuming-CLAUDE.md) — the block that tells
  the skills where `<brain-root>` is. **Start here when adopting the plugin in a project.**
- [`BRAIN-RULES.md` template](templates/BRAIN-RULES.md) — the project's own additions to the
  rules, and its replacements.

## Installing

The brain is its own plugin, `foundry-brain`. It installs, versions, and works on its own — no other
Foundry plugin is required, and nothing here reads them.

> **Changed 2026-09-12.** This section previously said "The brain ships inside the `foundry` plugin.
> There is no separate brain-kernel install." Both sentences were true until 2.0.0, when Foundry
> split into three plugins. The commands moved with it: `/foundry:query-brain` is now
> `/foundry-brain:query-brain`. Skill names did not change.

```
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-brain

# Optional, and independent — install any of them, or none:
#   /plugin install foundry-sdlc
#   /plugin install foundry-python
#   /plugin install foundry-productivity
```

Installing at user scope makes it available in every project on the machine. Run `/reload-plugins`
if a session was already open.

The standalone `brain-kernel` repository still exists and is still usable as a submodule, but it is
**frozen** — no further changes, and it will be retired once Foundry is proven on a real project.

### Then, in each consuming project

Run `/foundry-brain:init-brain`. It resolves `<brain-root>`, creates `raw/`, `wiki/`, and
`archive/`, gitignores `raw/local/`, writes the block from
[templates/consuming-CLAUDE.md](templates/consuming-CLAUDE.md) into that project's `CLAUDE.md`,
and prints the row to paste into a global brain's project registry. That is the whole per-project
setup — it refuses to run over a brain that already exists, so doing it by hand from the template
stays a valid alternative.

## Developing on the kernel

The brain is a component of Foundry, so develop against the Foundry tree:

```
claude --plugin-dir /path/to/foundry
```

Validate the manifests before pushing:

```
claude plugin validate /path/to/foundry --strict
```
