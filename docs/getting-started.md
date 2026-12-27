# Getting started

This takes a project from nothing to its first change through `foundry-flow`. It assumes Claude
Code v2.1 or later. For what each plugin holds, see the [README](../README.md).

## 1. Install

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-flow           # changes as drops through six stages
/plugin install foundry-python         # optional: Python standards and rubrics
/plugin install foundry-brain          # optional: knowledge capture
/plugin install foundry-productivity   # optional: plain words and session handoff
```

Each plugin works without the others. `/plugin list` shows what loaded. If a plugin's skills are
missing, check `/doctor`.

`foundry-sdlc` is a different delivery flow, built on roles and agents. A piece of work goes
through it or through `foundry-flow`, not both. To use it, see its
[README](../plugins/foundry-sdlc/README.md).

## 2. Set up the project

The project must be a git repository. The pipeline's scripts need Python 3.10 or later. From inside
the project:

```
/foundry-flow:init-flow
```

It reads the project first, asks one question at a time, and writes nothing until you say yes to
its plan. It asks about:

- the gate, which is the command that must pass before a commit;
- which paths the gate never reads;
- where decision records, the glossary and lasting knowledge go;
- which release notes, if any, must name each deployed drop;
- whether to install the commit hook;
- which optional reviews and skills to use.

Where `foundry-python`, `foundry-brain` or `foundry-productivity` is installed, it can run that
plugin's setup for you.

The pipeline lands in `pipelines/flow/`, with `pipelines/__init__.py` and `pipelines/.gitignore`
beside it, and your `CLAUDE.md` gains a short block that points to it. Commit these files when you
are ready.

## 3. Make a change

```
/foundry-flow:start-drop <what you want changed or fixed>
/foundry-flow:work-drop <drop number>      # run the next stage
/foundry-flow:work-drop                    # show the board
/foundry-flow:post-office <idea or bug>    # note it for later
```

A change is called a **drop**. It moves through Intent, Spec (optional), Plan, Build, Test and
Deploy. Each stage stops for you to read what it wrote before the next one starts.

After Plan you can run `/foundry-flow:playbook-audit drop-NNN`, which checks the drop's documents
before Build.

[foundry-flow's README](../plugins/foundry-flow/README.md) covers the reviews at Test, the plain
copies of each document, the commit rules and the settings.

## 4. Use the other plugins

Each of these also works in a project without `foundry-flow`.

**Python standards.** Run `/foundry-python:init-standards` if `init-flow` did not.

```
/foundry-python:architect-feature <feature>   # blueprint and feature rubric, before the code
/foundry-python:rubric-audit src/             # Pass/Fail, can block a merge
/foundry-python:rubric-remediate              # fix what the audit failed
/foundry-python:review-python src/            # advice only
```

**Knowledge.** Run `/foundry-brain:init-brain` if `init-flow` did not.

```
/foundry-brain:brain-dump we chose X over Y because Z
/foundry-brain:digest-brain                   # folds captures into the wiki
/foundry-brain:query-brain what did we decide about X
```

**Writing and session handoff.**

```
/foundry-productivity:init-writing            # say who reads the project's text
/foundry-productivity:in-laymans-terms <text>
/foundry-productivity:session-handoff         # before /clear
/foundry-productivity:session-handoff-resume  # after /clear
```

Session handoff works only in a named session, and asks you to name one that has no name. Nothing
loads by itself after `/clear`, so run the resume command.

## 5. Add your own rules

Each plugin reads one file that your project owns, after the plugin's own `RULES.md`:

| Plugin | File | Where |
|---|---|---|
| foundry-flow | `FLOW-RULES.md` | `pipelines/flow/` |
| foundry-python | `PYTHON-RULES.md` | the project root |
| foundry-brain | `BRAIN-RULES.md` | the brain's folder |
| foundry-productivity | `WRITING-RULES.md` | the project root |

Put new rules under `## Added`, and replaced ones under `## Changed` with the reason. A rule listed
under `## Locked rules` in a plugin's `RULES.md` can be made stricter but not replaced.
[PRECEDENCE.md](../shared/PRECEDENCE.md) says which rule wins.

## If something is wrong

- **Skills do not appear.** Run `/plugin list`, then `/doctor`.
- **Every skill appears twice.** An older standalone plugin that Foundry replaced is still
  installed. Uninstall it.
- **A commit is refused.** The message says why. With a gate set, every changed or new file
  outside the pipeline's documents has to be staged.
