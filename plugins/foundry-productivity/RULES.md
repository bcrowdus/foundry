# RULES.md — foundry-productivity

The ruleset for this plugin's procedures: how they find the rules, what a rewrite may change, how
the writer and the checker stay apart, and what a session handoff may hold. The rules for how text
reads are not here. They are in [writing-rules.md](writing-rules.md), with the word list in
[plain-language.md](plain-language.md). Those two are shared documents: their source is in the repository's `shared/` folder, and the copies here are
byte-identical to it.

A project extends these rules in its own `WRITING-RULES.md` (see *The project's file*, below).

## Rules

1. **Read the project's file first.** Every writing procedure reads the project's `WRITING-RULES.md`
   first, then this plugin's [writing-rules.md](writing-rules.md). The project's `CLAUDE.md`
   declares where the file is, in a `## Writing` block; without a declaration it is at the project
   root, and without a file the plugin's rules apply as shipped. Where the two disagree, the
   project's file wins, unless the rule is locked (*Locked rules*, below). A project that keeps its
   own copy of a template uses its copy in full instead of the plugin's.
2. **Never add a fact.** Writing or rewriting text never adds a fact, number, name, date, quote or
   citation that is not in the source. A missing detail is asked for, or written as `not checked`.
   This is writing rule 8 in [writing-rules.md](writing-rules.md), repeated here so it can be
   locked.
3. **Keep what it says.** A rewrite may change the shape of the text and cut what repeats, but it
   keeps every supported claim. A claim dropped by a rewrite is an error unless the person asked for
   a summary.
4. **The checker reads only the text, and edits nothing.** The cold checker reads the text it is
   given and the rule excerpts it is given, and nothing else: not the source, not the conversation,
   not the glossary. It lists faults; it changes no file. A checker that knows the source reads
   what the writer meant instead of what the writer wrote.
5. **One fix round.** The writer fixes the checker's *Must fix* findings only, and changes only the
   places the checker quotes (writing rule 25). There is one check round. The session that started
   the writer fixes anything left over.
6. **A script checks what a script can see.** `tools/lint_text.py` runs on the writer's draft
   before the checker reads it. It reads its plain-word table from
   [writing-rules.md](writing-rules.md) and from the project's `WRITING-RULES.md`, so the words are
   listed once. Where the script cannot run, the writer checks the same faults by hand.
7. **A handoff file holds pointers, never secrets, and is never committed.** It names commits, paths
   and ticket ids that the next context can open. It holds no credential, token or key, and nothing
   read from a secrets file. It lives in `.session-handoff/`, which the project's
   `.gitignore` ignores.
8. **Land durable facts before handing off.** A decision, a result or a changed state belongs in the
   project's own files, where the next person finds it. The handoff file only points at them.
9. **A handoff is loaded by name.** A context loads only the handoff file named for its own
   session. It reads no other handoff, and loads none on its own after a clear.
10. **Commit only what the operation owns.** No procedure in this plugin commits on its own. Where
    the person asks for a commit, inspect `git status` first and stage each file by explicit path,
    never the whole worktree.

## Locked rules

A project's `WRITING-RULES.md`, and its `CLAUDE.md`, may add to these rules with a stricter local
rule, but may never replace them. A `## Changed` entry that names one is refused: the procedure does
not apply it, and says so.

| # | Rule | Why it is locked |
|---|---|---|
| 1 | 2 | A reader decides on what the text says. An invented fact misleads them, and nothing downstream can tell it from a real one |
| 2 | 4 | A checker that reads the source, or edits the text, is no longer cold. Its findings would then miss the places a real reader stops |
| 3 | 7 | A secret in a handoff file, or a committed handoff file, leaks the moment the repository is shared |

## The project's file

`WRITING-RULES.md` is the project's extension file, as the precedence document describes. Its
default location is the project root; the `## Writing` block in the project's `CLAUDE.md` may name
another. It has two sections:

- `## Added`: rules this plugin does not have, numbered "Local rule 1", "Local rule 2". Local rule 1
  is usually the reader: who reads the text for the reader, what they already know, and the words
  they need no definition for. A table with the headings `| Not | Say |` adds rows to the plain-word
  table, and the lint script reads it.
- `## Changed`: each entry names the rule it replaces, as "writing rule N" for a rule in
  [writing-rules.md](writing-rules.md) or "rule N" for a rule in this file, says what replaces it,
  and says why, with who decided and when. Writing rule 8 is rule 2 here, so it is locked under
  either name.

`init-writing` writes the `## Writing` block and, if wanted, the file from
[templates/WRITING-RULES.md](templates/WRITING-RULES.md).

## Change log

| Date | Change |
|---|---|
| 2026-11-15 | First version, with the plugin. Adapted from the writing tools and session handoff of the `dts7x-tooling` project. |
| 2026-12-25 | 2.0.0. Replaced the humanizer (`humanize`, `humanizer.md`) with `in-laymans-terms`; rules 1 and 3 previously named the humanizer's pattern list and its patterns. Replaced the handoff: it is now resumed by session name with `session-handoff-resume`, and the session-start hook is gone. Rule 9 previously said "A hook never blocks"; the plugin now ships no hook. |
