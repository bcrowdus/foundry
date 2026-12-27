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
| Deploy | `/foundry-brain:digest-brain` | Off | `CLAUDE.md` declares a brain. Once for the batch, after the Deploy commit. It commits what it writes. |
| Deploy | `/mattpocock-skills:retro` | Person types | Optional, after the commit. |

## Reviews at Test

One review by a reviewer that did not build the change always runs. It needs no plugin and is not
listed. Each row marked `yes` under *Use* is one more. Change `Use` at any time.

| Review | Needs | Use | When |
| --- | --- | --- | --- |
| `code-review` at `medium` | Claude Code | yes | Every change. Always name `medium`, and `low` in a round 3. |
| `mattpocock-skills:code-review` | mattpocock-skills | yes | Every change. Give it the commit to compare from, and `spec.md` or `intent.md`. |
| `foundry-python:review-python` | foundry-python | no | Python changed and `CLAUDE.md` has a `## Python Standards` block. |
| `foundry-python:rubric-audit` | foundry-python | no | Python changed and `CLAUDE.md` has a `## Python Standards` block. `foundry-python:rubric-remediate` fixes a Fail. |

## Optional skills

Use one only where *Use* says `yes`. Where its plugin is not there, carry on without it and say so.

| Stage | Skill | Who | Use | When |
| --- | --- | --- | --- | --- |
| Intent, Spec | `mattpocock-skills:prototype` | Agent runs | yes | A design question that only running code can answer. The code is thrown away. |
| Spec | `/mattpocock-skills:to-spec` | Person types | no | Writes a spec from the conversation to the issue tracker. Copy what holds into `spec.md`. |
| Spec | `foundry-python:architect-feature` | Agent runs | no | A Python feature that needs a blueprint and its own rubric. |
| Plan | `mattpocock-skills:domain-modeling` | Agent runs | yes | Terms or decisions need sharpening. Records stay `proposed`. |
| Test | `foundry-python:promote-finding` | Agent runs | no | A finding seen twice. Run it before the proof. |

## Added

Local rules, numbered on their own: "Local rule 1", "Local rule 2".

Local rule 1. Follow the pipeline in `pipelines/flow/`. The files in `plugins/foundry-flow/` are the next version of the plugin, the one being edited. Do not run the pipeline from them.

Local rule 2. Change the pipeline's own files in `pipelines/flow/`, its tools and stages included, only by running `init-flow` again after a release. `FLOW-RULES.md` and `flow.json` are this project's own and are edited by hand.

Local rule 3. A drop is closed on its pull request's branch, never on the main branch, whether it is deployed or closed as *Not a bug*. Merge the main branch into the drop's branch and do the rest there: the proofs and the Done commit at Deploy, or the Done-log line and the folder's removal for *Not a bug*. Wherever `stages/06_deploy/CONTEXT.md` or `stages/01_intent/CONTEXT.md` says to rebase onto the main branch, to fast-forward it or to commit on it, do this instead. The person's merge of the pull request closes the drop, and for a plugin change it is also the release. Use a merge commit, not a squash, so the commit named in the Done log stays.

Local rule 4. Drops and post office entries are public. Name no other project or repository, and include no personal path or secret.

Local rule 5. A change to what a plugin or the repository's checks do is a drop. A small fix, such as a typo or a docs correction, can go straight to a pull request.

## Changed

Each entry names the plugin rule it replaces by number, what replaces it, why, who decided and when.
A locked rule cannot be replaced.
