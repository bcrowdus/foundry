# Spec — brain schema versions and the upgrade path

**Status:** proposed, not implemented. Written 2026-08-22.
**Scope:** the `brain/` component, plus one clarifying line in the root `RULES.md`. No SDLC or
Python changes.
**Companion:** [brain-kernel-upgrade-implementation.md](brain-kernel-upgrade-implementation.md) is
the build order and the exact edits. This file is the argument.

Read [../brain/RULES.md](../plugins/foundry-brain/RULES.md) and [../FOUNDRY.md](../FOUNDRY.md) before implementing.

---

## The gap

The kernel changes. Brains do not.

Features A, B, and C shipped in plugin 1.1.0 on 2026-08-22: rules 20-22, a `Register` and
`Who reviews it` declaration, gap markers, and a derived `gaps.md`. Every brain created before that
commit is missing all of it, and **nothing will ever tell them.**

The one migration path that exists is unreachable in practice.
[init-brain](../plugins/foundry-brain/skills/init-brain/SKILL.md) step 1 offers to add the two new declaration
lines to a brain that already exists — but the skill's description is *"Bootstrap a **new** brain in
a project"*, so the model never invokes it against an existing brain, and no human thinks to run an
initializer over something already initialized. The path is written, correct, and dead.

That is the same failure this component has already diagnosed once. The
[interview-and-gaps spec](brain-interview-and-gaps.md) records the `Unknown:` marker convention that
sat referenced-but-unimplemented for a month: *"A convention only one side implements is a dead
reference."* An upgrade path only one skill offers, in a skill nobody runs, is the same thing.

**Evidence:** the Business Brain in `reo-claude-automations` has been in continuous use since
2026-07 and is the brain that produced every feature in the 1.1.0 release. It is still at the
pre-1.1.0 conventions and has no way to reach the ones it motivated.

---

## What is being versioned, and what is not

This is the distinction the whole design rests on, so it comes first.

Root [`RULES.md`](../shared/PRECEDENCE.md) states, under **Version Management**: *"All three components version
together. There is no per-component pinning."* That rule stands and this spec does not touch it. It
governs **what the kernel ships** — `brain/`, `python/`, and `sdlc/` are released as one plugin at
one version, and a project cannot pin `brain/` to 1.0 while running `sdlc/` at 1.2.

A **brain schema** versions something else entirely: **the brain sitting in a consuming project** —
the conventions its `wiki/` pages and its `CLAUDE.md` declaration actually follow. It is a property
of the human's data, not of the plugin. A project running plugin 1.1.0 can hold a brain still shaped
the way 1.0.1 shaped it, and that is precisely the situation the upgrade exists to resolve.

Two consequences:

1. **The schema is a plain integer, never semver.** `Brain schema: 2`. A data format has no
   meaningful minor or patch, and an integer is visibly not a plugin version, which is the point.
2. **The current schema number is declared at the top of [`brain/RULES.md`](../plugins/foundry-brain/RULES.md).**
   Every skill already loads that file on every invocation, so this costs zero additional reads —
   and it is honest, because the schema *is* the ruleset plus the conventions the ruleset implies.

**Rejected:** a `brain/VERSION` file. It is one more file to keep in sync with `RULES.md`, and the
two drifting is a worse failure than the one being fixed.

---

## Where the stamp lives

In the consuming project's `CLAUDE.md` brain block, beside `<brain-root>`, `Register`, and
`Who reviews it`:

```markdown
- **Brain schema:** 2
```

**Rejected: a dotfile in the brain** (`<brain-root>/.brain-schema`). It keeps the stamp inside the
data it describes, which is tidier in theory. Against it: rule 12 resists new structure, an
invisible file is one nobody notices is wrong, and the upgrade must edit `CLAUDE.md` anyway — the
`Register` and `Who reviews it` lines live there. Two write targets for one operation buys nothing.

Every other thing a brain declares about itself is already in that block. The stamp belongs with
them.

---

## The hard part: an unstamped brain cannot prove it is old

The stamp fixes the future. It does nothing for the brains that exist today, none of which carry
one. So `upgrade-brain` needs a fallback that inspects a brain and decides what schema it behaves
like.

That fallback is weaker than it first appears, and the design has to admit it.

Every schema-2 marker is **positively detectable and negatively ambiguous**:

| Evidence | If present | If absent |
|---|---|---|
| `Register:` / `Who reviews it:` in the `CLAUDE.md` block | At least schema 2 | **Ambiguous** — the template states both lines are "optional and independently deletable" |
| `(Gap:` markers in `wiki/` or `projects/` | At least schema 2 | **Ambiguous** — a schema-2 brain with nothing worth marking has none |
| `gaps.md` exists | At least schema 2 | **Ambiguous** — same reason; the digest creates it only when a gap exists |

There is no observable difference between a schema-1 brain and a schema-2 brain that legitimately
declined every optional feature. **The fallback can confirm a floor; it can never prove a ceiling.**

This forces the central design property:

> **Migrations must be idempotent, because the fallback will under-guess.**

A brain that is really at schema 2 but shows no positive evidence gets stamped 1 and has migration
1→2 run over it. That must be a harmless no-op, not a second helping of scaffolding. Everything
below follows from that requirement — it is why migrations may add and never rewrite, and why
stamping is unconditional while content changes are optional.

**Rejected: asking the human which schema their brain is at.** Nobody knows. The number is an
implementation detail of a plugin they installed, and a wrong answer is worse than a conservative
guess plus an idempotent migration.

---

## Migrations are authored files, not inference

Each schema bump ships a file: `brain/migrations/1-to-2.md`. It names what changed in the kernel,
how to detect whether this brain still needs it, exactly what structural action to take, and what
the migration must not do.

**Rejected: a single skill that infers every needed change from evidence each run.** It is less work
per kernel change and it is wrong for one reason that outweighs that: an authored file is
**reviewable before it runs.** The human reads what will happen to their brain and says yes. That is
what makes the "structural edits only" constraint enforceable rather than aspirational — with pure
inference, the constraint lives only in a prompt, and the first time it is violated nobody finds out
until a curated page has been reworded.

The evidence-based fallback survives, with exactly one job: **decide which schema an unstamped brain
behaves like, stamp it, and then run the ordinary authored migrations.** It never changes content.

### What migration 1→2 actually does

Three things, and the smallness is the finding:

1. Write `Brain schema: 2` into the `CLAUDE.md` block. Unconditional.
2. Offer to add `Register` and `Who reviews it` where absent. **Optional** — the template permits
   deleting both, so a decline is a legitimate end state, and the stamp is what stops the offer
   from recurring next run.
3. Nothing for `gaps.md`. It is derived from curation judgement the digest owns; the next
   `digest-brain` creates it. Stated explicitly so nobody adds it.

A migration that is almost entirely two declaration lines is evidence that "structural only" is the
right constraint, not a limitation to work around. The moment a migration wants to touch a wiki
page, it has left its lane.

---

## Structural, never wording

`upgrade-brain` may:

- add or update a declaration line in the `CLAUDE.md` brain block
- create a folder or an empty section heading a new schema requires
- write the stamp

It may **never**:

- rewrite, reflow, retitle, or summarize curated wording — rule 21 makes a page the owner does not
  recognise a page they cannot review, and reflowing one sentence is enough
- merge pages, resolve a contradiction, or promote an unresolved claim (rules 2, 3, 10)
- regenerate `gaps.md` or any derived file — that is `digest-brain`'s job (rule 20)
- move or archive anything (rule 1)

The testable line: **it may add an empty section header; it may not write that section's content.**

It commits separately from any digest, so an upgrade is one reviewable diff rather than a change
buried inside a capture fold.

---

## Detection and action are different skills

`validate-brain` reports the drift. `upgrade-brain` is the only thing that acts.

This is the pattern the component already uses and it earns its keep here for the same reason it did
for gap sheets. The [implementation plan](brain-features-implementation.md) records that
`validate-brain`'s gap check *"is the safety net for the whole feature: it is what catches a digest
that skipped its tail step."* A schema-version comparison is the cheapest structural check on that
skill's list, and `validate-brain` already exists to report and never fix.

**Rejected: the digest checks and offers.** `digest-brain` already moves files and commits. Giving
it a second mutating job that fires on a version number is how a brain gets silently restructured
during a routine capture fold — and it would violate the separate-commit requirement by
construction.

**Rejected: `upgrade-brain` runs automatically on version mismatch.** An upgrade the human did not
ask for, over data they own, is the one thing this component cannot afford to get wrong.

---

## Symmetry with `init-brain`

`init-brain` **refuses to re-initialize** an existing brain. `upgrade-brain` **refuses to initialize**
one: no `<brain-root>` declaration and no brain folders means there is nothing to upgrade, and it
says to run `init-brain` instead.

Neither skill is ever the answer to the other's job. Stating the pair keeps a future change from
collapsing them.

---

## Rule 24

> **Correction, 2026-08-24:** rule 23 is no longer reserved, and Feature D is no longer
> deferred. [brain-page-kinds.md](brain-page-kinds.md) spent rule 23 on per-kind derived
> indexes — which is what Feature D was held open for. The sentence below said it stayed reserved and unused; that was
> true when written.

Rule 23 stays reserved and unused for Feature D (declared derived pages), per the
[implementation plan](brain-features-implementation.md).

> 24. **A brain declares the schema it conforms to, and an upgrade is structural.** The consuming
>     project's `CLAUDE.md` records `Brain schema: <integer>`; the current number is declared at the
>     top of this file. Where a brain carries no stamp, assume the lowest schema whose evidence
>     fits and rely on migrations being idempotent — an unstamped brain can confirm a floor, never
>     prove a ceiling. An upgrade may add declarations, folders, and empty section headings; it may
>     never rewrite curated wording, merge pages, resolve a contradiction, move or archive anything,
>     or regenerate a derived file. It commits separately from any digest. `validate-brain` reports
>     a schema mismatch; only `upgrade-brain` acts on one.

---

## Deliberately not built

Named so nobody re-proposes them.

| Idea | Why not |
|---|---|
| Downgrade / rollback | Git is the rollback. A structural upgrade that never touches wording is recoverable with `git revert`, and a brain outside git was never promised more. |
| Auto-upgrade on plugin update | The human owns this data. See the rejection above. |
| Per-component pinning so a project can stay on old brain rules | Contradicts root `RULES.md` Version Management, which stands. The schema versions the *brain*, not the kernel. |
| A migration that rewrites pages to a new page template | This is the line wording may not cross. If a schema change ever genuinely requires it, that is a `digest-brain` change with human review per page, not an upgrade. |
| Asking the human what schema they are on | Nobody knows. See above. |

---

## Verification

1. `claude plugin validate . --strict`.
2. A brain with no stamp and no schema-2 evidence: `validate-brain` reports the mismatch;
   `upgrade-brain` stamps it 1, runs 1→2, writes `Brain schema: 2`, offers two lines, touches
   nothing else.
3. **Idempotency:** run `upgrade-brain` twice in a row. The second run reports "already at schema 2"
   and produces an empty diff.
4. **The under-guess case:** a brain already following schema 2 but with `Register` and
   `Who reviews it` deliberately deleted and no gaps. It gets stamped 1, migration 1→2 runs, the
   human declines both optional lines, and the result is a stamp and nothing else — no
   re-offering on the next run.
5. A directory with no brain and no declaration: `upgrade-brain` refuses and names `init-brain`.
6. A brain at the current schema: `validate-brain` says nothing about schema.
7. Confirm no migration file instructs any edit to a `wiki/` or `projects/` page.
