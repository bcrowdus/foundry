# Consuming-project CLAUDE.md template

Copy the block below into the `CLAUDE.md` of any project that uses Foundry's brain component, and
fill in the bracketed values. The plugin's skills read this to find the brain; without it they
have to guess.

```markdown
## Brain

This project uses the `foundry` plugin's brain component. Its full ruleset is authoritative except
where this file explicitly overrides a rule.

- **`<brain-root>`:** [`.` for the repo root, or `brain/` for a subfolder]
- **Who the human is:** [one or two lines — enough context for the digest to know whose thinking
  it is curating]
- **Commit prefix:** [none, or e.g. `brain:` — see RULES.md rule 13]
- **Version-controlled:** [yes / no — if no, the skills skip every commit step]

### Local rules on top of the kernel

- [Any project-specific rule: a domain boundary, an extra sensitivity rule, a naming convention.
  Delete this section if there are none.]

### Project registry

*Only needed in a brain that absorbs from other projects' brains — delete this section otherwise.
This list is the permission boundary for `absorb-projects` (see RULES.md rule 18): it reads these
paths and nothing else.*

| Project | Path | Brain root | Absorb? |
|---|---|---|---|
| [name] | [absolute or ~-relative path to the repo] | [`.` or `brain/`] | yes |
| [name] | [path] | [`.` or `brain/`] | **excluded** — [why] |

Frontmatter convention for project pages in this brain: [e.g. `language`, `status`, `started`,
`repo` — or delete this line if there is none].
```

## Notes

- Only `<brain-root>` is strictly required. The rest sharpen the digest's judgement.
- Do **not** restate kernel rules here — the plugin already carries them, and a stale copy is
  worse than no copy.
- `raw/local/` should be gitignored in a version-controlled brain. Add `raw/local/` to the
  project's `.gitignore` (path relative to `<brain-root>`).
