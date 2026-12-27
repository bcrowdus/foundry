# Flow rules: this project's own

The pipeline's contracts are the same in every project. What differs here goes in this file, which
an update never overwrites. Settings a script reads are in `flow.json` beside it.

## This project

- **Gate:** {the command a commit must pass; also `gate` in `flow.json`}
- **Docs-only paths:** {paths the gate never reads, or none; also `docs_only`, with `docs_gate`}
- **Decision records:** {the folder; also `decision_records`}
- **Project glossary:** {the file, or none; also `glossary`}
- **Release notes:** {the file, or none; also `release_notes`}
- **Lasting notes:** {where a finished drop's knowledge goes; also `knowledge`}
- **Extra front matter:** {fields a drop's `intent.md` carries here, or none}

## Skills by stage

A name written with a leading `/` is a command the person types; the agent runs the others.

A contract names a skill through this table and the two below. "Person types" means the agent says
which command is due and waits. `Off` under *Who* means the person turned the skill down. A
`mattpocock-skills` entry needs that plugin; where it is not there, carry on without it and say so.

| Stage | Skill | Who | When |
| --- | --- | --- | --- |
| Intent, Spec | `/mattpocock-skills:grill-me` | Person types | Open questions. It writes no files. |
| Build | `mattpocock-skills:tdd` | Agent runs | Test-first steps. |
| Intent, Build, Test | `mattpocock-skills:diagnosing-bugs` | Agent runs | At Intent, a `type: defect` drop whose cause is not known. At Build and Test, only a hard bug that shows up along the way. |
| Deploy | `/foundry-brain:digest-brain` | Person types | `CLAUDE.md` declares a brain. Once for the batch, after the Deploy commit. It commits what it writes. |
| Deploy | `/mattpocock-skills:retro` | Person types | Optional, after the commit. |

## Reviews at Test

One review by a reviewer that did not build the change always runs. It needs no plugin and is not
listed. Each row marked `yes` under *Use* is one more. Change `Use` at any time.

| Review | Needs | Use | When |
| --- | --- | --- | --- |
| `code-review` at `medium` | Claude Code | yes | Every change. Always name `medium`, and `low` in a round 3. |
| `mattpocock-skills:code-review` | mattpocock-skills | {yes or no} | Every change. Give it the commit to compare from, and `spec.md` or `intent.md`. |
| `foundry-python:review-python` | foundry-python | {yes or no} | Python changed and `CLAUDE.md` has a `## Python Standards` block. |
| `foundry-python:rubric-audit` | foundry-python | {yes or no} | Python changed and `CLAUDE.md` has a `## Python Standards` block. `foundry-python:rubric-remediate` fixes a Fail. |

## Optional skills

Use one only where *Use* says `yes`. Where its plugin is not there, carry on without it and say so.

| Stage | Skill | Who | Use | When |
| --- | --- | --- | --- | --- |
| Intent, Spec | `mattpocock-skills:prototype` | Agent runs | {yes or no} | A design question that only running code can answer. The code is thrown away. |
| Spec | `/mattpocock-skills:to-spec` | Person types | {yes or no} | Writes a spec from the conversation to the issue tracker. Copy what holds into `spec.md`. |
| Spec | `foundry-python:architect-feature` | Agent runs | {yes or no} | A Python feature that needs a blueprint and its own rubric. |
| Plan | `mattpocock-skills:domain-modeling` | Agent runs | {yes or no} | Terms or decisions need sharpening. Records stay `proposed`. |
| Test | `foundry-python:promote-finding` | Agent runs | {yes or no} | A finding seen twice. Run it before the proof. |

## Added

Local rules, numbered on their own: "Local rule 1", "Local rule 2".

## Changed

Each entry names the plugin rule it replaces by number, what replaces it, why, who decided and when.
A locked rule cannot be replaced.
