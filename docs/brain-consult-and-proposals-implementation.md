# Implementation plan — `consult-brain` and the proposals class

**Status:** ready to implement. Written 2026-08-22.
**Source spec:** [brain-consult-and-proposals.md](brain-consult-and-proposals.md) — read it first for
the argument and the rejected alternatives. This file is the build order and the exact edits.
**Scope:** the `brain/` component, `.claude-plugin/manifest.json`, the two version files, and one
guarded sentence in each of five SDLC role templates. No Python changes.

## What changed from the spec

| # | Decision | Reason |
|---|---|---|
| 1 | **Four rules (25-28), not five.** "Only humans promote" is folded into rule 25 rather than standing alone | It is the same principle — inference does not become fact by itself — and `RULES.md` growth is a standing risk in [brain-features-implementation.md](brain-features-implementation.md). Four rules, each with one job |
| 2 | **Four states plus a raisings counter, not a fifth `spent` state.** Silence is `raisings: 0` | A spent idea should read as silent, not judged wrong. Making it a *property* rather than a *state* gets that for free, and keeps the state field meaning one thing: what the human decided |
| 3 | **Proposal files carry frontmatter.** `state`, `raisings`, and optional `until` / `landed` | The mandatory pre-read and every `validate-brain` check would otherwise be parsing sentences. A lifecycle a skill cannot read reliably is a lifecycle that does not exist |
| 4 | **No brain-schema bump.** The schema stays where the upgrade feature leaves it | The feature is opt-in and off by default, so a migration would have nothing to do. Recorded because [brain-kernel-upgrade.md](brain-kernel-upgrade.md) says to bump and add a migration in the same change — that binds changes that *alter* a brain's required shape, and this one does not |
| 5 | **`consult-brain` does not commit unless asked**, mirroring `brain-dump` | It writes into `raw/` and `proposals/` during a conversation. An automatic commit mid-session is a surprise, and rule 13 leaves the convention to the project |
| 6 | **No session header field on the capture.** Instead, a self-containment requirement | A `from: consult-session` header with no consumer is an unimplemented convention, which is the exact failure the gap-sheet spec diagnosed. The real requirement is that the capture reads standalone, because the digest can never see the proposal that prompted it |
| 7 | **The version bump is "the next minor", not a fixed number** | Ship order against the schema-upgrade feature is not fixed. Whichever lands second takes the next minor |

## Constraints

1. **Rule numbers are an API.** Append only. New rules are **25, 26, 27, 28**. **23 stays reserved
   for Feature D**; **24** belongs to the schema upgrade.
2. **Component-scoped paths only.** Every path in a skill is `${CLAUDE_PLUGIN_ROOT}/brain/...`.
3. **`proposals/` is created on first use, never by `init-brain`** (rule 12).
4. **Every agent-side behaviour is gated on `Proposals: on`.** A brain that has not opted in must
   behave byte-for-byte as it does today.

---

## Step 1 — rules and the declaration

### 1.1 — `brain/RULES.md`, append rules 25-28

Text exactly as given in the spec's **Rules 25-28** section.

### 1.2 — `brain/templates/consuming-CLAUDE.md`

Add to the block, after `Who reviews it`:

```markdown
- **Proposals:** [`on` to let the brain suggest and record ideas in `proposals/`. Delete this line
  or omit it for a knowledge base only — that is the default.]
- **Proposal budget:** [how many times one idea may be raised before it goes silent. Default 2.
  Delete this line to take the default.]
```

Add to **Notes**:

> - `Proposals` is off unless the line says `on`. With it off, the brain is a knowledge base and
>   nothing writes to `proposals/`. `consult-brain` offers to turn it on the first time it is run.

---

## Step 2 — the proposal file, and the checks that police it

### 2.1 — file format

`<brain-root>/proposals/YYYY-MM-DD-<slug>.md`, matching `raw/`'s convention. Add `-2`, `-3` for
same-day collisions.

```markdown
---
state: open          # open | accepted | hibernated | declined
raisings: 1          # times this has been put to a human
until: <event>       # hibernated only; omit otherwise. Never a date.
landed: <path>       # accepted only; where the human put the substance
---

**Suggestion:** one or two sentences, in the project's register.

**What prompted it:** the pages, captures, or archived material this rests on, as relative links,
each naming its surface — a wiki page and an archived capture carry different weight and the reader
must be able to see which is which.

**Decision:** *(added when a human or, per rule 28, a role agent decides — with the reason. A
decline without a reason is a wasted decline.)*
```

### 2.2 — `brain/skills/validate-brain/SKILL.md`

Insert before the final report step, renumbering it. *(Its number depends on whether the
schema-upgrade feature has shipped; the report step is always last.)*

> N. **Check the proposals quarantine.** Report as an **error**: any `wiki/` or `projects/` page
>    citing a path under `proposals/` — a proposal is never a source (rule 25), and this is the
>    failure with the worst blast radius and the least visible symptom. Report as **warnings**: a
>    proposal file whose frontmatter has no `state`, or a `state` outside `open` / `accepted` /
>    `hibernated` / `declined`; a `raisings` count above the project's declared budget; a
>    `proposals/` folder in a brain that does not declare `Proposals: on`; a `hibernated` proposal
>    whose `until` names a date rather than an event (rule 27 — time alone raises nothing). A brain
>    with no `proposals/` and no declaration is valid — say nothing. Report only; never edit a
>    proposal or change its state.

---

## Step 3 — `brain/skills/consult-brain/SKILL.md` (new file)

Frontmatter:

```yaml
---
name: consult-brain
description: Think with the brain rather than look something up — find tensions and patterns across what it holds, then suggest what it does not. Use when the user asks for ideas, asks what they are missing, asks what else could be done, asks for another approach, or asks you to think through a topic with them.
argument-hint: [topic or question to think about]
---
```

Model-invocable. It writes only into `proposals/` and `raw/`, both of which fail safe. The
description fires on explicit asks — *"give me ideas"*, *"what am I missing"*, *"what else could we
do"* — never on the mere presence of an open question, which is how a person gets brainstormed at
while debugging.

Body, in order:

1. **Check the switch.** Read the consuming project's `CLAUDE.md` for `<brain-root>`, the declared
   **Register** (rule 21), the reviewer, `Proposals`, and `Proposal budget` (default 2). Where
   `Proposals` is not `on`, explain in two sentences what turning it on means — the brain may write
   suggestions to a `proposals/` folder, nothing there is ever treated as fact, and the digest never
   reads it — and offer to add the line. Do nothing else until told yes.
2. **Read `proposals/` before you open your mouth.** Every existing proposal, its state, its
   raisings count, and its decision. This is what makes the session a colleague rather than a
   chatbot: having read it, you cannot re-propose a decided idea naively.
3. **Read wide.** `wiki/` and `projects/` first, then `raw/`, `raw/local/`, and `archive/`. This is
   deliberately more reach than `query-brain` has under rule 19 — a proposal is never fact by
   construction, so thin material is affordable here in a way it is not for an answer. Search by
   subject with `Bash` (`rg -i`, or `grep -ri`); do not assume a `Grep` or `Glob` tool exists.
4. **Synthesize before you generate.** First say what is already latent in what you read and nobody
   has seen: pages that assume something another page denies, a process described differently in
   two places, a decision whose stated reason no longer holds. Cite the pages. Only then suggest
   what is *not* there. Generation that has not been grounded by synthesis is free-association, and
   the brain has no way to detect it as wrong.
5. **Offer, do not assert** (rule 26). One suggestion at a time, never a list. Name what in the
   brain prompted it. Say where it helps, meet the objection you expect, and offer to do the next
   step yourself — the moves that fit, never all three as a form. Speak in the declared register;
   the stance does not change with it.
6. **Do not re-raise a decided idea** (rule 27). Raise one again only when this session
   independently arrived at it for a *new* reason, or a `hibernated` proposal's `until` event has
   occurred — and then only carrying the earlier decision and its date: *"you ruled this out in
   March because it broke the invoicing step — has that changed?"* Time alone raises nothing.
   Increment `raisings` when you put it to the human. At the declared budget, never voice it again.
   *"Never bring this up again"* sets `raisings` to the budget immediately.
7. **The human's "no" ends it.** Do not argue, do not re-frame the same idea, do not offer a
   smaller version of it. Record the decision and the reason on the proposal and move on.
8. **Go outside the brain only after being told yes.** Where an example from the project's code, a
   config, or a document would make a suggestion concrete, *offer* — "would you like an example from
   the real code?" — and read it only on a yes. Write **only** inside the brain, ever:
   `<brain-root>/proposals/` and `<brain-root>/raw/`, nothing else.
9. **Write two files at the close, never one.**
   - `<brain-root>/proposals/YYYY-MM-DD-<slug>.md` per the format in step 2.1 — one per distinct
     idea, carrying its state, its raisings, and what it rests on.
   - `<brain-root>/raw/YYYY-MM-DD-<topic>.md` — **what the human said**: every affirmation,
     preference, correction, and fact that came out of the conversation. Their words, lightly
     cleaned, headed `date:` / `told-by:` / `topic:` / `continues:` as `interview-brain` does.

   The capture records **the human's answer, never your suggestion**. And it must read
   **standalone**: the digest never sees the proposal, so "yes, both of those" is unusable — write
   "likes garlic sautéed with butter, in green beans." Rule 8 binds both files; a credential is
   `(credential omitted)` and nothing more.
10. **Do not digest, and do not commit unless asked.** Same boundary as `brain-dump`. If asked, use
    the project's capture convention (rule 13).
11. **Close honestly.** Say what was proposed and what was captured, in a sentence each. Do not
    promise that a proposal will change anything — nothing in `proposals/` is fact, and only a human
    promotes one (rule 25).

---

## Step 4 — `brain/skills/query-brain/SKILL.md`

Both additions fire **only where `Proposals: on`**. Add to the **Output** section:

```markdown
Where the consuming project declares `Proposals: on`:

- **Surface a relevant open proposal in one line**, marked as unpromoted inference — e.g. "An open
  proposal touches this: <one line> (`proposals/<file>`, not fact, nobody has promoted it)." This is
  the only way a role agent ever meets a suggestion; never present one as an answer, and never let
  it change the answer above it.
- **Where the reading surfaced a tension** — a contradiction, or a page assuming something another
  page denies — write it to `<brain-root>/proposals/` per rule 25 and name it in one line. A tension
  only: it cites the two pages that disagree and you found it by doing real work. Never write an
  idea from here; that is `consult-brain`'s job, and an agent generating ideas mid-work is
  derailment.

Acting on a suggestion is bounded by rule 28: a suggestion that changes *what* the work delivers is
escalated, never acted on; one about *how* it is done may be acted on by whoever owns that stage.
```

Also add to the **Order of authority** section, beside the `gaps.md` clause:

```markdown
`<brain-root>/proposals/` is not an answer surface either, and for a stronger reason: it holds
inference, not testimony. Never quote a proposal as knowledge (rule 25).
```

---

## Step 5 — the digest must never read `proposals/`

The single most important prohibition in the feature. Both surfaces, as with every other digest rule.

- **`brain/prompts/digest.md`** — in the reading instruction near the top, after the sentence naming
  `raw/` and `raw/local/`, add: *"Never read `<brain-root>/proposals/`. It holds inference, not
  testimony; folding it in would make the brain launder its own guesses into curated fact within one
  digest cycle (rule 25)."* Repeat as a bullet in the working summary, immediately before *"No
  secrets in the wiki, ever."*
- **`brain/skills/digest-brain/SKILL.md`** — append the same to step 1, in one sentence.

Nothing else in the digest changes. `proposals/` is not archived, not regenerated, and not reported
on.

---

## Step 6 — the SDLC role templates

The only SDLC-side change. One guarded sentence per template, inside the existing
`{% if has_brain_integration %}` block, under **Knowledge Integration**.

For `developer-agent`, `qa-agent`, `code-reviewer-agent`, and `story-editor-agent`:

```markdown
**On a surfaced proposal:** `query-brain` may name an open proposal. It is unpromoted inference, not
a requirement. You may act on a suggestion about *how* the work is done, within your approved
packet. A suggestion that changes *what* the work delivers — behaviour, acceptance criteria, a new
capability — goes back to the Architect; do not act on it, however small it looks (brain rule 28).
Record which you did and why in your report.
```

For `architect-agent`, the same but ending:

```markdown
...You own scope, so a suggestion that changes *what* the work delivers is yours to accept or
decline before work starts — record which, and why (brain rule 28).
```

**Not changed:** `sdlc/RULES.md`. Section 4 already delegates storage, retrieval, and curation to
the brain component; a proposal is brain-owned and needs no arbitration. Recorded so nobody adds a
duplicate rule there.

**Graceful degradation holds.** Every line above sits behind `has_brain_integration`, so a project
without a brain generates agents that never mention proposals.

---

## Step 7 — registration

- **`.claude-plugin/manifest.json`** — add `"consult-brain"` to the `brain` component's `skills`
  array.
- **`plugin.json` and `marketplace.json`** — bump the minor. New skill, new capability.
- **`brain/README.md`** — a row in the skills table:

  ```markdown
  | `/foundry:consult-brain [topic]` | Thinks with the brain: finds tensions across what it holds, then suggests what it does not. Writes suggestions to `proposals/` and what you said to `raw/`. Requires `Proposals: on`. | Yes |
  ```

- **`brain/README.md`, folders-and-files table** — a row:

  ```markdown
  | `proposals/` | Optional, and off by default. Ideas, suggestions, and observed tensions — **inference, never testimony**. The digest never reads it and no curated page may cite it; only a human promotes a proposal. Requires `Proposals: on` in the project's `CLAUDE.md`. |
  ```

- **`brain/README.md`, "The loop"** — a new item after the query step: *"Think with it
  (`consult-brain`) where the project has opted in — synthesis over what the brain holds, then
  suggestions, quarantined in `proposals/` until a human promotes one."*

---

## Build order

Strictly sequential; each step leaves the plugin valid.

| # | Step | Depends on | Rough size |
|---|---|---|---|
| 1 | Rules 25-28 + template declaration | — | 4 rules, 2 lines, 1 note |
| 2 | File format + `validate-brain` check | 1 | One check |
| 3 | `consult-brain` | 1, 2 | One new skill |
| 4 | `query-brain` clauses | 1, 2 | Two blocks |
| 5 | Digest prohibition | 1 | Three sentences |
| 6 | Role templates | 1, 4 | Five one-paragraph inserts |
| 7 | Registration + version bump | 3 | Manifest, two versions, README |

**Step 5 ships no later than step 4.** The moment `query-brain` can write a proposal, a digest that
has not been told to skip `proposals/` is a live laundering path. If the order is disturbed, do 5
first.

## Verification

1. `claude plugin validate . --strict`.
2. Grep `brain/` for `${CLAUDE_PLUGIN_ROOT}/` not followed by `brain/`.
3. Grep `brain/` for `rule <n>`; 1-24 unchanged, 25-28 new, 23 still uncited.
4. Confirm `manifest.json`'s brain `skills` array matches the skills on disk.
5. Grep `brain/prompts/digest.md` and `brain/skills/digest-brain/SKILL.md` for `proposals` — both
   must contain the prohibition.
6. Grep the generated output of `create-agent` for a project **without** a brain — `proposals` must
   not appear.
7. The nine scenario checks in the spec's **Verification** section.

## Risks carried into implementation

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| 1 | The digest reads `proposals/`, or a curated page cites one | Inference becomes curated fact with a fabricated basis. The failure the whole design exists to prevent | Prohibition in both digest surfaces (step 5), plus the `validate-brain` **error** in step 2.2. Ship them together; never ship step 4 first |
| 2 | `proposals/` becomes a graveyard | The unread-prompt-sheet fate — a folder nobody opens, and the pre-read in step 3.2 becomes expensive noise | The budget bounds it: two raisings per idea and no reset. If the folder grows large anyway, the bar for proposing is too low — the same signal as gap-marker proliferation. Watch the count |
| 3 | `consult-brain` fires unasked | An unwanted brainstorm is worse than an unwanted interview, and it is what makes people abandon a skill | Explicit-ask description in step 3, and a negative test: say "save this note about X" and confirm `brain-dump` fires instead |
| 4 | A role agent acts on a *what* suggestion because it looked small | Scope creep with a file attached, and the SDLC's own boundary broken by the knowledge component | "Size is not the test" is stated in rule 28 and repeated in every role template. The Architect template differs deliberately — check all five render correctly |
| 5 | Synthesis degrades into generation over time | The grounding that makes proposals checkable disappears, and the folder fills with plausible nonsense | Step 3.4 orders them explicitly and the file format requires **What prompted it** with per-surface attribution. A proposal that cannot name what it rests on should not be written |
| 6 | `RULES.md` reaches 28 rules, loaded on every skill invocation | Cost on every call | Accepted per the standing decision. Four rules here rather than five; rationale stays in the skills |

---

## Corrections

**2026-08-22, after implementation review.** Step 4's second bullet is withdrawn. It instructed
`query-brain` to *"write [a tension] to `<brain-root>/proposals/` per rule 25"*, which contradicts
that skill's read-only contract. It now names the tension in one line and suggests `consult-brain`.
See the Corrections section of [the spec](brain-consult-and-proposals.md) for the reasoning, and
`scripts/validate_repo.py` for the check that now holds the contract in place.

