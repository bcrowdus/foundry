# Spec — proposals, and a brain you can think with

**Status:** proposed, not implemented. Written 2026-08-22.
**Scope:** the `brain/` component, plus one guarded sentence in each SDLC role template. No Python
changes.
**Companion:** [brain-consult-and-proposals-implementation.md](brain-consult-and-proposals-implementation.md)
is the build order and the exact edits. This file is the argument.

Read [../brain/RULES.md](../plugins/foundry-brain/RULES.md) and [../FOUNDRY.md](../FOUNDRY.md) before implementing.

---

## The gap

The brain is a very good record and nothing more. It answers *what did we decide* and *when did that
change*. It cannot answer *what else could we do*, and it never volunteers that the thing it just
told you contradicts something on another page.

The reason is structural, not a missing feature. **Every one of the 24 rules assumes a claim is
testimony about what is or was**: it has a basis (rule 5), a speaker, a date, a position that is
current or historical (rule 6), a hedge that must be carried (rule 19). A suggestion — a different
approach, an adjacent idea, a pattern across five pages nobody has noticed — is a claim about **what
could be**. It has no basis in the sense rule 5 means, no speaker, and no truth value yet.

There is nowhere in the brain to put one. That is the gap, and it is a gap in the type system rather
than in the feature list.

So the kernel gets a third content class, beside `raw/` (testimony, uncurated) and `wiki/`
(testimony, curated):

> **`proposals/` — inference. Never testimony, never a source, never promoted except by a human.**

---

## Constraints that bind every change here

1. **Rule numbers are an API.** Append only. New rules are **25-28**. **23 stays reserved for Feature
   D**; 24 belongs to the schema upgrade.
2. **Component-scoped paths only.** Every path in a skill is `${CLAUDE_PLUGIN_ROOT}/brain/...`.
3. **Structure earns its existence** (rule 12). `proposals/` appears on the first proposal, not at
   `init-brain` time.
4. **Nothing here weakens rule 14.** And nothing here weakens rules 5, 6, 9, or 10 — the restraints
   against invention are what this feature is fenced *by*, not fenced *from*.

---

## Feature A — the `proposals/` content class

### Why not `raw/`

This is the failure the whole design exists to prevent, so it is worth being explicit. Rule 14 makes
`raw/` a pile of sources. If a proposal went there, the next `digest-brain` run would fold it into a
wiki page exactly as though a human had said it — the brain would launder its own guesses into
curated fact within one digest cycle, with a basis line attesting to a capture that no person ever
made.

`digest-brain` therefore **never reads `proposals/`**. That is a hard clause in the digest, not a
convention.

### Why not a section on the wiki page

Co-locating a `## Proposals` section with the topic it concerns is better for findability and worse
for everything else. It puts unvetted inference inside the file `query-brain` treats as
authoritative, one skim-error away from being quoted as current — which re-opens precisely the
question the separate class was created to close. Rejected.

### The invariant

**A proposal is never a source.** Not for a wiki page, not for another proposal. Nothing cites one
as evidence. `validate-brain` gets a check for exactly this, because it is the failure with the
worst blast radius and the least visible symptom.

### Naming and shape

`<brain-root>/proposals/YYYY-MM-DD-<slug>.md`, matching `raw/`'s convention so there is no second
naming scheme to learn. Frontmatter carries the state and the raisings count, so the lifecycle is
machine-readable rather than something a skill has to infer from written sentences.

---

## Feature B — `consult-brain`

A skill you invoke to think with the brain rather than look something up. Model-invocable, on
explicit asks only.

### Synthesis first, then generation

The order is the design, not a preference.

**Synthesis** finds what is already latent in the brain and nobody has seen: five pages that assume
something a sixth denies; a process described three times with different steps; a decision whose
stated reason no longer holds anywhere else in the wiki. Every synthesis cites the pages it rests
on, so a human can check it in thirty seconds.

**Generation** proposes what is not there — an adjacent idea, a different approach, a next step.

Doing synthesis first means generation inherits a grounded *because*. Generation on its own, over a
brain it has not first read for pattern, is the model free-associating, which the human can get from
any chat window and which the brain has no way to detect as wrong. That is the failure that would
make people stop trusting the folder.

**Not this skill's job:** asking the human questions. `interview-brain` already does that, and doing
it here would produce two skills that both half-interview.

### Reach: read wide, write narrow

`consult-brain` may read **every** brain surface — `wiki/`, `projects/`, `raw/`, `raw/local/`,
`archive/` — which is deliberately *more* reach than `query-brain` has under rule 19.

The reasoning that makes rule 19 right for queries is what makes it wrong here. A query must not
answer from uncurated material because the human will act on the answer as fact. A proposal is never
fact by construction, so the cost of drawing on thin material is bounded and the payoff — the aside
nobody curated, the capture that fit no topic — is most of where a novel connection lives.

The mandatory pairing: **a proposal states which surface each element came from**, so a
wiki-grounded suggestion and an archive-grounded one are visibly different in weight.

Outside the brain — the repo's code, a config file, a document — it reads **only after offering and
being told yes.** *"Would you like an example from the real code?"* is a permission gate that reads
as courtesy, which is the best kind. And in every case it **writes only inside the brain**:
`proposals/` and `raw/`, nothing else, ever.

### It reads `proposals/` before it opens its mouth

This, not the state machine, is what makes the brain feel like a colleague. Having read the folder,
it cannot re-propose a declined idea naively. It either stays quiet or raises it carrying the prior
decision: *"You ruled this out in March because it broke the invoicing step — has that changed?"*

That sentence is impossible for a system without memory, and it is the entire difference between a
colleague and a chatbot.

### Two files at the end, never one

A session produces two different classes of thing and they go through different doors.

| Door | Contents | What happens to it |
|---|---|---|
| `raw/YYYY-MM-DD-<topic>.md` | What the **human said** — every affirmation, preference, correction, and fact that came out of the conversation | Ordinary capture. The digest folds it into `wiki/` like any other. |
| `proposals/YYYY-MM-DD-<slug>.md` | What the **brain suggested** | Quarantined. The digest never reads it. |

The rule that keeps them apart: **the capture records the human's answer, never the brain's
suggestion.** "Likes garlic, sautéed with butter, in green beans" is testimony. "Suggested sautéed
garlic and butter" is not.

There is a second-order requirement here that is easy to miss. Because the digest never sees the
proposal, **the capture must be self-contained**: written as a standalone statement, not as a reply.
A capture reading "yes, both of those" is unusable to a digest that cannot see what was asked. This
is a writing requirement on the skill, not a header field — a header naming the session would be an
unimplemented convention, which this component has shipped once already and should not ship again.

---

## Feature C — an idea is hard to kill and easy to hibernate

Ideas are cheap to generate, so the folder fills up and becomes a graveyard nobody opens — the fate
of the hand-assembled prompt sheet recorded in the
[interview-and-gaps spec](brain-interview-and-gaps.md).

**States:** `open`, `accepted`, `hibernated`, `declined`. Nothing is ever deleted (rule 1). A decline
carries its reason, and that reason — *"we tried this in 2025 and it broke the invoicing run"* — is
knowledge the brain does not otherwise hold. It is the only mechanism here that makes the brain get
*better* at proposing rather than merely louder.

**Regeneration is wrong here, unlike for gaps.** `gaps.md` is a fact about the wiki's current state
and re-deriving it every digest is correct. A proposal is a one-time creative act with a human
decision attached; re-deriving it means the same rejected idea returns every digest forever.

**What raises an idea again:** the brain independently rediscovering it *for a new reason*, or a
named blocking event having occurred. **Never time alone** — an idea is not better because six
months passed, and a timer pretending to be a decision is the nagging failure rule 20 already
documents for `blocked` gaps. Elapsed time belongs *in* the sentence ("you declined this five months
ago"), never as the trigger for it.

**The repetition budget.** Each proposal counts its raisings against a per-project budget, default
**two**: the first raising is the idea, the second is *"has that changed?"*, and a third is nagging.
At zero the proposal stays on disk, findable and citable, and is never voiced again unless the human
raises it. An explicit *"never bring this up again"* spends the whole budget immediately, whatever
is left.

**Rejected: reset the counter on a new supporting reason.** It sounds principled and it makes the
budget unspendable — there is always a new angle, and the human experiences it as the counter not
working.

---

## Feature D — the stance

Two different things get called tone and they belong in different places.

**Stance is universal and belongs in the kernel.** A suggestion is offered, never asserted. One at a
time, not a list of ten. It names what in the brain prompted it. The human's "no" ends it without a
counter-argument. Every one of those holds equally for a side dish and a dependency-injection
refactor.

**Register is already declared per project** (rule 21) and is the words it is said in.

Folding them together means a technical register drags the stance toward assertion, which is the
drift the whole feature is trying to avoid.

### The moves, not a template

A colleague's suggestion tends to make three moves: say where it helps; meet the objection you
expect; offer to do the next step yourself. *"Here is where it would help, the configuration is
simpler than some believe, would you like an example from the real code?"*

These are **named moves, applied where they fit** — never a form filled in every time. A suggestion
that always has exactly three parts reads as generated, and the quality being aimed at comes
precisely from it not being one. The move worth getting right is the third: *"would you like me to
show you"* is what makes it collaboration rather than homework.

**Rejected: no structure at all.** With no named moves the model defaults to asserting a conclusion,
which is the behaviour being designed away from.

---

## Feature E — the switch

Not every brain wants this. A project that wants a knowledge base and nothing else should get one.

Two of the three surfaces are already optional by construction: `consult-brain` is a skill nobody
has to invoke, and `proposals/` appears only on first use. **The agent-side wiring in Feature F is
not** — it changes the behaviour of `query-brain`, the single read door in every brain, and would
grow a `proposals/` folder in a knowledge-base-only brain that never asked for one.

So: one declaration in the consuming project's `CLAUDE.md`.

```markdown
- **Proposals:** on
```

**Absent means off, and off is the default.** Every brain that exists today keeps behaving exactly
as it does now — which makes the schema upgrade in
[brain-kernel-upgrade.md](brain-kernel-upgrade.md) purely structural, with no behaviour change on
upgrade at all.

**Not asked at `init-brain` time.** That skill works hard to stay at one question. Instead,
`consult-brain` offers to turn it on the first time someone invokes it — zero setup cost, and
enablement lands exactly when someone wants it.

**One switch, not two.** Splitting the human session from the agent-side wiring is tempting, because
the risk profiles genuinely differ. Against it: the common misconfiguration becomes "brainstorming
on, best evidence source off," which is backwards — and a switch people must reason about in parts
is a switch they set wrong.

**Rejected: `Cognitive: yes`** as the field name. Vague, and the kernel's habit is to name the
observable thing (`gaps.md`, not "awareness").

---

## Feature F — the agent side

### `query-brain` emits tensions

Where a read surfaces a **tension** — a contradiction, a page assuming something another page denies
— `query-brain` writes it to `proposals/` and names it in one line.

Bounded to observed tensions, explicitly **not** to ideas. A tension is grounded: it cites the two
pages that disagree, and the agent found it by doing real work in the domain, which is the best
provenance available anywhere in this design. An idea is unbounded, and an agent generating product
ideas mid-build is derailment with a file attached.

### `query-brain` surfaces open proposals

Where an open proposal touches the question, it is named in one line, marked as unpromoted
inference. This is the *only* way a role agent ever encounters a suggestion.

**Rejected: roles read `proposals/` at the start of a work item.** That puts a quarantine folder into
the packet, which is where unvetted inference starts looking like requirements.

Both clauses fire only where `Proposals: on`.

### Scope is what, not how

A role agent that acts on a suggestion mid-ticket can be doing its job or wrecking the ticket, and
the difference is not the role — it is the axis.

**A suggestion that changes what the work delivers** — behaviour, acceptance criteria, a new
capability — is escalated, never acted on. **A suggestion about how the work is done** — a pattern,
an idiom, a structure, a test approach — may be acted on by whoever owns that stage.

Worked through the roles: the Architect owns *what*, so an Architect acting on a scope suggestion is
doing their job before work starts. A Developer doing the same thing mid-build is scope creep. Both
may act on *how* within an approved packet.

**Size is not the test.** "Make it brown" is a change to *what*, even though it feels small, and an
agent will get that wrong unless told.

### Only humans promote

An agent may emit a proposal and may annotate one — record that it accepted, declined, or deferred a
suggestion, with its reason. That annotation is **not testimony** and never reaches `wiki/`. It is a
state change on a quarantined file plus one line in the role's report; the human converts it to fact
only by saying so.

---

## Rules 25-28

> 25. **Proposals are inference, never testimony.** A suggestion, an idea, or an observed tension
>     lives only in `<brain-root>/proposals/` — never in `wiki/`, `projects/`, or `raw/`. The digest
>     never reads `proposals/`, and nothing cites a proposal as a source: not a curated page, not
>     another proposal. An agent may write and annotate a proposal; **only a human promotes one**,
>     and promotion means the human puts the substance into the ordinary flow themselves. A proposal
>     states which surface each element rests on. Rules 8 and 14 bind it like any other page.
>
> 26. **Suggestions are offered, not asserted.** One at a time, never a list. Name what in the brain
>     prompted it, so it can be checked. Say where it helps, meet the objection you expect, and offer
>     to do the next step yourself rather than assigning it — apply the moves that fit, never all
>     three as a form. The human's "no" ends it; do not argue it. Where the project declares a
>     register (rule 21) the suggestion is said in that register; the stance does not change with it.
>
> 27. **An idea is hard to kill and easy to hibernate.** A proposal is open, accepted, hibernated, or
>     declined, and is never deleted (rule 1) — a decline carries its reason, which is knowledge the
>     brain does not otherwise hold. Read `proposals/` before suggesting anything. An idea already
>     decided is raised again only when it is independently rediscovered for a new reason, or a named
>     blocking event has occurred, and then only carrying the earlier decision and its date. Time
>     alone raises nothing. Each proposal counts its raisings against the project's declared budget
>     (default two); at zero it stays on disk and is never voiced again unless the human raises it,
>     and "never bring this up again" spends the budget at once.
>
> 28. **Scope is what, not how.** A suggestion that changes what a piece of work delivers —
>     behaviour, acceptance criteria, a new capability — is escalated to whoever owns scope, never
>     acted on. A suggestion about how the work is done may be acted on by whoever owns that stage.
>     Size is not the test: a small change to what is still a change to what.

---

## Deliberately not built

| Idea | Why not |
|---|---|
| Ambient contribution — the brain volunteering into any agent's context | How a stale conclusion reaches a build agent and nobody notices for a month. Every path here is invoked or gated. |
| A built-in derived page beyond `gaps.md` | Commits the kernel to a domain. Feature D (declared derived pages) stays deferred; rule 23 stays reserved. |
| Release-notes and documentation skills | A release note's primary source is the issue tracker; the brain contributes the *why*. Belongs in `sdlc/` when a real project wants one. |
| Regenerating `proposals/` each digest, the way `gaps.md` is regenerated | Returns every rejected idea forever. See Feature C. |
| Two switches, session and agent-side | See Feature E. |
| A `consult-brain` that also asks questions | `interview-brain` is the question-asker. |

---

## Verification

1. `claude plugin validate . --strict`.
2. **The laundering check:** a wiki page citing a `proposals/` path → `validate-brain` reports it as
   an error. This is the one that matters most.
3. A digest run with proposals present changes nothing in `proposals/` and cites nothing from it.
4. A session on a brain with `Proposals` absent: `consult-brain` offers to enable and does nothing
   else until told yes.
5. A session that ends with the human liking a suggestion produces **two** files, and the `raw/`
   capture reads as a standalone statement — comprehensible to a digest that cannot see the
   proposal.
6. A declined proposal is not re-raised on the next session; when it is independently rediscovered
   for a new reason, it is raised carrying the earlier decision and its date, and the raisings count
   increments.
7. "Never bring this up again" sets raisings to zero in one step.
8. With `Proposals` off, `query-brain` behaves exactly as it does today and creates no folder.
9. A role agent given a *what* suggestion escalates it; given a *how* suggestion inside an approved
   packet, it may act and records that it did.

---

## Corrections

**2026-08-22, after implementation review.** Two things in this spec were built and then changed;
the text above is left as written so the reasoning survives.

1. **Feature F's first clause is withdrawn.** It said `query-brain` should *"write [a tension] to
   `proposals/` and name it in one line."* It shipped that way and broke the skill's own contract —
   [query-brain](../plugins/foundry-brain/skills/query-brain/SKILL.md) opens with "Read-only … it never writes" and
   the README says "Changes nothing." Convenience was traded for a stated contract, which is the
   wrong trade in a component whose value is that its promises hold. `query-brain` now names a
   tension in one line and suggests `consult-brain`, which records it. Surfacing an existing
   proposal is unchanged and remains read-only.
2. **Verification item 7 was wrong about the counter.** It said *"'Never bring this up again' sets
   raisings to zero in one step."* `raisings` counts **up** toward the budget, so it is set to the
   budget. Rule 27 carried the same countdown language and has been corrected.

**Also added after review, not in this spec at all:** a human may re-open any proposal at any time,
which returns it to `open`, resets the count, and keeps the earlier decision on the file. Rule 27
promised this — *"unless the human raises it"* — and no skill implemented it, which is the third
dead convention this component has produced. See rule 27 and `consult-brain` step 7.

