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
