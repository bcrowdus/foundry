# Initialize a Brain

Create the folders and configuration a new brain needs, so the only per-project setup is running
this once. Read [RULES.md](../RULES.md) first — rule 12
(structure earns its existence) and rule 13 (never `git init` on the human's behalf) both bind
here.

This skill only creates things. It never digests, never writes to `wiki/`, and never touches a
project other than this one.

Then read `<brain-root>/BRAIN-RULES.md` where it exists: the brain's own rules, added to the
kernel's. Where it changes a rule, it wins, unless that rule is locked; a `## Changed` entry
naming a locked rule is not applied, and the report says so (*Locked rules* in
[RULES.md](../RULES.md)).

1. **Refuse to re-initialize.** If a brain already exists at the target root — any of `raw/`,
   `wiki/`, or `archive/` present, or a `<brain-root>` already declared in `CLAUDE.md` — stop.
   Report what is already there and what is missing, and offer to fill only the gaps. An existing
   declaration missing `Register`, `Who reviews it`, or `Brain schema` is **not** this skill's job:
   name `upgrade-brain` and stop. That skill owns migrating a brain that already exists; this one
   owns creating a new one. Never overwrite an existing brain's configuration.
2. **Resolve `<brain-root>`.** Infer it and say why, rather than opening with a question: a repo
   that is primarily source code puts its brain in `brain/`; a repo that exists to *be* a brain
   uses the root, `.`. Ask only when the project is genuinely ambiguous, and ask once.
3. **Create `raw/`, `wiki/`, and `archive/`** under that root. Do not create `projects/` — rule 12
   keeps it optional until content actually piles up. Do not create `raw/local/` either; the
   capture skills create it when there is something sensitive to put in it. Do not create
   `proposals/`: it appears on the first proposal, and only where the project declares
   `Proposals: on` (rule 25). Do not create `logs/` either — the digest creates it on the first
   page curated as a `log` (rules 12 and 33).

   **Write an empty `.gitkeep` in each of the three**, where the project is inside a git working
   tree. Git stores no empty directory, so without this a fresh clone carries the `CLAUDE.md`
   declaration but not the structure it declares — the brain then looks configured and is not.
   Step 6 replaces the placeholder with a README where the register calls for one; a `.gitkeep`
   beside a real file is harmless and costs nothing to leave.
4. **Add `raw/local/` to `.gitignore`** where the project is inside a git working tree, with the
   path written relative to the repository root (so `brain/raw/local/` for a subfolder brain).
   Append to an existing `.gitignore` rather than replacing it. Where the project is not
   version-controlled, skip this and say so — a brain outside git is fully supported.
5. **Write the `CLAUDE.md` block** from
   [templates/consuming-CLAUDE.md](../templates/consuming-CLAUDE.md),
   with the bracketed values filled in from what you resolved. Merge into an existing `CLAUDE.md`
   — append the section, never rewrite the file. Do not copy kernel rules into it; a stale copy is
   worse than no copy. Infer **Register** from the project (a source-code repo read by its
   developers is technical; a repo that exists to hold one person's business knowledge is plain
   language) and say why. Ask only where it is genuinely ambiguous, and ask for register and
   reviewer together in a single question. Where the human names no reviewer, delete the line
   rather than writing "the team". Write `Brain schema:` with the current number from
   [RULES.md](../RULES.md) — a brain born at the
   current schema should say so.
6. **Where the declared register is plain language for a non-technical reader, write a
   one-paragraph `README.md` in `raw/` and `wiki/`** saying what the folder is for in that register
   — `raw/` is where anything gets dropped and nothing is organized; `wiki/` is the tidied version
   the digest writes. Skip this entirely for a technical register: a developer does not need it,
   and an unread README is one more file to keep true.
7. **Do not `git init`, and do not commit.** If the project is already a repository, leave the new
   files unstaged for the human to review.
8. **Print the registry line.** Where this brain belongs to a project that a global brain indexes,
   output the row to paste into that global brain's `### Project registry` — project name, path,
   brain root, and `yes`. A project brain that is never registered is one `absorb-projects` cannot
   find, so this step is what connects the new brain to the rest.
9. **Report** the brain root chosen and the reasoning, folders created, whether the gitignore step
   ran or was skipped, where the `CLAUDE.md` block landed, and the registry line. Then say what
   comes next: capture with `brain-dump` or `interview-brain`, fold in with `digest-brain`.
   Last, offer `<brain-root>/BRAIN-RULES.md` for rules of the brain's own: say that it holds rules
   added to the kernel's, and offer to write it from
   [templates/BRAIN-RULES.md](../templates/BRAIN-RULES.md). Write it only on a yes, with only the
   rules the human gives; never invent one.
