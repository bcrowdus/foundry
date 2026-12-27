# foundry-productivity

Tools that serve every project, whatever else it uses: putting text in plain words for a
person who reads it without the conversation behind it, and handing a long session to a fresh context. Installs and versions on its
own; it needs no other Foundry plugin.

| Kind | Name | What it does |
|---|---|---|
| Skill | `in-laymans-terms` | Puts a text in plain words for a reader without its context, keeping every point unless a summary is asked for |
| Skill | `session-handoff` | Writes what is in flight to a handoff file named for the session |
| Skill | `session-handoff-resume` | After `/clear`, loads this session's handoff and says whether it may start on the next step or should ask first |
| Skill | `init-writing` | Declares the writing rules in a project's `CLAUDE.md`, and writes its `WRITING-RULES.md` and `GLOSSARY.md` if wanted |
| Tool | `tools/session_handoff_resume.py` | Loads a handoff by session name, checks how stale it is, and marks it used |
| Tool | `tools/glossary_terms.py` | Prints only the glossary entries whose term a text uses, the project's own meaning first |

Four skills. Every skill's steps are in [procedures/](procedures/), listed in
[PROCEDURES.md](PROCEDURES.md), so another agent tool can follow them. The rules are in
[RULES.md](RULES.md).

A project names its reader and glossary in its `CLAUDE.md`. Run
`/foundry-productivity:init-writing` to declare them. Each skill here then follows the project's
`WRITING-RULES.md`.

The scripts are standard-library Python 3. Where Python cannot run, each procedure says how to do
the same check by hand.
