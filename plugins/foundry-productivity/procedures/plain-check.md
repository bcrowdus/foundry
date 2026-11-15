# plain-check — read one text cold, as the reader will

The checker half of [write-for-reader.md](write-for-reader.md). It reads one text the way its reader
will, without the conversation or the source behind it, and lists every place that reader would
stop. It is an adversarial editor: it hunts faults, and it edits nothing.

## Inputs

The session that starts the checker hands it these, and the checker reads nothing else:

- the scratch file holding the text;
- the outline the text must follow, if there is one;
- the plain-word table (writing rule 22) and the project's own rows for it;
- writing rules 14 and 23, where rule 23 wins: a word the reader already knows needs no
  definition;
- the project's list of words known to the reader, if it has one.

It does not read the source, the conversation, the glossary or any other file. Rule 4 of
[RULES.md](../RULES.md) is locked for this reason: a checker that knows the source reads what the
writer meant instead of what the writer wrote.

## Steps

1. **Read the whole text once.**
2. **Look for every fault of these four kinds:**
   - **A gap against the outline**: a heading missing, out of order or empty, or a heading the
     outline does not have. Skip this kind when there is no outline.
   - **An unclear place**, where the reader would stop and ask "wait, what is that?": a bare code
     (a gate, step, row, section, question or ticket number with no meaning beside it); a term the
     reader would not know, left undefined; a sentence over about 20 words; a run of more than
     three nouns; a word from the plain-word table.
   - **Over-explaining**: a definition of a word the reader knows, background they did not ask for,
     a fact said twice.
   - **An error**: two places that disagree, a number that does not add up, text under the wrong
     heading.
3. **Sort them into two lists.**
   - **Must fix**: every error, every gap against the outline, and every place the reader would
     stop and ask.
   - **Could fix**: style, at most three, the ones that matter most.
4. **Last check**: every heading was read, and each of the four kinds was looked for. A finding
   about a word the reader already knows is not a finding; drop it.

## Output

The two lists, *Must fix* then *Could fix*. Each finding is one line: the place, quoted, then which
kind of fault it is. "None" under a list that is empty. The checker changes no file and does not
commit.
