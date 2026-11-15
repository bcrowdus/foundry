# foundry-flow

A delivery flow taken from Anthropic's *AI-Native SDLC Playbook*: Plan, Design, Build, Test,
Deploy and Maintain, after a Verify stage that checks a request is real before it is planned. Each
stage reads the file the stage before it committed, does one job, and commits one file of its own:
`verify.md`, `intent.md`, `spec.md`, `plan.md`, `evidence.md`, `review.md`, and in Maintain the
next `intent.md`. The chain of commits is the record of who asked for what, what the agent produced,
and who approved it.

A person approves only at the points the work's tier keeps. A small change stops twice: the release
manager before production, and the technical lead at the merge. Larger or riskier work adds the
technical lead's approval of the plan. Every other step runs on without asking.

foundry-flow is an alternative to foundry-sdlc, not an addition to it. foundry-sdlc hands an issue
from role to role; foundry-flow moves a feature by committed stage files. A project uses one of the
two, never both.

**What is here so far:** the rules, the stage documents and the two rubrics. The workspace, the
stage skills and agents, and the hooks are added in later releases.

| File | What it holds |
|---|---|
| [RULES.md](RULES.md) | The rules no stage may break, and which of them a project cannot replace |
| [docs/stages/](docs/stages/) | One document per stage: its purpose, who does what, the file it writes, its gate |
| [docs/triage-rubric.md](docs/triage-rubric.md) | Ordered rows that set a piece of work's tier |
| [docs/choice-rubric.md](docs/choice-rubric.md) | A scored choice between options, which decides only when its lead is clear |
| [templates/FLOW-RULES.md](templates/FLOW-RULES.md) | The project's own file of added and changed rules |
| [PROCEDURES.md](PROCEDURES.md) | Every procedure, with when to use it |

A project extends the rules in its own `FLOW-RULES.md`, kept in its `feature-run/` folder.

**It needs foundry-productivity**, and installing foundry-flow installs it too. Every file the
product owner reads goes through that plugin's writer, and then its cold checker (a second agent
that reads only the finished text, not the conversation behind it, and lists what a reader would
stop at), before it is offered for approval. foundry-flow keeps no copy of the writing rules; it carries only
[plain-language.md](plain-language.md), the word list its own documents follow, and
[PRECEDENCE.md](PRECEDENCE.md), how the Foundry plugins divide their work. Both are shared
documents, copied unchanged into each plugin that uses them.
