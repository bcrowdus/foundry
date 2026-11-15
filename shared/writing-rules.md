# Writing rules

These rules decide how text reads. They cover two kinds of text:

- **The record**: evidence, plans, findings and notes written for the next agent or engineer, who
  shares the project's context. Rules 1 to 11 apply, and rules 26 to 28 decide what stays in it.
- **Text for the reader**: anything a person reads without the conversation that wrote it, such as
  a summary, a question put to them, a decision they must make, or a report. Rules 1 to 10 apply,
  and rules 12 to 25 are added.

**The project names the reader.** Its `WRITING-RULES.md` says who reads the text for the reader (for
example "the person who approves"), what they already know, and which words they need no definition
for. Where it is silent, the reader is a developer who knows the project but not the conversation.

**The project's file wins.** Read the project's `WRITING-RULES.md` first, then these rules. Where
the two disagree, the project's file wins, unless the rule it would replace is locked by the plugin
that carries this file. A local rule is numbered on its own ("Local rule 1"); a changed rule names
the rule here it replaces, by number, and says why.

This file is identical in every plugin that carries it, and in the repository's `shared/` folder,
which is the source. It carries no relative links, because a link that resolves from one copy's
folder would break from another's.

## How it reads

1. **State the fact.** Don't stage it with "not X but Y", a run-up ("Here's the thing"), or a
   closing one-liner that repeats the point.
2. **Use plain words.** Avoid "crucial", "robust", "leverage", "seamless", "pivotal", "delve" and
   their kin. A fact needs no adjective to sound important.
3. **Use a list of three only when there are three things.** Don't vary sentence openings by rule,
   and don't repeat the same opening line after line.
4. **Use a dash only where a comma or a full stop won't do.**
5. **Use bold for the one word a reader must not miss**, not for every label.
6. **Name who did it.** "The check asks" rather than "It is asked".
7. **Use "is" and "has".** Not "serves as", "stands as" or "boasts".
8. **Never add a fact, number, name or date that isn't in the source.** If a detail is missing,
   say so (`not checked`).
9. **No chat residue**: no "Great question", "I hope this helps" or "Let me know".
10. **Write about the subject, not the document** ("This section covers…").
11. **In the record, write for a reader who knows the project.** Skip the background they have, and
    put the decision first. This rule never applies to text for the reader.

## Writing for the reader

The reader knows the project and its domain, but reads without the conversation that wrote the
text. Text for the reader keeps rules 1 to 10, and adds these.

12. **Lead with the outcome.** The first line says what changed, or what is being asked, in plain
    words.
13. **Never leave a code bare.** A gate, stage, step, table row, section number, question number or
    ticket id means nothing without its document open. Say what it means each time:
    - not "gate 4 passed", but "gate 4 passed (the new test failed before the fix)";
    - not "row 6", but "the rule that holds a fix while a release is running";
    - not "§4.2" or "Q19", but the document's name and what that section says;
    - not "same as PROJ-142", but "PROJ-142, the same check on the invoice screen".

    The project's `GLOSSARY.md`, where it has one, gives a plain meaning for each such name.
14. **Define each term the first time it appears**: a column, a command, an acronym, a tool. Use the
    words the project's `GLOSSARY.md` gives it. Define it again if it comes back after a long gap.
    Leave undefined the words the project's `WRITING-RULES.md` lists as known to the reader.
15. **Explain a computer-science idea in everyday words**, not by its name alone: "it sorts the rows
    first, so a blank value crashed the sort" rather than "a None key broke the comparator".
16. **One idea per sentence, about 20 words at most.** Split stacked clauses. Use active voice.
17. **No noun stacks.** Three nouns in a row is the limit. Not "single-file delivery guard count",
    but "the check that expects one delivered file".
18. **One word, one meaning.** Once a thing has a name, keep that name. Don't switch between
    "check", "guard", "gate" and "validator" for the same thing.
19. **No "as above" and no coined labels.** Say the point again in a few words instead. Don't invent
    a name mid-text ("the fallback path", "option 2b") and then reuse it as if it were known.
20. **Say whether the reader needs to do anything.** If they don't, say "Nothing."
21. **No `file:line`, no commit hash and no command line.** The record holds them.
22. **Use the plain word.** Bookish words make the reader stop and look them up. Don't talk down,
    either: the reader is an adult who knows their own work.

    | Not | Say |
    |---|---|
    | prose | text, writing |
    | canonical | the official copy, the one to follow |
    | invariant | a rule that always holds |
    | orthogonal | separate, unrelated |
    | heuristic | rule of thumb, a best guess |
    | semantics | meaning, behaviour |
    | provenance | where it came from |
    | granular, granularity | detailed, how detailed |
    | salient, nuance | important, small difference |
    | artifact | the file, the output (name it) |
    | upstream, downstream | the step before, the step after (name it) |
    | boilerplate | text repeated unchanged everywhere it appears |
    | scaffolding | the empty structure, before anything fills it |
    | cadence | how often it happens |
    | narrative | the explanation, in sentences |

    A project adds its own rows in its `WRITING-RULES.md`, in a table with the same two headings.
23. **Know the reader.** A word the project's `WRITING-RULES.md` lists as known, or one the
    reader would know, gets no definition. This rule wins over rule 14: its "define each
    term" covers only a word the reader would not know.
24. **Say it once, then stop.** Each fact once, in about 40 words at most. No background the reader
    didn't ask for, and no definition where a plainer word would do.
25. **Fix the place, not the text.** A fix round changes only the places a check quotes and keeps
    the wording everywhere else. For each place, in order: cut it; else use a plainer word; a
    definition comes last, only when the word must stay.

## What stays in the record

These rules apply to the record only. Text for the reader has its own limit in rule 24.

26. **A line stays only if a later step or a reader acts on it**, and no other file already holds
    it. Otherwise, point to that file.
27. **A fact is at most about 40 words. A decision is one line**: what was decided, why, who decided,
    and when.
28. **Evidence is the literal command and its literal output.** Never describe output you could
    paste.

## Where these rules come from

Rules 1 to 11 are adapted from Humanizer (https://github.com/blader/humanizer, MIT licence,
copyright its authors), itself drawn from Wikipedia's *Signs of AI writing*
(https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing). Rule 16 follows ASD-STE100
Simplified Technical English (https://www.asd-ste100.org/), the plain English written for aircraft
maintenance manuals.

The rules were adapted on 2026-11-15 from the card-writing rules of the `dts7x-tooling` project
(its rules 1 to 3 and 5 to 29), with that project's card sections, tracker and named reader taken
out.
