# Working in this repository

Foundry is one plugin holding three components — `brain/`, `python/`, `sdlc/` — that were
previously separate repositories. See [FOUNDRY.md](FOUNDRY.md) for how they fit together and
[RULES.md](RULES.md) for the precedence chain.

## Rules for changing it

- **Keep ownership boundaries intact.** Each component's `RULES.md` owns its own domain. The root
  `RULES.md` arbitrates between components and adds no rules of its own — do not put component
  rules there.
- **Reach component content through `${CLAUDE_PLUGIN_ROOT}/<component>/`.** Never bare
  `${CLAUDE_PLUGIN_ROOT}/RULES.md` — that resolves to the arbitration document, not a component
  ruleset. `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PROJECT_DIR}` are the only variables Claude Code
  substitutes.
- **`${CLAUDE_PLUGIN_ROOT}/<path>` belongs only in the adapter layer.** The variable is a Claude
  Code construct that only the skill loader expands, so a portable document carrying one is either
  dead text or unusable in another runtime. Two tiers:

  | Tier | Files | The variable |
  |---|---|---|
  | **Adapter** — Claude Code specific | `*/skills/`, `*/agents/`, `.claude-plugin/` | Allowed, and usually required: a skill runs with the consuming project as its working directory, so it has no other way to name a framework file |
  | **Portable** — any runtime, or copied into a project | `python/guides/`, `python/rubrics/`, `python/templates/`, `brain/templates/`, `brain/migrations/`, `brain/prompts/`, `sdlc/docs/` | **Forbidden as a path.** Link with repository-relative paths, which resolve under every delivery mechanism. `validate_repo.py` enforces this |

  Naming the variable in prose to explain the Claude binding is fine anywhere; writing it as a
  *path* in a portable file is the defect. Where a portable document needs the install location,
  call it "the framework" and let the adapter layer supply the resolved path — the installed cache
  path contains the plugin version, so a baked absolute path breaks on the next upgrade.
- **Executable code may ship, under two constraints.** Foundry is mostly prompts and config, but a
  script runs under any agent runtime while a skill runs only under Claude Code — so for anything
  deterministic (rendering, validation), a script is the more portable artifact, not the compromise.
  It must be **standard library only**, and the prompt-side instructions must still work where it
  cannot run. Where it lives follows what invokes it:

  | Invoked by | Lives in | Example |
  |---|---|---|
  | A consuming project or another runtime, directly | `<component>/tools/` | `sdlc/tools/validate_task_contract.py` |
  | One skill, and only that skill | A `scripts/` folder in that skill | `sdlc/skills/create-agent/scripts/render_agent.py` |
  | This repository's own development | `scripts/` — ships to nobody | `scripts/validate_repo.py` |

  A skill-bound script sits with the assets it operates on, in its own `scripts/` folder beside
  `templates/`. Separating a renderer from its templates means a grammar change has to remember two
  directories; keeping each kind of asset in its own named folder keeps the skill directory legible
  as it grows.
- **Do not add tracker, stack, product, or project-specific examples to core SDLC documents.**
- **Prefer clarifying an existing rule over adding a new one.**
- **A skill's frontmatter needs `name` and `description`.** Without a description the model cannot
  route to it.
- **`disallowedTools: Skill` belongs to the five SDLC role agent templates only.** It is not a
  repository-wide policy. Skills are unrestricted, and `python/agents/python-auditor.md` keeps
  `Skill` deliberately.
- **A skill with `disable-model-invocation: true` cannot be preloaded into an agent.** Preloading
  draws from the same pool the model can invoke.
- **When changing a rule referenced by `task-contract.schema.json` or `task-contract.md`**, update
  the examples in the same change, and validate the schema as JSON afterwards.
- **The stage name `qa` is pinned by the contract schema.** The role and skill are also `qa`; do not
  rename either.
- **Skills take a single free-form argument string.** There are no `--flags`. Do not write
  documentation examples that imply otherwise.

## Before pushing

```bash
claude plugin validate . --strict
```

Confirm every `${CLAUDE_PLUGIN_ROOT}` reference resolves to a real path, and that no `{% %}`
template markers survive into generated output.
