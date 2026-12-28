# Working in this repository

Foundry is four plugins published from this one repository — `plugins/foundry-brain/`,
`plugins/foundry-python/`, `plugins/foundry-productivity/` and `plugins/foundry-flow/` — each
installing and versioning on its own. See
[FOUNDRY.md](FOUNDRY.md) for how they fit together and
[shared/PRECEDENCE.md](shared/PRECEDENCE.md) for the precedence chain.

**The repository root ships to nobody.** A plugin installs as an isolated copy of its own directory,
so `FOUNDRY.md`, this file, `README.md`, `docs/`, `scripts/` and `shared/` are unreachable from any
running skill. Anything a skill must read lives inside its own plugin.

## Rules for changing it

- **Keep ownership boundaries intact.** Each plugin's `RULES.md` owns its own domain.
  `shared/PRECEDENCE.md` arbitrates between plugins and adds no rules of its own — do not put plugin
  rules there.
- **A shared document is copied, never reached. Edit the source in `shared/`, never a copy**, then
  re-copy it to every plugin that carries it. A plugin cannot read a sibling's file, so anything two
  plugins both need is duplicated into each. `validate_repo.py` holds a table of each shared file
  and the plugins that carry it, and fails when a copy is missing or differs from its source by a
  single byte.
- **`${CLAUDE_PLUGIN_ROOT}` is the plugin's own root, so reach content directly:**
  `${CLAUDE_PLUGIN_ROOT}/RULES.md` is now correct and means *this plugin's* ruleset. A component
  segment (`${CLAUDE_PLUGIN_ROOT}/brain/…`) is a defect — it points at a subdirectory that does not
  exist. Claude Code also substitutes `${CLAUDE_PROJECT_DIR}`, and `${CLAUDE_PLUGIN_DATA}` for a
  plugin's saved data, which no plugin here uses.
- **Never reach another plugin, by path or by link.** The variable resolves to the calling plugin's
  install directory, so a sibling's files are invisible and the read fails silently. `validate_repo.py`
  rejects any `${CLAUDE_PLUGIN_ROOT}/<x>` that does not exist inside the plugin that wrote it, and any
  Markdown link climbing above a plugin's root. To ask whether a sibling is in use, read the consuming
  project's `CLAUDE.md` declaration — a `<brain-root>` line, or a `## Python Standards` block — not the
  filesystem.
- **`${CLAUDE_PLUGIN_ROOT}/<path>` belongs only in the adapter layer.** The variable is a Claude
  Code construct that only Claude Code expands, so a portable document carrying one is either
  dead text or unusable in another runtime. Two tiers:

  | Tier | Files | The variable |
  |---|---|---|
  | **Adapter** — Claude Code specific | `*/skills/`, `*/agents/`, `*/hooks/`, `.claude-plugin/` | Allowed, and usually required: a skill runs with the consuming project as its working directory, so it has no other way to name a framework file |
  | **Portable** — any runtime, or copied into a project | Every plugin's `procedures/` and `PROCEDURES.md`, `foundry-python/{guides,rubrics,templates}/`, `foundry-brain/{templates,migrations,prompts}/`, `foundry-productivity/templates/`, `foundry-flow/templates/`, `shared/PRECEDENCE.md`, each plugin's `RULES.md` | **Forbidden as a path.** Link with plugin-relative paths, which resolve under every delivery mechanism. `validate_repo.py` enforces this |

  Naming the variable in a sentence to explain the Claude binding is fine anywhere; writing it as a
  *path* in a portable file is the defect. Where a portable document needs the install location,
  call it "the framework" and let the adapter layer supply the resolved path — the installed cache
  path contains the plugin version, so a baked absolute path breaks on the next upgrade.
- **A skill's steps live in a procedure; the skill file only points at it.** Each plugin keeps one
  file per procedure in its `procedures/` folder, and lists every procedure in its `PROCEDURES.md`
  with one line on when to use it — another runtime has no `description` field to find a skill by,
  so the index is how it finds one. An adapter file (a `SKILL.md` or an agent file) holds its
  frontmatter settings and one line pointing at the procedure, and nothing else: no steps, no
  rules, no examples. `validate_repo.py` checks this for each plugin listed as converted, and checks
  that the procedure it points at exists.
  A repository-only skill, under `.claude/skills/`, keeps its procedure in the root `procedures/` folder:
  [procedures/audit-pr.md](procedures/audit-pr.md) is how to audit a pull request here.
- **A procedure names the action, never the tool.** Write "start a reviewer in a fresh context",
  not the name of a Claude Code tool or slash command. The adapter file's frontmatter settings,
  such as its `tools` list, are where the tool is chosen. A procedure that names a tool runs only
  where that tool exists, which undoes the reason it was moved out of the skill. The exception is a
  tool the person chooses by name: `init-flow.md` offers Claude Code's `code-review`.
- **Every plugin carries a copy of the root `LICENSE`.** Edit the root file, then copy it to each
  plugin folder. `validate_repo.py` fails when a copy is missing or differs.
- **Executable code may ship, under two constraints.** Foundry is mostly prompts and config, but a
  script runs under any agent runtime while a skill runs only under Claude Code — so for anything
  deterministic (rendering, validation), a script is the more portable artifact, not the compromise.
  It must be **standard library only**, and the prompt-side instructions must still work where it
  cannot run. Where it lives follows what invokes it:

  | Invoked by | Lives in | Example |
  |---|---|---|
  | A consuming project or another runtime, directly | `<plugin>/tools/` | `plugins/foundry-flow/tools/install.py` |
  | One skill, and only that skill | A `scripts/` folder in that skill | none at present |
  | This repository's own development | `scripts/` — ships to nobody | `scripts/validate_repo.py` |

  A skill-bound script sits with the assets it operates on, in its own `scripts/` folder beside
  `templates/`.
- **Prefer clarifying an existing rule over adding a new one.**
- **Do not name or link another project or repository, or say something came from one.** Generic
  examples and public tools are fine. Licence credits stay.
- **One vocabulary standard covers every document here.** It rules out words that name parts of a
  document from an editor's point of view — `prose`, `copy`, `boilerplate`, `scaffolding`,
  `cadence`. They pass as ordinary English and only mean something to someone who edits text for a
  living. Say the concrete thing instead. It applies to rulesets, skill instructions, templates,
  migrations, guides, and `docs/`.
- **A skill's frontmatter needs `name` and `description`.** Without a description the model cannot
  route to it.
- **A plugin's `name` in its `plugin.json` is its slash-command prefix.** Changing it renames every
  command the plugin owns and breaks every project file that names them. `validate_repo.py`
  checks the name matches its directory.
- **A skill with `disable-model-invocation: true` cannot be preloaded into an agent.** Preloading
  draws from the same pool the model can invoke.
- **Skills take a single free-form argument string.** There are no `--flags`. Do not write
  documentation examples that imply otherwise.

## Changing Foundry with its own pipeline

A change to what a plugin or the repository's checks do is a drop. A small fix, such as a typo or a
docs correction, can go straight to a pull request. The pipeline starts at
[pipelines/flow/CONTEXT.md](pipelines/flow/CONTEXT.md).

There are two sets of `foundry-flow` files here:

- `pipelines/flow/` is the released pipeline that runs here. Only `init-flow` changes its tools and
  stages, after a release. `FLOW-RULES.md` and `flow.json` in it are this repository's own settings,
  and are edited by hand.
- `plugins/foundry-flow/` is the next version of the plugin. To change `foundry-flow`, edit it here.

## Before pushing

```bash
git fetch origin
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
for target in . plugins/*; do claude plugin validate "$target" --strict; done
```

Both gates, and both matter. Validating the repository root checks the **marketplace** manifest only —
it opens no `plugin.json` — so each plugin is validated separately; CI does the same with a matrix.

Fetch first, because `validate_repo.py` compares each changed plugin's version with the `origin/main` you
last fetched, and fails when it is not higher. [docs/releasing.md](docs/releasing.md) says when to raise
it.

Confirm every `${CLAUDE_PLUGIN_ROOT}` reference resolves inside its own plugin.
