---
name: consult-brain
description: Think with the brain rather than look something up — find tensions and patterns across what it holds, then suggest what it does not. Use when the user asks for ideas, asks what they are missing, asks what else could be done, asks for another approach, or asks you to think through a topic with them.
argument-hint: [topic or question to think about]
---

# Consult the Brain

Think *with* the brain. `query-brain` answers what it knows; this skill finds what is latent in what
it knows, then suggests what is not there. Everything it suggests is **inference, not fact**, and
lives in `<brain-root>/proposals/` until a human decides otherwise.

`<brain-root>` is declared by the consuming project's `CLAUDE.md`, resolved under
`${CLAUDE_PROJECT_DIR}`. The full ruleset is at
[${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md); **rules 25, 26, and 27
govern this skill**.

`$ARGUMENTS`, where supplied, is the topic to think about.

1. **Check the switch.** Read the consuming project's `CLAUDE.md` for `<brain-root>`, the declared
   **Register** (rule 21), the reviewer, `Proposals`, and `Proposal budget` (default 2). Where
   `Proposals` is not `on`, explain in two sentences what turning it on means — the brain may write
   suggestions to a `proposals/` folder, nothing there is ever treated as fact, and the digest never
   reads it — and offer to add the line. Do nothing else until told yes.
2. **Read `proposals/` before you open your mouth.** Every existing proposal, its state, its
   raisings count, and its decision. This is what makes the session a colleague rather than a
   chatbot: having read it, you cannot re-propose a decided idea naively.
3. **Read wide, except what is restricted.** `wiki/` and `projects/` first, then `logs/`, `raw/`,
   `raw/local/`, and `archive/`. **Skip every page marked `handling-policy: restricted`** — do not read it, quote
   it, count it, or let it inform a tension you report (rule 37). This skill synthesizes across
   pages, which is exactly how restricted material would reach a proposal that never names it, and
   `proposals/` is committed. Treat a log as testimony about its date, never as a current position
   (rule 33).

   This is deliberately more reach than `query-brain` has under rule 19 — a proposal is never fact by
   construction, so thin material is affordable here in a way it is not for an answer. Search by
   subject with `Bash`, **excluding the set you established first**. Build it across **every surface
   this step reads** — this skill has the widest reach of any, so the scan must match it:

   ```
   rg -l '^handling-policy:' wiki/ projects/ logs/ raw/ raw/local/ archive/
   ```

   It prints paths and no content. Pass a `--glob '!<path>'` for each to every content search
   (`rg -i '<concept>' wiki/ --glob ...`, or `grep -rl` / `grep --exclude` where ripgrep is
   unavailable). Two properties do the work, and dropping either reopens the hole:

   - **The order is the protection.** A broad search run first reads restricted lines into context,
     and excluding the page afterwards cannot unread them.
   - **Match the key, not the value.** `^handling-policy: restricted` would leave a page reading
     `handling-policy: restrcted` searchable, so a typo would silently expose exactly the page
     someone asked to protect.

   Where an excluded path carries a value other than `restricted`, keep it excluded and say in the
   report that it declares an unrecognised `handling-policy` for `validate-brain` to name. Unlike
   `query-brain`, this skill has **no** case in which it may open an excluded page at all — it
   synthesizes across pages, which is how such material would reach a proposal that never names it,
   and `proposals/` is committed. Do
   not assume a `Grep` or `Glob` tool exists.
4. **Synthesize before you generate.** First say what is already latent in what you read and nobody
   has seen: pages that assume something another page denies, a process described differently in two
   places, a decision whose stated reason no longer holds. Cite the pages. Only then suggest what is
   *not* there. Generation that has not been grounded by synthesis is free-association, and the
   brain has no way to detect it as wrong.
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
7. **The human may re-open anything, at any time** (rule 27). Where they name a proposal to
   revisit — "let's look at the caching idea again" — find the file, set `state: open` and
   `raisings: 0`, and keep the earlier decision and its date on it under a `**Previously:**` line.
   A re-opened idea that has forgotten it was declined in March is a worse idea. The count resets
   because the budget exists to stop you nagging them, not to limit what they can ask for.
8. **The human's "no" ends it.** Do not argue, do not re-frame the same idea, do not offer a smaller
   version of it. Record the decision and the reason on the proposal and move on.
9. **Go outside the brain only after being told yes.** Where an example from the project's code, a
   config, or a document would make a suggestion concrete, *offer* — "would you like an example from
   the real code?" — and read it only on a yes. Write **only** inside the brain, ever:
   `<brain-root>/proposals/` and `<brain-root>/raw/`, nothing else.
10. **Write two files at the close, never one.**

   `<brain-root>/proposals/YYYY-MM-DD-<slug>.md` — one per distinct idea (`-2`, `-3` for same-day
   collisions):

   ```markdown
   ---
   state: open          # open | accepted | hibernated | declined
   raisings: 1          # times this has been put to a human
   until: <event>       # hibernated only; omit otherwise. Never a date.
   landed: <path>       # accepted only; where the human put the substance
   ---

   **Suggestion:** one or two sentences, in the project's register.

   **What prompted it:** the pages, captures, or archived material this rests on, as relative
   links, each naming its surface — a wiki page and an archived capture carry different weight and
   the reader must be able to see which is which. Where an element rests on `raw/local/`, say
   `source: local-only document` and nothing more — `proposals/` is committed, and rule 7's
   material must not reach it even in paraphrase.

   **Decision:** *(added when a human, or a role agent under rule 28, decides — with the reason. A
   decline without a reason is a wasted decline.)*
   ```

   `<brain-root>/raw/YYYY-MM-DD-<topic>.md` — **what the human said**. Allocate the name against
   both `<brain-root>/raw/` and `<brain-root>/archive/` — an earlier digest today may already have
   archived that name — and add `-2`, `-3` until it is free. It records: every affirmation,
   preference, correction, and fact that came out of the conversation, in their words, lightly
   cleaned, headed `date:` / `told-by:` / `topic:` / `continues:` as `interview-brain` does.

   The capture records **the human's answer, never your suggestion**. And it must read
   **standalone**: the digest never sees the proposal, so "yes, both of those" is unusable — write
   "likes garlic sautéed with butter, in green beans." Rule 8 binds both files; a credential is
   `(credential omitted)` and nothing more.
11. **Do not digest, and do not commit unless asked.** Same boundary as `brain-dump`. If asked,
    stage only the proposal files this run wrote — rule 29: read `git status` first, stage by
    explicit path, and re-read the staged diff. A consultation writes into `proposals/` and nowhere
    else, so anything staged from outside it is a mistake. Then use the project's capture
    convention (see
    [${CLAUDE_PLUGIN_ROOT}/brain/RULES.md](${CLAUDE_PLUGIN_ROOT}/brain/RULES.md) rule 13).
12. **Close honestly.** Say what was proposed and what was captured, in a sentence each. Do not
    promise that a proposal will change anything — nothing in `proposals/` is fact, and only a human
    promotes one (rule 25).
