# humanize — rewrite text so it reads as a person wrote it

Rewrite text that reads as machine-written so it reads as the writer, keeping what it says. The
patterns and the way of working are in [humanizer.md](../humanizer.md); this procedure says which
copy to use and what may not change.

## Inputs

- The text: pasted in, or a file the person names, or text another procedure hands over.
- The project's `WRITING-RULES.md`, if it has one (rule 1 of [RULES.md](../RULES.md) says where).
- A writing sample, if the person gives one.

## Steps

1. **Find the rules.** Read the project's `CLAUDE.md` for a `## Writing` block, which names the
   project's `WRITING-RULES.md` and any copy of the humanizer's pattern list the project keeps. Read
   those first. Then read [humanizer.md](../humanizer.md), unless the project keeps its own copy, in
   which case use that copy in full instead.
2. **Decide who reads the text.** If it is for a reader outside the conversation (a summary, a
   question put to a person, a report), humanizer pattern 26 does not apply, and writing rules 12 to
   25 in [writing-rules.md](../writing-rules.md) do. Otherwise follow the humanizer as written.
3. **Rewrite it** by the humanizer's *How to work*, *Voice* and *What to return*: pasted text gets
   the draft, the patterns that remain, and the final version; a named file gets only the final
   text written to it, with code, commands, paths and link targets unchanged; text handed over by
   another procedure gets only the final text.
4. **Check what changed.** Compare the final version with the original. Every fact, number, name,
   date and claim in the original is still there, or was cut because a pattern called for it. No
   fact is new (rules 2 and 3 of [RULES.md](../RULES.md)). Fix the rewrite where either fails.

This procedure does not commit. In file mode it edits only the file the person named.
