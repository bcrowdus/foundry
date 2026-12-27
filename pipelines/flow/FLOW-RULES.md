# Flow rules: this project's own

The pipeline's contracts are the same in every project. What differs here goes in this file, which
an update never overwrites. Settings a script reads are in `flow.json` beside it.

## This project

- **Gate:** `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
- **Docs-only paths:** `pipelines/flow/drops/` and `docs/adr/`, with `python3 scripts/validate_repo.py` as their short check
- **Decision records:** `docs/adr`
- **Project glossary:** none
- **Release notes:** none
- **Lasting notes:** none
- **Extra front matter:** none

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
| Deploy | `/mattpocock-skills:retro` | Person types | Optional, after the commit. |

## Reviews at Test

One review by a reviewer that did not build the change always runs. It needs no plugin and is not
listed. Each row marked `yes` under *Use* is one more. Change `Use` at any time.

| Review | Needs | Use | When |
| --- | --- | --- | --- |
| `code-review` at `medium` | Claude Code | yes | Every change. Always name `medium`, and `low` in a round 3. |
| `mattpocock-skills:code-review` | mattpocock-skills | yes | Every change. Give it the commit to compare from, and `spec.md` or `intent.md`. |

## Optional skills

Use one only where *Use* says `yes`. Where its plugin is not there, carry on without it and say so.

| Stage | Skill | Who | Use | When |
| --- | --- | --- | --- | --- |
| Intent, Spec | `mattpocock-skills:prototype` | Agent runs | yes | A design question that only running code can answer. The code is thrown away. |
| Spec | `/mattpocock-skills:to-spec` | Person types | no | Writes a spec from the conversation to the issue tracker. Copy what holds into `spec.md`. |
| Plan | `mattpocock-skills:domain-modeling` | Agent runs | yes | Terms or decisions need sharpening. Records stay `proposed`. |

## Added

Local rules, numbered on their own: "Local rule 1", "Local rule 2".

Local rule 1. Follow the pipeline in `pipelines/flow/`. The files in `plugins/foundry-flow/` are the next version of the plugin, the one being edited. Do not run the pipeline from them.

Local rule 2. Change the pipeline's own files in `pipelines/flow/`, its tools and stages included, only by running `init-flow` again after a release. `FLOW-RULES.md` and `flow.json` are this project's own and are edited by hand.

Local rule 3. Deploy runs on the pull request's branch, not on the main branch. Merge the main branch into it, run the proofs there, and commit Done there. Wherever `stages/06_deploy/CONTEXT.md` says to fast-forward or rebase to the main branch, or to commit on it, do this instead. The person's merge of the pull request is the release. Use a merge commit, not a squash, so the commit named in the Done log stays.

Local rule 4. Drops and post office entries are public. Name no other project or repository, and include no personal path or secret.

## Changed

Each entry names the plugin rule it replaces by number, what replaces it, why, who decided and when.
A locked rule cannot be replaced.
