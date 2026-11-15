# Consuming-project CLAUDE.md template

Copy the block below into the `CLAUDE.md` of any project that uses Foundry's brain component, and
fill in the bracketed values. The plugin's skills read this to find the brain; without it they
have to guess.

```markdown
## Brain

This project uses the `foundry` plugin's brain component. Its full ruleset is authoritative except
where this file explicitly overrides a rule.

- **`<brain-root>`:** [`.` for the repo root, or `brain/` for a subfolder]
- **Brain schema:** [the integer from the top of the kernel's RULES.md — written by `init-brain`,
  updated by `upgrade-brain`. Do not edit by hand.]
- **Who the human is:** [one or two lines — one person, a named set of people, or a team, and what
  they do. Enough context for the digest to know whose thinking it is curating.]
- **Register:** [the voice the wiki is written in — e.g. "plain language for a non-technical
  owner", "technical, for the platform team". Delete this line to leave it to the digest's
  judgement.]
- **Who reviews it:** [the person or role who can say "that is not how it works." Name someone;
  "the team" means nobody. Delete this line if no one does.]
- **Proposals:** [`on` to let the brain suggest and record ideas in `proposals/`. Delete this line
  or omit it for a knowledge base only — that is the default.]
- **Proposal budget:** [how many times one idea may be raised before it goes silent. Default 2.
  Delete this line to take the default.]
- **Commit prefix:** [none, or e.g. `brain:` — see RULES.md rule 13]
- **Version-controlled:** [yes / no — if no, the skills skip every commit step]
- **Remote is private:** [`yes` asserts that the git remote is private, or that there is none.
  Foundry records this assertion and never verifies it — it cannot see a remote's actual visibility.
  Delete this line if unsure; the checks will warn, which is the safe direction.]
- **Review window:** [how long a `procedure` or `system` page may go unreviewed before validation
  warns. Default 12 months. Delete this line to take the default.]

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
- `Brain schema` records which kernel conventions this brain follows. It versions the brain, not
  the plugin. `validate-brain` reports when it falls behind; `upgrade-brain` is the only thing that
  changes it.
- `Proposals` is off unless the line says `on`. With it off, the brain is a knowledge base and
  nothing writes to `proposals/`. `consult-brain` offers to turn it on the first time it is run.
- `Register` and `Who reviews it` are optional and independently deletable. A brain with neither
  still works; the skills say once, in their report, that no reviewer is declared.
- Page kinds are assigned by the digest, not declared here. Every page the digest writes declares a
  `kind:`; a page carrying none is still *read* as a `topic`, so a brain written before kinds
  existed keeps working — but `validate-brain` reports it rather than passing over it in silence.
- `also-called:` on a page lists the other names that thing goes by, and is what the digest searches
  before creating a near-duplicate page. `lives-in:` on an entity or thing, and `reads-from:` /
  `submits-into:` on a procedure, name the external system that owns the record. All four are filled
  by the digest as it curates — never declared here, and never backfilled by guessing.
- `handling-policy: restricted` on a page means **personal, not secret**. It is committed to
  repository history like any other page; Foundry excludes it from cross-brain absorption, from
  consultation, and from queries not plainly about its subject. **It is a usage boundary, not a
  storage boundary** — Foundry controls how its skills use the page, while Git configuration, remote
  permissions, and device security control who can read it. Secrets are barred everywhere by rule 8
  and have no policy value. Material that must not enter version control at all goes to `raw/local/`,
  which no Git operation can recover.
- Rules of the brain's own, on top of the kernel, go in `<brain-root>/BRAIN-RULES.md`, written from
  the plugin's `templates/BRAIN-RULES.md` — not in this block. A brain set up before that file
  existed may keep a "Local rules on top of the kernel" section here; the procedures still read it.
- Do **not** restate kernel rules here — the plugin already carries them, and a stale copy is
  worse than no copy.
- `raw/local/` should be gitignored in a version-controlled brain. Add `raw/local/` to the
  project's `.gitignore` (path relative to `<brain-root>`).
