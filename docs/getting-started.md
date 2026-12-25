# Getting Started

From nothing to a project running the SDLC flow. Assumes Claude Code v2.1 or later.

## 1. Install

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry-sdlc      # role agents and delivery flow
/plugin install foundry-python    # Python standards and rubrics
/plugin install foundry-brain     # knowledge capture
/plugin install foundry-productivity   # writing tools and session handoff
```

Confirm it loaded:

```bash
/plugin list
```

You should see the four plugins, with 31 skills between them — 10 brain, 6 Python, 10 SDLC, 4
productivity. If skills are missing, a plugin did not load — check `/doctor` rather than
continuing.

If you previously installed `brain-kernel` or `python-pattern-practices` separately, **uninstall
them first.** Both provide skills with the same names, and running them alongside Foundry gives you
two of everything under different namespaces.

## 2. Bootstrap a project

From inside the project:

```
/init-foundry
```

It reads the project first — looking for `pyproject.toml`, an existing `CLAUDE.md`, an existing
brain — then asks five things:

| Question | Options | Default |
|---|---|---|
| Roles | architect, developer, code-reviewer, qa, story-editor | architect, developer, code-reviewer, qa |
| Stack | python, generic | python if it finds `pyproject.toml` |
| Brain | yes, no | — |
| Project context | free text: domain, constraints, testing approach | — |
| Default agent model | opus, inherit, sonnet, or decide per agent | — |

Project context is worth answering properly. It is written into every generated agent, and it is
what makes them give advice about *your* system rather than generic advice.

Then it acts:

```
.claude/agents/architect.md          written
.claude/agents/developer.md          written
.claude/agents/code-reviewer.md      written
.claude/agents/qa.md                 written
CLAUDE.md                            Foundry configuration block merged
```

Plus `init-standards` output if you chose Python, and `init-brain` output if you chose a brain.

Nothing else is copied into your project. SDLC documentation stays in the plugin.

## 3. Look at what it generated

Open `.claude/agents/architect.md`. Two things in the frontmatter are deliberate:

```yaml
skills:
  - foundry-sdlc:architect
disallowedTools: Skill
```

The role skill is loaded into the agent at startup, and the `Skill` tool is denied so the agent
stays inside its role instead of reaching for others. It keeps `Read` and `Bash` — and `Edit` or
`Write` where the role writes — so it can read anything and search with ordinary commands; it just
cannot invoke skills. If a role needs a second skill, it is preloaded alongside the first rather
than fetched.

The role skill itself is one line pointing at a procedure in the plugin's `procedures/` folder;
the agent reads that file for its steps. Every plugin keeps its steps this way, and lists them in
its `PROCEDURES.md`, so another agent tool can follow the same steps.

`Grep` and `Glob` are deliberately absent: Claude Code 2.1.224 exposes neither as an agent tool, and
declaring one is a validation failure here (`scripts/validate_repo.py` checks for it).

Edit these files freely. They are yours; regenerating overwrites them, and `create-agent` asks
first.

## 4. Run the flow

Stages: **backlog → architecture → development → code review → QA → complete.**

Skills take a plain argument string. There are no `--flags`.

```
/story-editor ITEM-123          polish the Story so a stakeholder can read it
/architect ITEM-123             investigate, then produce the packet
/developer ITEM-123             build only what the packet describes
/code-reviewer ITEM-123         does the change deliver its packet?
/qa ITEM-123                    do the acceptance criteria have evidence?
```

Or hand a stage to its agent, which is the better move for anything substantial — the agent carries
your project context and its role skill.

### What each stage will not do

This is where most of the value is. Each role stops rather than guessing:

- **architect** does not invent product behavior to complete a packet. It raises a decision request.
- **developer** does not expand scope or weaken a check to make it pass.
- **code-reviewer** does not block on a different-but-valid implementation. That is a suggestion.
- **qa** does not certify anything subjective — clarity, usefulness, trust. That is a Product Owner
  judgement, and it makes the item High-risk.

## 5. Python projects

If you chose the Python stack, three more skills apply:

```
/rubric-audit src/              Pass/Fail against L0-L3
/review-python src/             advisory, with before/after suggestions
/rubric-remediate               fix what the audit failed
```

`rubric-audit` gates. `review-python` suggests. They are not interchangeable, and `code-reviewer`
calls neither — it asks the separate question of whether the change matches its packet.

## 6. Capturing decisions

With a brain set up:

```
/brain-dump we chose X over Y because Z
/digest-brain
```

`brain-dump` files raw material immediately. `digest-brain` folds it into the wiki, tracks drift
in an `## Evolution` section, and archives what it processed. It is deliberately not
model-invocable — it moves and commits files, so you run it when you mean to.

To read it back:

```
/query-brain what did we decide about auth token expiry
```

`query-brain` applies rule 19 of `foundry-brain`'s `RULES.md` so the answer is trustworthy: the wiki is current,
an `## Evolution` section is history and is never quoted as current, `raw/` is provenance rather
than an answer, and a claim marked *unverified* or *confirm* keeps that marking. Where the brain
has no answer it says so instead of synthesising one.

## 7. Writing and session handoff

With `foundry-productivity` installed:

```
/init-writing                   declare who reads your text, and add WRITING-RULES.md if wanted
/in-laymans-terms <text>        put a text in plain words
/write-for-reader <topic>       draft for a reader outside the conversation, then a cold check
/session-handoff                write what is in flight to a file before /clear
/session-handoff-resume         after /clear, load this session's handoff
```

Nothing loads on `/clear` by itself: run `/session-handoff-resume` in the session. `story-editor` reads the
same `WRITING-RULES.md` when the project has one.

## 8. Your own rules

To add to a plugin's rules, or replace one, write the plugin's extension file in your project:
`BRAIN-RULES.md` in the brain root, or `PYTHON-RULES.md`, `SDLC-RULES.md` or `WRITING-RULES.md` at
the project root. Each plugin ships a template in its `templates/` folder. Put new rules under
`## Added` and replaced ones under `## Changed`, with the reason. A few rules in each plugin are
locked and cannot be replaced; they are listed under `## Locked rules` in that plugin's `RULES.md`.

## Troubleshooting

**Skills do not appear.** The plugin did not load. Run `/plugin list`, then `/doctor`. A partially
loading plugin usually means a malformed `SKILL.md` frontmatter block.

**Two of every skill.** You still have `brain-kernel` or `python-pattern-practices` installed
alongside Foundry. Uninstall them.

**An agent says it cannot use a skill.** Working as designed — role agents have `Skill` denied.
If that role genuinely needs the skill, add it to the agent's `skills:` list so it is preloaded.

**Python standards missing from an agent.** It was generated with `stack: generic`. Regenerate:
`/create-agent architect python`.

**Something is off and you cannot see what.** Run `/foundry-doctor`. It is read-only and checks
six areas — declarations, generated agents, gate, brain, tracker, audit scopes — reporting each
finding with a recommendation and the reason. It never repairs; it names the skill that owns the fix.

**Rules seem wrong or absent.** Check precedence: the project's `CLAUDE.md` and extension file beat
a plugin's `RULES.md`, which beats `PRECEDENCE.md`, except that a locked rule cannot be replaced. A
project-level override may be doing exactly what you asked.

## Next

- [PRECEDENCE.md](../shared/PRECEDENCE.md) — precedence, extension files, and the boundaries between plugins
- [FOUNDRY.md](../FOUNDRY.md) — why the pieces are arranged this way
- [foundry-sdlc's RULES.md](../plugins/foundry-sdlc/RULES.md) — roles, work-item contract, High-risk handling
