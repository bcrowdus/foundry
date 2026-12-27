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
   A `warning:` line about an installed package named `pipelines` goes in the plan. Where the
   project runs its own Python, such as a virtual environment, run this with it.
   The pipeline needs git. Where the project is not a git repository, say so now: the person makes
   it one and starts again, or stops here. Never run `git init`.
2. Read what the project already has: `CLAUDE.md` and what it declares (`<brain-root>`,
   `## Python Standards`, `## Writing`), a test or check command, a decision records folder, a
   glossary, release notes, a knowledge folder, and whether it has a pre-commit hook. The glossary
   is the file the `## Writing` block names, on an update `flow.json`'s `glossary`, or else
   `GLOSSARY.md`. Where it exists, check that its entries can be looked up:
   `python3 <the framework>/tools/glossary_terms.py --check --glossary <the glossary>`. It prints
   each line that looks like an entry the lookup cannot read. It judges by shape, so open those
   lines and leave out any that is not an entry.
3. See which of these setup procedures are available in this session: `init-brain`
   (foundry-brain), `init-standards` (foundry-python), `init-writing` (foundry-productivity). For
   each `ask about` or `offer the new row for` line of the `--plan` run, and each row under *Skills
   by stage* in the framework's `templates/FLOW-RULES.md`, see whether its plugin is installed. Go
   by the plugin, not by the skills listed in the session: a skill only a person can start may be
   left out of that list. Where this cannot be told, ask the person. Do not open or copy another
   plugin's files.
4. **An update, or a setup that was interrupted.** Where the pipeline is already there, a line under
   *This project* in `FLOW-RULES.md` that is filled in is an answer, with its value in `flow.json`.
   A line that is missing or still holds `{...}` was never answered, so ask and fill it in. The
   exception is a setting `flow.json` holds with a value other than the installer's default. Also ask about a setting the person wants to change. Where the pipeline is
   current, every line is filled, the `CLAUDE.md` block is there under its current heading with its glossary lines, the
   glossary check found no unread entry, no `ask about` or
   `offer the new row for` line names a review or skill whose plugin is installed, the run offers no
   new wording or label, and nothing is to change, say so and stop.

## 2. Ask (changes nothing)

One question at a time, each with what step 1 found as the suggested answer. Skip what the project
or the person has already settled. Offer a Foundry option only where the project has not declared
it; where its plugin is not available, say so beside the option.

| Question | Choices | A Foundry option also needs |
| --- | --- | --- |
| Gate: what must pass before a commit? | A command, none, or set up Python standards (foundry-python) | Whether to add rules of the project's own |
| Which paths does the gate never read? Asked only with a gate | Paths, or none. Suggest `pipelines/flow/drops/` and the decision records folder | |
| Where do decision records go? | A folder; default `docs/adr` | |
| Glossary? | A file, none, or set up writing rules (foundry-productivity) | Who reads the project's text and what they know; `WRITING-RULES.md` wanted; `GLOSSARY.md` wanted |
| Release notes that name each deployed drop? | A file, or none | |
| Where does lasting knowledge go? | A folder, none, or a brain (foundry-brain) | Brain folder; register; who reviews it; rules of the brain's own |
| Install the commit hook? | Yes or no. Where another hook exists: keep it, or replace it (a backup is kept) | |

**The glossary's label.** `offer the new label for the project glossary line` means
`FLOW-RULES.md` says `- **Glossary:**` for the project's glossary, which reads as if it covered the
pipeline's too. Ask whether to change the label to `- **Project glossary:**`. On a yes, change the
label only. On a no, add `Kept as it is.` at the end of that line, so it is not offered again.

**Docs-only paths.** Say what the answer does: a commit of only these paths, on top of content the
gate has passed, does not run the gate. So a path the gate reads, such as a document a test opens
or a folder a linter checks, is never one. Read the gate before suggesting a path. Where there is a
short check for those paths, ask for it too.

**Missing and outdated stage skills.** An `ask about` line for a row under *Skills by stage* means
the project's file lacks it: offer it where its plugin is installed. `offer the new row for` means
the row is an earlier version's: show the old and new rows, and ask whether to change it. `offer the
new wording above the skills table` means the text there still says to delete a row whose plugin is
missing: show it beside the template's text under *Skills by stage*, which also explains the leading
`/` and `Off`, and ask whether to replace it.

**Outdated review row.** `offer the new row for code-review` means the row under *Reviews at Test*
is an earlier version's, which names only `medium` and so keeps a round 3 from running at `low`.
It needs no plugin. Show the old and new rows, and ask whether to change it.

**Reviews and optional skills.** Ask about those the `--plan` run lists as `ask about` and whose
plugin is installed, as two questions: the reviews at Test, then the optional skills. Each can
be turned down on its own. The rows, with what each does and when it runs, are under *Reviews at
Test* and *Optional skills* in the framework's `templates/FLOW-RULES.md`. `code-review` is suggested
as yes, and it runs at `medium`. Say that one review by a fresh reviewer runs whatever is chosen,
and that the Python reviews run only where `CLAUDE.md` has a `## Python Standards` block. Offer
nothing whose plugin is not installed, and do not ask again about a row already marked `yes` or `no`.

**Entries the lookup cannot read.** Where step 1 found any, show them by line, say that plain-words
lookups miss them, and ask whether to fix their layout. A fix changes the layout only: the term on
its own line as `**Term**:`, its meaning on the lines below, a blank line between entries. It never
changes, adds or drops a word of a term or its meaning. On a no, leave the file as it is.

For each pipeline file edited in the project, ask: move the edit into `FLOW-RULES.md`, or overwrite
it.

## 3. Show the plan (changes nothing)

Show, together:

- any warning from step 1, first: the person may cancel over it;
- every file and folder the pipeline will create, change or remove, from the `--plan` run, plus the
  `CLAUDE.md` block and the hook. A `GLOSSARY.md` of the pipeline's own words goes in
  `pipelines/flow/`, apart from the project's glossary. The pipeline's scripts go in `pipelines/flow/tools/`;
  `pipelines/__init__.py` is made only where there is none;
- each setting and its value;
- each glossary entry whose layout will change, as it is and as it will be;
- each review and optional skill, marked yes or no, and each stage skill row added or changed;
- each other setup that will run, in order, and what it creates:
  `init-brain` (`raw/`, `wiki/`, `archive/` with a `.gitkeep` in each, `.gitignore`, a `CLAUDE.md`
  block, a `README.md` in `raw/` and `wiki/` for a plain-language brain, and `BRAIN-RULES.md` if
  wanted);
  `init-standards` (`pyproject.toml`, `rubrics/`, a `CLAUDE.md` block, and `.pre-commit-config.yaml`
  and `PYTHON-RULES.md` if wanted);
  `init-writing` (a `CLAUDE.md` block, and the files chosen);
- each chosen plugin that is not available. The person installs it first, or carries on without it.

Then ask: go ahead, change an answer, or cancel. Only a clear yes starts step 4.

## 4. Set up

1. **Other setups first**, because the pipeline's settings point at what they create. Run each
   chosen one through its own plugin, giving it every answer already collected, including "no" to
   rules of the project's own, so it does not ask again. Where one fails or stops, say what it left
   and ask whether to carry on.
2. **The pipeline.** For each edit the person chose to keep, add it to
   `pipelines/flow/FLOW-RULES.md` first. Then run
   `python3 <the framework>/tools/install.py <project root>`, with `--force` where there was any
   edited file: both choices replace it. Where this removes a `flow_pipeline/`
   folder from an earlier setup, say that branches started before can still commit, with a warning
   and no checks, until they merge this change.
3. **Settings**, in `pipelines/flow/flow.json` and `FLOW-RULES.md`. A file that already exists
   stays where it is; point the setting at it and move nothing. Fill every line under *This project*,
   writing `none` where the answer is none (`null` in `flow.json`).
   - Under *Skills by stage*, a first setup deletes each row whose plugin is not installed, so that a
     later update offers it. An update leaves every row already there, whether or not its plugin is
     installed. It adds a missing row from the framework's template on a yes, and on a no adds it
     with `Off` under *Who*. An outdated row is replaced on a yes; on a no, add `Kept as it is.` to
     its *When*, so that it is not offered again.
   - Where new wording above the skills table was offered: on a yes, replace the text between the
     *Skills by stage* heading and its table with the template's; on a no, add `Kept as it is.`
     directly after the sentence that says to delete the row.
   - Under *Reviews at Test* and *Optional skills*, write each answer as the row's `Use`, `yes` or
     `no`. A row the file does not have is copied from the framework's template, with its heading,
     table head and the lines above the table where those are missing too, before `## Added`. Delete
     a row that was never answered and whose plugin is not installed, so that a later update offers
     it. Keep an answered row even when its plugin is missing: Test records it as skipped.
   - Where the new `code-review` row was offered: on a yes, replace the row with the template's,
     keeping its `Use`; on a no, add `Kept as it is.` to its *When*.
   - Docs-only paths go in `docs_only` as a list, folders ending in `/`, and their short check, if
     any, in `docs_gate`. With none, or no gate, `docs_only` is `[]`. Add the line under *This
     project* where the file has none.
   - Run a gate the person gave once before writing it. Where it fails, show the output and ask:
     keep it, which refuses every commit until it passes, or leave `gate` as `null`.
   - After `init-standards`, `gate` is the gate commands its `CLAUDE.md` block names, joined with
     `&&`. Run them once first. Where they cannot run yet, leave `gate` as `null` and say what is
     missing, since a gate that fails would block every commit.
   - With a brain, `knowledge` is the brain's folder. Where the brain is the project's top folder,
     `knowledge` is `raw` and `not_stale` gets `wiki` and `archive`.
4. Add this block to the project's `CLAUDE.md`, once. Where the block is there without its
   glossary line, add the line. Where it is headed `## Change pipeline`, the heading an earlier
   version wrote, replace that heading and the sentence below it with these, and leave the rest of
   the block as it is:

   ```markdown
   ## Foundry-Flow Pipeline

   foundry-flow changes go through `pipelines/flow/CONTEXT.md`.

   - **Glossary:** `pipelines/flow/GLOSSARY.md`
   ```

   A lookup reads the project's own glossary first, so its meaning holds for a word both define.
   Where the person said yes to fixing the project's glossary, change the layout of those entries
   only, then run the `--check` command again and report any line still unread.

   The pipeline's line names only the pipeline's words. Where the project's glossary is not
   `GLOSSARY.md` and no `## Writing` block names it, add its own line above the pipeline's, so that a
   lookup finds it and reads it first:

   ```markdown
   - **Glossary:** `<the project's glossary>`
   ```

5. With a gate, say that a commit is refused while a file outside the pipeline's documents is
   changed or new and not staged. A file the person keeps untracked on purpose goes in
   `.gitignore` or `not_stale`, and they decide which. A git worktree inside the project, such as
   one under `.claude/worktrees/`, blocks every commit until it is ignored: where the project has
   or may have one, suggest adding its folder to `.gitignore`, and add it on a yes.
6. Where the person said yes to the hook: `python3 -m pipelines.flow.tools.hook install`, with `--force`
   only where they chose to replace another.
7. **Report** each file written, each setup run, and anything that failed or was left out.

Commit only when the person asks: inspect `git status` and stage each file by explicit path.
