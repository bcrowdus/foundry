# foundry-flow

Changes to a project move as **drops** through six stages: Intent, Spec, Plan, Build, Test, Deploy.
Each stage writes one thing, and the person reads it before the next begins.

```bash
/plugin install foundry-flow
/foundry-flow:init-flow        # setup wizard: asks, shows the plan, then writes
/foundry-flow:start-drop       # a new feature or defect
/foundry-flow:work-drop        # run the next stage, or show the board
/foundry-flow:post-office      # note an idea or bug for later
```

`/foundry-flow:playbook-audit drop-NNN` checks a drop's documents before Build. Only you start it.

## Post office

Ideas and bugs wait in `pipelines/flow/post-office/`, one file each. Say "add this to the post
office" at any time. You or Claude can add an entry, and only you accept or decline one. An
accepted entry becomes a drop, with its text filled into the intent. A declined one stays, with the
reason, in `declined/`, and `accepted/` holds a line for each that became a drop, so that a merge
never brings one back to the list. The board lists what is waiting, `next` before `later`, including entries added on another
branch. Only what is missing, or what happens, has to be written.

A project set up earlier gets it by running `init-flow` again.

## Reviews at Test

Test has two rounds: the whole change, then the fixes. Where the second finds a major or blocker bug
and its fix changes code, you are asked whether to run a third over those fixes, with `code-review` at `low` and the
`mattpocock-skills` `code-review`, where chosen. There is no fourth. A rubric audit that said Fail
is run again after the fix, even where only tests changed.

A finding counts as a bug only where it breaks something the intent, spec or a rule promised; a
crash, lost data or a write to a live system counts even where nothing is written. The intent says
what is allowed for each input, and every finding says where its input stands. A value seen in real
use (`Seen`, which covers a new input's allowed values), or the first one past an end of the range
(`Edge`, which for a rule with no ends is any value it refuses), is treated as any bug, as is a finding with no input involved (`No input`). One allowed but
never seen (`Not seen`) is the agent's to decide, unless it does harm, and then it is yours. One
further out, or of the wrong kind such as letters for a number (`Outside`), gets no code, unless it does harm and you ask for a fix. The agent also
decides minor suggestions, minor problems nobody can reproduce, minor bugs found at round 2 and
minor repeats, save harm from `Not seen` or `Outside`, and lists what it did and why. Where a later
round finds a major or blocker bug in the same rule, labelled `Seen`, `Edge` or `No input`, the drop
goes back to Spec to define the rule. For another major or blocker repeat, you choose, save a
harmless one labelled `Not seen`.

One review by a reviewer that did not build the change always runs, and needs no plugin. Setup also
offers, where each is available: Claude Code's `code-review` (suggested, at `medium`), the
`mattpocock-skills` `code-review`, and the `foundry-python` `review-python` and `rubric-audit`. Each
can be turned down, and a chosen one that is missing later is recorded as skipped. The choices are
in the project's `FLOW-RULES.md`, with the optional planning skills.

## Plain copies

`intent.md`, `spec.md` and `plan.md` each get a plain copy beside them for the person, ending in
`-plain.md`. The agent writes it with the steps in `pipelines/flow/in-laymans-terms.md`, which the
project holds, so no other plugin is needed. The board and the check warn when one is missing.

## Commits

With a gate set, a commit is refused while a file that is not one of the pipeline's documents is
changed or new and not staged. The gate does not run again on staged content it has passed, and
with `docs_only` set, a commit of only those paths runs `docs_gate` in its place.
`python3 -m pipelines.flow.tools.hook run --full` runs the whole gate.

## What the project holds

| Path | Holds | Updated by the plugin |
|---|---|---|
| `pipelines/flow/CONTEXT.md`, `stages/` | The contracts and templates | Yes |
| `pipelines/flow/in-laymans-terms.md` | How to write a plain copy | Yes |
| `pipelines/flow/GLOSSARY.md` | The pipeline's own words | Yes |
| `pipelines/flow/post-office/` | What is waiting. Its `CONTEXT.md` and `references/` are the plugin's; the entries are yours | Those two only |
| `pipelines/flow/tools/` | Board, check, proof runner, commit hook | Yes |
| `pipelines/__init__.py` | Lets Python find the scripts ahead of any installed package named `pipelines` | No |
| `pipelines/flow/FLOW-RULES.md`, `flow.json` | The project's rules and settings | No |
| `pipelines/flow/drops/` | The work, and the Done log | No |

The scripts need Python 3.10 or later and git, and no packages. The commit hook runs them without
Claude. Without the
hook, `python3 -m pipelines.flow.tools.hook commit -m "..."` runs the same checks. The proof runner and hook run commands with `/bin/sh`.

## Glossaries

The pipeline's words are in `pipelines/flow/GLOSSARY.md`, and the project's words stay in the
project's glossary. Setup names the pipeline's file in `CLAUDE.md`, so `foundry-productivity`'s
`in-laymans-terms`, where installed, reads both. The project's meaning holds where both define a
word. Setup also checks that the project's glossary entries can be looked up, and fixes only their
layout, only on a yes.

## Settings, `pipelines/flow/flow.json`

| Key | Meaning |
|---|---|
| `gate` | Command the hook runs after the drop check |
| `decision_records` | Folder of decision records, default `docs/adr` |
| `glossary` | Glossary file, default `GLOSSARY.md`, or `null` for none |
| `release_notes` | File that must name each deployed drop as `card: drop-NNN`, or `null` |
| `knowledge` | Folder of knowledge notes, or `null` |
| `not_stale` | Other paths whose changes do not make a proof stale |
| `docs_only` | Paths the gate never reads, default none |
| `docs_gate` | Command run in the gate's place for a commit of only `docs_only` paths, or `null` |

Rules are in [RULES.md](RULES.md), procedures in [PROCEDURES.md](PROCEDURES.md).

## Credits

`foundry-flow` is Brinn Crowdus's own work, based on the sources below. It is not an Anthropic
product, and none of these authors has endorsed it.

| Source | What `foundry-flow` takes from it | Terms |
|---|---|---|
| Anthropic, [*The AI-Native SDLC Playbook*](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) by Louis Claxton, 2026 ([PDF](https://assets.claude.com/5f640b0ae71b855ddd9989d43952da707f62866f.pdf)) | The stages and their handoffs, and the Playbook audit | © 2026 Anthropic PBC |
| Jake Van Clief and David McDermott, [*Interpretable Context Methodology: Folder Structure as Agentic Architecture*](https://arxiv.org/abs/2603.16021), 2026 | Numbered stage folders, each with its own contract | Paper: CC BY 4.0 |
| Jake Van Clief, [`icm-architect`](https://github.com/RinDig/icm-architect) skill | The checks the pipeline's layout was reviewed against | MIT |
| [Matt Pocock's skills](https://github.com/mattpocock/skills) | The grilling, test-first and review steps it names, and the `wait-what` skill the plain-words steps are adapted from | MIT, copyright (c) 2026 Matt Pocock |

The plain-words steps carry the MIT notice in full:
[procedures/in-laymans-terms.md](procedures/in-laymans-terms.md).
