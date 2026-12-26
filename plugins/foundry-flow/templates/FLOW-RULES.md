# Flow rules: this project's own

The pipeline's contracts are the same in every project. What differs here goes in this file, which
an update never overwrites. Settings a script reads are in `flow.json` beside it.

## This project

- **Gate:** {the command a commit must pass; also `gate` in `flow.json`}
- **Decision records:** {the folder; also `decision_records`}
- **Glossary:** {the file, or none; also `glossary`}
- **Release notes:** {the file, or none; also `release_notes`}
- **Lasting notes:** {where a finished drop's knowledge goes; also `knowledge`}
- **Extra front matter:** {fields a drop's `intent.md` carries here, or none}

## Skills by stage

A contract names a skill only through this table. "Person types" means the agent says which command
is due and waits. A `mattpocock-skills` entry needs that plugin; delete the row where it is absent.

| Stage | Skill | Who | When |
| --- | --- | --- | --- |
| Intent, Spec | `/mattpocock-skills:grill-me` | Person types | Open questions. It writes no files. |
| Build | `mattpocock-skills:tdd` | Agent runs | Test-first steps. |
| Build | `mattpocock-skills:diagnosing-bugs` | Agent runs | `type: defect` drops. |

## Added

Local rules, numbered on their own: "Local rule 1", "Local rule 2".

## Changed

Each entry names the plugin rule it replaces by number, what replaces it, why, who decided and when.
A locked rule cannot be replaced.
