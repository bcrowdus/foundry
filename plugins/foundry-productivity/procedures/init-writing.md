# init-writing — set a project up to use the writing rules

Declare the writing rules in the project's `CLAUDE.md`, so the glossary and the project's
writing rules can be found. If the person wants them, also write the project's `WRITING-RULES.md` and a
`GLOSSARY.md` from this plugin's templates.

Read [RULES.md](../RULES.md), then the project's writing rules file where there is one: the file the
`## Writing` block in its `CLAUDE.md` names, or `WRITING-RULES.md` at the project root. Where the two
disagree, the project's file wins, except over a locked rule. Do not apply a `## Changed` entry that
names a locked rule, and tell the person.

## Inputs

- The project root: the current working directory.
- What the person said when asking: who reads the project's text, what that reader already
  knows, and whether to write `WRITING-RULES.md` and `GLOSSARY.md`.

## Steps

1. **Read the project's `CLAUDE.md`.** If it already has a `## Writing` block, report what it
   declares and change only what the person asks for. If there is no `CLAUDE.md`, this procedure
   creates one.
2. **Ask only what is missing.** Take each answer from what the person already said. Ask for the
   rest, one question at a time:
   - Who reads the project's text (for example "the person who approves a change"),
     and what do they already know?
   - Should the project have its own `WRITING-RULES.md`?
   - Should it have a `GLOSSARY.md`?
3. **Write the `## Writing` block** at the end of `CLAUDE.md`, naming only the files that exist or
   that this run writes:

   ```markdown
   ## Writing

   - **Writing rules:** `WRITING-RULES.md`
   - **Glossary:** `GLOSSARY.md`
   ```

   Where the person wants no `WRITING-RULES.md`, the first line reads
   `- **Writing rules:** none`. Leave out the glossary
   line where there is no glossary.
4. **If wanted, write `WRITING-RULES.md`** at the project root from
   [templates/WRITING-RULES.md](../templates/WRITING-RULES.md). Fill local rule 1 with the reader
   the person described, in their words. Leave `## Changed` empty: a project changes a plugin rule
   only by its own decision, with the reason, never by default.
5. **If wanted, write `GLOSSARY.md`** at the project root from
   [templates/GLOSSARY.md](../templates/GLOSSARY.md). Add only terms the person gave, each with one
   plain meaning, in the template's layout: the term on its own line, the meaning below. Invent none (rule 1 of [RULES.md](../RULES.md)).
6. **Report** each file written or changed, and the block as written.

Do not run `git init`, and do not commit. The person commits the files when they choose.
