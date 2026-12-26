# init-flow: put the change pipeline into a project, or update it

Read [RULES.md](../RULES.md) first.

## Inputs

- The project root: the current working directory.
- What the person said when asking.

## Steps

1. Run, from the framework: `python3 <the framework>/tools/install.py <project root> --check`.
   Report what it says. Where the pipeline is current, stop.
2. Run it without `--check`. Where it refuses because a pipeline file was edited, show the edit and
   ask: move it into `FLOW-RULES.md`, or overwrite it with `--force`.
3. On a first install, ask only what cannot be read from the project: the gate command, the decision
   records folder, the glossary file, release notes or none, and where lasting knowledge goes. Write
   the answers into `pipelines/flow/flow.json` and `pipelines/flow/FLOW-RULES.md`. A file that
   already exists keeps its place; point the setting at it and move nothing.
4. Add this block to the project's `CLAUDE.md`, once:

   ```markdown
   ## Change pipeline

   Changes go through `pipelines/flow/CONTEXT.md`.
   ```

5. Ask before installing the commit hook: `python3 -m flow_pipeline.hook install`. It never
   replaces another hook without the person's yes.
6. Where Python standards or a brain are wanted and not yet declared, say which setup step of that
   plugin to run. Do not copy their files.
7. Report each file written.

Commit only when the person asks: inspect `git status` and stage each file by explicit path.
