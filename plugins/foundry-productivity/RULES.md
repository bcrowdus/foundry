# RULES.md — foundry-productivity

The ruleset for this plugin's procedures: what a rewrite may change, and what a session handoff may
hold.

A project extends these rules in its own `WRITING-RULES.md` (see *The project's file*, below).

## Rules

1. **Never add a fact.** Writing or rewriting text never adds a fact, number, name, date, quote or
   citation that is not in the source. A missing detail is asked for, or written as `not checked`.
2. **Keep what it says.** A rewrite may change the shape of the text and cut what repeats, but it
   keeps every supported claim. A claim dropped by a rewrite is an error unless the person asked for
   a summary.
3. **A handoff file holds pointers, never secrets, and is never committed.** It names commits, paths
   and ticket ids that the next context can open. It holds no credential, token or key, and nothing
   read from a secrets file. It lives in `.session-handoff/`, which the project's
   `.gitignore` ignores.
4. **Land durable facts before handing off.** A decision, a result or a changed state belongs in the
   project's own files, where the next person finds it. The handoff file only points at them.
5. **A handoff is loaded by name.** A context loads only the handoff file named for its own
   session. It reads no other handoff, and loads none on its own after a clear.
6. **Commit only what the operation owns.** No procedure in this plugin commits on its own. Where
   the person asks for a commit, inspect `git status` first and stage each file by explicit path,
   never the whole worktree.

## Locked rules

A project's `WRITING-RULES.md`, and its `CLAUDE.md`, may add to these rules with a stricter local
rule, but may never replace them. A `## Changed` entry that names one is refused: the procedure does
not apply it, and says so.

| # | Rule | Why it is locked |
|---|---|---|
| 1 | 1 | A reader decides on what the text says. An invented fact misleads them, and nothing downstream can tell it from a real one |
| 2 | 3 | A secret in a handoff file, or a committed handoff file, leaks the moment the repository is shared |

## The project's file

`WRITING-RULES.md` is the project's extension file, as the precedence document describes. Its
default location is the project root; the `## Writing` block in the project's `CLAUDE.md` may name
another. It says who reads the project's text, and holds any rules the project adds. It has two
sections:

- `## Added`: the project's own rules, numbered "Local rule 1", "Local rule 2". Local rule 1 is
  usually the reader: who reads the text, what they already know, and the words they need no
  definition for.
- `## Changed`: each entry names the rule it replaces, says what replaces it, and says why, with who
  decided and when.

`init-writing` writes the `## Writing` block and, if wanted, the file from
[templates/WRITING-RULES.md](templates/WRITING-RULES.md). Each procedure here reads
this file after these rules, where the project has one. `in-laymans-terms` also reads the glossary
the block names.

## Change log

| Date | Change |
|---|---|
| 2026-11-15 | First version, with the plugin. |
| 2026-12-25 | 2.0.0. Replaced the humanizer (`humanize`, `humanizer.md`) with `in-laymans-terms`, and removed `write-for-reader`, the `plain-checker` agent, the lint script and the plugin's copies of the writing rules and plain-language standard. The rules for the checker and the script (previously 4 to 6) are gone, as is the rule to read `WRITING-RULES.md` first (previously 1), so previous rules 2, 3, 7, 8, 9 and 10 are now 1 to 6. Replaced the handoff: it is now resumed by session name with `session-handoff-resume`, and the session-start hook is gone. Previous rule 9 said "A hook never blocks"; the plugin now ships no hook. |
| 2026-12-27 | 2.4.0. Each procedure now reads the project's `WRITING-RULES.md`. Before, none of them did: only the story editor in `foundry-sdlc` read it, and that plugin is gone. |
