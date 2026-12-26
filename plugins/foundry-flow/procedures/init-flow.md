# init-flow: put the change pipeline into a project, or update it

A wizard in four steps: look, ask, show the plan, set up. **Nothing is written to the project
until the person says yes to the plan.** Cancelling before then leaves the project as it was.

Read [RULES.md](../RULES.md) first.

## Inputs

- The project root: the current working directory.
- What the person said when asking. An answer given there is not asked again.

## 1. Look (changes nothing)

1. Run, from the framework: `python3 <the framework>/tools/install.py <project root> --plan`.
   It lists what an install or update would write and writes nothing. Where it refuses, say why and
   stop, except for pipeline files edited in the project: note them for step 2.
2. Read what the project already has: `CLAUDE.md` and what it declares (`<brain-root>`,
   `## Python Standards`, `## Writing`), a test or check command, a decision records folder, a
   glossary, release notes, a knowledge folder, whether it is a git repository, and whether it has
   a pre-commit hook. Never run `git init`.
3. See which of these setup procedures are available in this session: `init-brain`
   (foundry-brain), `init-standards` (foundry-python), `init-writing` (foundry-productivity). Do not
   open or copy another plugin's files.
4. **An update.** Where `pipelines/flow/flow.json` exists, its settings and `FLOW-RULES.md` are the
   answers: ask only about a setting they do not hold, or one the person wants to change. Where the
   pipeline is current and nothing is to change, say so and stop.

## 2. Ask (changes nothing)

One question at a time, each with what step 1 found as the suggested answer. Skip what the project
or the person has already settled. Offer a Foundry option only where the project has not declared
it; where its plugin is not available, say so beside the option.

| Question | Choices | A Foundry option also needs |
| --- | --- | --- |
| Gate: what must pass before a commit? | A command, none, or set up Python standards (foundry-python) | Whether to add rules of the project's own |
| Where do decision records go? | A folder; default `docs/adr` | |
| Glossary? | A file, none, or set up writing rules (foundry-productivity) | Who reads the project's text and what they know; `WRITING-RULES.md` wanted; `GLOSSARY.md` wanted |
| Release notes that name each deployed drop? | A file, or none | |
| Where does lasting knowledge go? | A folder, none, or a brain (foundry-brain) | Brain folder; register; who reviews it; rules of the brain's own |
| Install the commit hook? | Yes or no. Where another hook exists: keep it, or replace it (a backup is kept) | |

For each pipeline file edited in the project, ask: move the edit into `FLOW-RULES.md`, or overwrite
it.

## 3. Show the plan (changes nothing)

Show, together:

- every file and folder the pipeline will create, change or remove, from the `--plan` run, plus the
  `CLAUDE.md` block and the hook;
- each setting and its value;
- each other setup that will run, in order, and what it creates:
  `init-brain` (`raw/`, `wiki/`, `archive/`, `.gitignore`, a `CLAUDE.md` block);
  `init-standards` (`pyproject.toml`, `.pre-commit-config.yaml`, `rubrics/`, a `CLAUDE.md` block);
  `init-writing` (a `CLAUDE.md` block, and the files chosen);
- each chosen plugin that is not available. The person installs it first, or carries on without it.

Then ask: go ahead, change an answer, or cancel. Only a clear yes starts step 4.

## 4. Set up

1. **Other setups first**, because the pipeline's settings point at what they create. Run each
   chosen one through its own plugin, giving it every answer already collected, including "no" to
   rules of the project's own, so it does not ask again. Where one fails or stops, say what it left
   and ask whether to carry on.
2. **The pipeline:** `python3 <the framework>/tools/install.py <project root>` (with `--force` only
   where the person chose to overwrite).
3. **Settings**, in `pipelines/flow/flow.json` and `FLOW-RULES.md`. A file that already exists
   stays where it is; point the setting at it and move nothing.
   - After `init-standards`, `gate` is the gate commands its `CLAUDE.md` block names, joined with
     `&&`. Run them once first. Where they cannot run yet, leave `gate` as `null` and say what is
     missing, since a gate that fails would block every commit.
   - With a brain, `knowledge` is the brain's folder. Where the brain is the project's top folder,
     `knowledge` is `raw` and `not_stale` gets `wiki` and `archive`.
4. Add this block to the project's `CLAUDE.md`, once:

   ```markdown
   ## Change pipeline

   Changes go through `pipelines/flow/CONTEXT.md`.
   ```

5. Where the person said yes to the hook: `python3 -m flow_pipeline.hook install`, with `--force`
   only where they chose to replace another.
6. **Report** each file written, each setup run, and anything that failed or was left out.

Commit only when the person asks: inspect `git status` and stage each file by explicit path.
