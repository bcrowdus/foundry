# Procedures — foundry-productivity

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill or
an agent that points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [humanize](procedures/humanize.md) | Text reads as machine-written and should read as a person wrote it, keeping what it says |
| 2 | [write-for-reader](procedures/write-for-reader.md) | A person must read a summary, question or report without the conversation that produced it: a fresh writer drafts it, a script and a cold checker check it, and there is one fix round |
| 3 | [plain-check](procedures/plain-check.md) | Started by `write-for-reader`: read one text cold and list what a reader would stop at, editing nothing |
| 4 | [session-handoff](procedures/session-handoff.md) | A long session is near the end of its context: write what is in flight to a handoff file, so a fresh context can pick it up |
| 5 | [init-writing](procedures/init-writing.md) | A project starts using these writing rules: declare them in its `CLAUDE.md`, and write its `WRITING-RULES.md` and `GLOSSARY.md` if wanted |

The rules every procedure follows are in [RULES.md](RULES.md).
