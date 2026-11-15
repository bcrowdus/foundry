# init-feature-run — set a project up to use the feature flow

Give a project its `feature-run/` folder, declare it in the project's `CLAUDE.md`, and offer the
other pieces of the flow one at a time, in the order the playbook adopts them. Nothing past the
folder and its declaration is installed without the person's yes.

## Inputs

- The project root: the current working directory.
- What the person said when asking: which pieces they want, who holds each approving role, and the
  project's build, test and lint commands, if they gave them.
- From the framework: [templates/feature-run/CLAUDE.md](../templates/feature-run/CLAUDE.md) (the
  router), [templates/FLOW-RULES.md](../templates/FLOW-RULES.md), and
  [templates/verifying-your-work.md](../templates/verifying-your-work.md).
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`, if it has one.

## Steps

1. **Read the project's `CLAUDE.md`.** If it already has a `## Feature Flow` block, report what it
   declares and change only what the person asks for. If it says the project uses foundry-sdlc,
   stop: a project uses one of the two, never both. If there is no `CLAUDE.md`, this procedure
   creates one.
2. **Make the folder.** Create `feature-run/` with:
   - `CLAUDE.md`, copied from the router template unchanged;
   - `runs/`, empty but for a `.gitkeep` file, so git keeps the folder.

   Do not copy the stage contracts. They are read from the framework, so a framework update fixes
   them. If `feature-run/` already exists, write only what is missing, and list what was there.
3. **Write the `## Feature Flow` block** at the end of the project's `CLAUDE.md`, keeping every line
   already there:

   ```markdown
   ## Feature Flow

   - **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
   - **Project rules:** `feature-run/FLOW-RULES.md`
   ```

   Where the person wants no `FLOW-RULES.md`, the second line reads
   `- **Project rules:** none; foundry-flow's RULES.md applies as shipped`.
4. **Offer each other piece, in this order, asking one at a time.** Take each answer the person
   already gave; ask only for the rest.
   1. **`FLOW-RULES.md`**, the project's own rules: copy the template into `feature-run/` and fill
      local rule 1 with who holds each role (product owner, release manager, technical lead), in
      the person's words. Leave `## Changed` empty: a project replaces a framework rule only by its
      own decision.
   2. **The *Verifying your work* section** in the project's `CLAUDE.md`: copy the template's
      section to the end of the file, and fill in the build, test and lint commands. Take each from
      what the person said, or from the project's own files (a `package.json` script, a
      `pyproject.toml` or `Makefile` target); ask for any you cannot find, and write "none" where
      the project has no such check.
5. **Report** each file written or changed, the block as written, and each piece the person
   declined.

Do not run `git init`, and do not commit. The person commits the files when they choose.
