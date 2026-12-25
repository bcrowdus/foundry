# foundry-productivity

Tools that serve every project, whatever else it uses: writing text a person reads without the
conversation behind it, and handing a long session to a fresh context. Installs and versions on its
own; it needs no other Foundry plugin.

| Kind | Name | What it does |
|---|---|---|
| Skill | `in-laymans-terms` | Puts a text in plain words for a reader without its context, keeping every point unless a summary is asked for |
| Skill | `write-for-reader` | A fresh writer drafts the text, a lint script and a cold checker check it, and there is one fix round |
| Agent | `plain-checker` | The cold checker: reads only the text, lists Must fix and Could fix, edits nothing |
| Skill | `session-handoff` | Writes what is in flight to a handoff file named for the session |
| Skill | `session-handoff-resume` | After `/clear`, loads this session's handoff and says whether it may start on the next step or should ask first |
| Skill | `init-writing` | Declares the writing rules in a project's `CLAUDE.md`, and writes its `WRITING-RULES.md` and `GLOSSARY.md` if wanted |
| Tool | `tools/lint_text.py` | The script half of the checker: long sentences, bare codes, names with no words beside them, words from the plain-word table |
| Tool | `tools/session_handoff_resume.py` | Loads a handoff by session name, checks how stale it is, and marks it used |
| Tool | `tools/glossary_terms.py` | Prints only the glossary entries whose term a text uses |

Five skills, one agent. Every skill's steps are in [procedures/](procedures/), listed in
[PROCEDURES.md](PROCEDURES.md), so another agent tool can follow them. The rules are in
[RULES.md](RULES.md). The writing rules themselves are in [writing-rules.md](writing-rules.md), with
[plain-language.md](plain-language.md); both are shared documents, copied unchanged into each plugin
that uses them.

A project extends the writing rules in its own `WRITING-RULES.md`. Run
`/foundry-productivity:init-writing` to declare it.

The scripts are standard-library Python 3. Where Python cannot run, each procedure says how to do
the same check by hand.
