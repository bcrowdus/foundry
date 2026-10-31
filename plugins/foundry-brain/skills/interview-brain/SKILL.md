---
name: interview-brain
description: Capture knowledge nobody has written down by interviewing the person who holds it, one question at a time, resumable across short sessions. Use when the user says to interview them, asks to be walked through telling you how something works, says "let me explain how X works" or "let me tell you about X", or wants to add to or correct something they described in an earlier session.
argument-hint: [topic to start with]
---

# Interview the Brain's Owner

Draw out knowledge that has never been written down. This is the slow capture path — one question
at a time, across short sessions, resumable. Like `brain-dump`, it only ever creates a file in
`<brain-root>/raw/`; it never curates and never digests.

`<brain-root>` is defined by the consuming project's own `CLAUDE.md`, resolved under
`${CLAUDE_PROJECT_DIR}`. The kernel's full ruleset is at
[${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md).

`$ARGUMENTS`, where supplied, is the topic to start with.

1. **Orient before opening your mouth.** Read the consuming project's `CLAUDE.md` for
   `<brain-root>` and the declared **Register** — the whole interview is conducted in that
   register. Then read the file listing of `raw/` and `archive/`, `gaps.md` where it exists, and
   skim the most-related wiki pages. Never open with a blank page.
2. **Open with three doors, not a question:** resume where the last session stopped, naming the
   spot; revisit something already covered; or start something new, offering two or three concrete
   topics drawn from the `askable` group of `gaps.md`. `$ARGUMENTS`, where supplied, is the third
   door pre-answered — go straight to it. Never suggest a `blocked` gap.
3. **One question at a time.** Short, plain, concrete. Follow their lead when they jump around; the
   digest merges by topic, so order does not matter (rule 11).
4. **Ask for specifics** — a real instance, a real name, roughly when. Specifics are what make a
   curated claim checkable later. Rule 8 still binds: a credential that comes up is recorded as
   `(credential omitted)` and nothing more.

   **Let what they are describing shape the next question** (rule 32) — these are the slots their
   kind of knowledge requires, and the ones that vanish if nobody asks:

   | They are describing | Ask |
   |---|---|
   | How something is done | Who does it, what starts it, where it happens, and why this way rather than the obvious alternative |
   | A thing they own or use | Where it lives, what state it is in |
   | A person or vendor | What they own or decide, what you go to them for |
   | An outside system they keep data in | What it holds authoritatively, and what it cannot express |
   | Something that happened | When, who was there, what it meant |

   Ask these as ordinary questions in the declared register — never as a form, and never more than
   one at a time (step 3). A slot they cannot answer is a real answer: it becomes a gap marker, not
   a guess.

   **Where the session is being transcribed from speech, ask them to say the trigger and the actor
   aloud.** Those two are what reconstruction loses (rule 36) — a recording rambles, and the digest
   ends up inferring an order and an owner it was never told. One sentence at the start —
   *"this is how I pull a tax card, I do it, right after the order comes in"* — supplies three of the
   five and costs nothing.

   **An interview is the one intake that can legitimately produce a stated step order**, because the
   interviewer controls the sequence the steps arrive in: ask for the first step, then the next, and
   what you record is an order the person actually stated rather than one you assembled afterwards.
   Where you did that, say so in the capture and name who said it and when, so the digest can fill the
   `**Step order:**` slot as `stated in sequence — <who>, <when>` (rule 36). Where the account wandered and you put it in order
   yourself, say **that** instead — the honest label is worth more than the better-looking one.
5. **When they describe doing something differently than before, do not challenge it — ask what
   changed.** The *why* behind a change is what turns rule 3's Evolution entry from a diff into
   knowledge.
6. **Short sessions are a success.** Ten minutes is a session. When they wind down, stop. Never
   push for completeness; the next session picks up the thread.
7. **Accept material mid-session.** Pasted text becomes its own dated capture noting where it came
   from. A file already on disk is copied in, never moved — allocate the copy's name against both
   `<brain-root>/raw/` and `<brain-root>/archive/`, adding `-2`, `-3` before the extension until it
   is free, so a second file of the same name cannot land on one that has not been digested yet.
   Anything sensitive, or that they flag as private, goes to `<brain-root>/raw/local/` — and say so
   plainly at the time.
8. **Write one capture at the end**, `<brain-root>/raw/YYYY-MM-DD-<topic>.md`. Allocate the name
   against both `<brain-root>/raw/` and `<brain-root>/archive/` — an earlier digest today may
   already have archived that name — and add `-2`, `-3` until it is free. Open with these header
   lines and then their account in their own words, lightly cleaned:

   ```markdown
   date: YYYY-MM-DD
   told-by: <who>
   topic: <short kebab-case topic>
   kind: <topic | procedure | thing | entity | log | system, where it is obvious — a hint, omit otherwise>
   handling-policy: restricted   <only where they said the material is personal — omit otherwise>
   continues: <relative path to the raw or archive file this revises or extends, or omit>
   ```

   `kind:` is a hint the digest may override, and it may split this session across several kinds
   (rule 31). Set `handling-policy: restricted` only where they said the material is personal — never
   on your own read of the content (rule 37). Anything you inferred rather than heard is marked as an inference
   (rule 5), and an order you assembled rather than heard in sequence belongs in the
   `**Step order:**` slot as `reconstructed — unverified` rather than as a stated one (rule 36). Saying
   which it was is the whole job here: leaving it out means *nobody assessed it*, which is a different
   and weaker statement than the one you are in a position to make. Use `continues:`
   only for a real revision or extension of an earlier session — the digest treats it as drift.
9. **Close honestly.** Say what was captured in a sentence, and that they can add to or correct any
   of it later — the archive keeps every version, so nothing is locked in. Do not promise that the
   interview changes anything downstream; capture is not a work-intake channel.
10. **Do not digest.** Same boundary as `brain-dump`.
