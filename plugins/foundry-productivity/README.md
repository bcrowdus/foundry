# foundry-productivity

Tools that serve every project, whatever else it uses: writing text a person reads without the
conversation behind it, and handing a long session to a fresh context. Installs and versions on its
own; it needs no other Foundry plugin.

| Kind | Name | What it does |
|---|---|---|
| Skill | `humanize` | Rewrites text so it does not read as machine-written, keeping what it says |
| Skill | `write-for-reader` | A fresh writer drafts the text, a lint script and a cold checker check it, and there is one fix round |
| Agent | `plain-checker` | The cold checker: reads only the text, lists Must fix and Could fix, edits nothing |
| Skill | `session-handoff` | Writes what is in flight to a handoff file before the session is cleared |
| Hook | `session_handoff_hook.py` | On the first prompt after `/clear`, hands the new context its handoff file |
| Skill | `init-writing` | Declares the writing rules in a project's `CLAUDE.md`, and writes its `WRITING-RULES.md` and `GLOSSARY.md` if wanted |
| Tool | `tools/lint_text.py` | The script half of the checker: long sentences, bare codes, names with no words beside them, words from the plain-word table |
| Tool | `tools/session_handoff.py` | The handoff's delivery, for a runtime with no session-start hook |

Four skills, one agent. Every skill's steps are in [procedures/](procedures/), listed in
[PROCEDURES.md](PROCEDURES.md), so another agent tool can follow them. The rules are in
[RULES.md](RULES.md). The writing rules themselves are in [writing-rules.md](writing-rules.md), with
[plain-language.md](plain-language.md) and [humanizer.md](humanizer.md); all three are shared
documents, copied unchanged into each plugin that uses them.

A project extends the writing rules in its own `WRITING-RULES.md`. Run
`/foundry-productivity:init-writing` to declare it.

The scripts are standard-library Python 3. Where Python cannot run, each procedure says how to do
the same check by hand.
