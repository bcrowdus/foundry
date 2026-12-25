# write-for-reader — write text a person reads without the conversation

A person often has to read a summary, a question or a report without the conversation that
produced it. This procedure writes that text with two agents that never share a context: a writer
that did not do the work drafts it, and a cold checker that reads only the text lists what a reader
would stop at. A script catches what a script can see in between, and there is one fix round.

## Inputs

- **The source**: the files, record or notes the text is written from. Every fact comes from here.
- **What the text is**: a summary, a question put to the reader, a decision they must make, or a
  report, and any outline the project requires for it (headings, in order).
- **Where it goes**: the file the text is saved to.
- The project's `WRITING-RULES.md` and `GLOSSARY.md`, if it has them. The `## Writing` block in the
  project's `CLAUDE.md` says where; rule 1 of [RULES.md](../RULES.md) gives the defaults.

## The two roles

| | Writer | Checker |
|---|---|---|
| Role | Writes the text from the source | An adversarial editor: hunts faults in the text and edits nothing |
| Reads | This procedure, the source, the project's `WRITING-RULES.md` and `GLOSSARY.md`, [writing-rules.md](../writing-rules.md), [in-laymans-terms.md](in-laymans-terms.md) | Only what [plain-check.md](plain-check.md) lists: the text, and the rule excerpts it is handed |
| Edits | The destination file, and the project's `GLOSSARY.md` in step 6 | Nothing |
| Returns | The text as saved | Each fault under *Must fix* or *Could fix*: the quoted place, and which kind of fault |

## Steps

1. **Find the rules.** Read the project's `WRITING-RULES.md` first, then
   [writing-rules.md](../writing-rules.md); the project's file wins except on a locked rule
   ([RULES.md](../RULES.md), *Locked rules*). Note who the project says the reader is, and the
   words it lists as known to them.
2. **Start a writer in a fresh context** that did not do the work the text describes. Give it this
   procedure, the source, what the text is, and the destination file. It never reads or prints a
   secrets file.
3. **The writer drafts the text.** It keeps writing rules 1 to 10 and 12 to 25, and the project's
   own. Every fact comes from the source; a fact the source does not hold is left out or written as
   `not checked`. Placeholders in the source stay placeholders. It puts its draft in plain words
   by [in-laymans-terms.md](in-laymans-terms.md) with `condense=none`. Then it runs its last check:
   - the first line says the outcome, or what is asked (writing rule 12);
   - every heading the outline requires is there, in order, and no other;
   - each fact is in the source, or is written as `not checked`;
   - nothing is said twice;
   - the text says whether the reader must do anything, or says "Nothing." (writing rule 20).
4. **The writer runs the lint** on the saved file, from the project root, with Python 3:

   ```text
   python3 <the framework>/tools/lint_text.py <the file> [<the project's WRITING-RULES.md>]
   ```

   `<the framework>` is this plugin's install location. The script prints one line per fault and
   exits 1 when there is any. The writer fixes every line it prints before going on. Where the
   script cannot run, the writer checks the same faults by hand: a sentence over 20 words, a
   sentence said twice, a backticked name with fewer than four plain words beside it, a bare code
   such as `§4.2`, `Q13` or `row 6`, and a word from the plain-word table.
5. **Check it cold.** Copy the text alone into a scratch file. Start a checker in a fresh context
   that follows [plain-check.md](plain-check.md), and hand it: the scratch file; the outline, if
   there is one; the plain-word table from writing rule 22, with the project's own rows; writing
   rules 14 and 23; and the project's list of words known to the reader. Nothing else: not the
   source, not this conversation, not the glossary.
6. **Fix and finish.** The writer fixes *Must fix* only, and leaves *Could fix* to its judgement. It
   changes only the places the checker quotes and keeps its wording everywhere else (writing rule
   25). For each place, in order: cut it; else use a plainer word; a definition comes last, only
   when the word must stay. Then it runs its last check and the lint again. A term the project's
   `GLOSSARY.md` lacks is added there, one plain meaning per term. There is one check round only;
   the session that started the writer fixes anything left over.
7. **Report** the text as saved, the *Could fix* findings the writer left, and the lint's last
   result, pasted.

## Output

The destination file, and any new rows in the project's `GLOSSARY.md`. This procedure does not
commit.
