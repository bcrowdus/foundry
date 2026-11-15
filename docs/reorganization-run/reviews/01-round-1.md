# Stage 01 review, round 1 — range 7cc77b4..a1020e1

Verdict: FAIL — 1 blocking, 4 notes

Reviewed by `foundry-reviewer`, 2026-11-15, in a fresh context. Read: `reviewer.md`,
`reorganization-run/AGENTS.md`, `stages/01_foundation/CONTEXT.md`, `docs/foundry-reorganization.md`,
the repository `AGENTS.md`, `plain-language.md`, `git log` and `git diff 7cc77b4..a1020e1`, and the
three `RULES.md` files the locked-rules check runs against. Did not read the builder's conversation.

## The contract

Every item under *Outputs* exists: `AGENTS.md`, `shared/PRECEDENCE.md` and its three copies,
`scripts/validate_repo.py`, and stage 01's row in `RUN.md`. The stage touched only those files plus
the plan files step 0 told it to commit (`51ec49d`). Nothing outside the one job.

Steps 1 to 6 are all present in the diff:

- Step 1: `AGENTS.md:40` adds `procedures/` and `PROCEDURES.md` to the portable tier;
  `AGENTS.md:46-56` add the adapter-file rule and the action-not-tool rule; `AGENTS.md:17-21` the
  shared-copy rule.
- Step 2: `shared/PRECEDENCE.md:27-65` adds the extension file (name, location table, `## Added`
  and `## Changed`, local rule numbering, locked rules, project copy of a template);
  `PRECEDENCE.md:184` dates the change and quotes the old text ("Always wins"). The plugin list is
  unchanged, as the contract asked.
- Step 3: `validate_repo.py:42-45` `SHARED_COPIES` table, used at `validate_repo.py:838-854`.
- Step 4: `validate_repo.py:871-897` `check_adapters`, `CONVERTED_PLUGINS` empty at line 50.
- Step 5: `validate_repo.py:912-950` `check_locked_rules`; the *On stop* decision (table vs marker)
  is recorded in `RUN.md` *Decisions* with Brinn's choice.
- Step 6: the gate's byte-identical check passes for all three copies.

## Gate, as run here

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
```

(`claude plugin validate` printed advice and an ICON_MISSING warning for each plugin; none change
the verdict and all pre-date this stage.)

The contract's gate also requires each new check to be broken on purpose and shown failing. The
builder did not paste these; I ran them. Every file was restored afterwards and `git status` shows
only the pre-existing uncommitted `RUN.md` change.

```
# step 3: shared copies
$ printf '\n' >> plugins/foundry-brain/PRECEDENCE.md; python3 scripts/validate_repo.py
  • plugins/foundry-brain/PRECEDENCE.md: differs from shared/PRECEDENCE.md — edit the source and re-copy, never the copy
rc=1
$ mv plugins/foundry-sdlc/PRECEDENCE.md /tmp/; python3 scripts/validate_repo.py
  • plugins/foundry-sdlc/PRECEDENCE.md: missing — copy it from shared/PRECEDENCE.md
  (plus 5 pre-existing link and ${CLAUDE_PLUGIN_ROOT} checks that also catch the missing file)
rc=1

# step 4: adapters — CONVERTED_PLUGINS set to ("foundry-python",) in a scratch edit
$ python3 scripts/validate_repo.py
  • plugins/foundry-python/PROCEDURES.md: missing — a converted plugin lists its procedures
  • plugins/foundry-python/skills/architect-feature/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `procedures/<name>.md` exactly." (AGENTS.md, procedures)
  (… one row per skill, and agents/python-auditor.md: 47 lines)
rc=1
# a scratch skills/zz-test/SKILL.md pointing at procedures/nope.md, no such file:
  • plugins/foundry-python/skills/zz-test/SKILL.md: points at procedures/nope.md, which does not exist
rc=1
# with procedures/nope.md created: no adapter failure for zz-test
rc=0

# step 5: locked rules — table appended to plugins/foundry-python/RULES.md
$ # rows: | 1 | `No Such Rule` | test |  | 2 | 99 | test |  | 3 | Non-Negotiable Rules | |
  • plugins/foundry-python/RULES.md: '## Locked rules' names 'No Such Rule', which is not a rule in this file
  • plugins/foundry-python/RULES.md: '## Locked rules' names '99', which is not a rule in this file
  • plugins/foundry-python/RULES.md: locked rule 'Non-Negotiable Rules' gives no reason it is locked
rc=1
$ # valid rows: python | 1 | Non-Negotiable Rules | safety |; brain | 1 | 8 | secrets |
rc=0
$ # '## Locked rules' appended to brain RULES.md a second time
  • plugins/foundry-brain/RULES.md: '## Locked rules' appears 2 times — locked rules are listed in one place
rc=1

$ git status --short
 M docs/reorganization-run/RUN.md
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
```

All three checks fail when they should and pass when they should.

## Tiers, procedures, behaviour, plain language

- No `${CLAUDE_PLUGIN_ROOT}` path was added to a portable file; the only new occurrence is in
  `validate_repo.py:859` as a pattern, and in `AGENTS.md`, which is repository-level.
- No path or link reaches another plugin.
- No skill moved its steps in this stage, so there is no old-to-new comparison to make.
- None of the words `plain-language.md` rules out appear in the added lines (grep over the diff for
  prose, copy, boilerplate, scaffolding, cadence, narrative, terse, verbose and the formal-word
  table: no hits). The word "copy" appears only as a noun meaning a duplicate file, which is its
  ordinary sense.

## Findings

- **blocking** — `RUN.md`'s stage 01 gate cell is a summary, not pasted evidence, and holds none of
  the break-and-restore runs the contract requires. The contract's *Gate* says "break a file on
  purpose, show the check fail, then restore the file. Paste each run", and the run rules say "A
  gate result is a command and its exit code, pasted, never a summary of it." The committed row
  reads: `| 01 | foundation | 51ec49d..(this row's commit) | PASS: validate_repo.py rc=0; claude
  plugin validate --strict rc=0 for ., brain, python, sdlc | | |` — `git show
  a1020e1:docs/reorganization-run/RUN.md`, line 10. The checks themselves are sound (proven above);
  what is missing is the record. Fix: paste the gate commands with exit codes and the three
  break-and-prove runs into `RUN.md` (the row may point at a block below the table), and replace
  the `(this row's commit)` placeholder, which the uncommitted working-tree edit already does.

- **note** — The adapter check's failure message under-states what it accepts. `POINTER_RE` at
  `scripts/validate_repo.py:859` accepts both `Follow \`procedures/<name>.md\` exactly.` and the
  `${CLAUDE_PLUGIN_ROOT}/procedures/` form, but the message at `validate_repo.py:892` names only
  the first. A skill author who needs the variable form (the comment at line 857 says a skill
  usually does) will be told their only valid line is the one that cannot reach the file.

- **note** — Any heading in a `RULES.md` passes as a rule name. `TITLE_RE` at
  `scripts/validate_repo.py:907` collects every `#` heading, so a locked-rules row naming
  `Precedence` or `Guide Index` (section headings in `plugins/foundry-python/RULES.md:11,82`) would
  pass the check at line 948 although neither is a rule. Not shown failing anything today; worth
  tightening when stage 04 writes the first real table.

- **note** — `shared/PRECEDENCE.md:59` says "the plugin's validator rejects the file", but no
  plugin validator reads an extension file yet; stages 04 to 06 build that. Until then this is
  stated in words only. The plan says the same thing, so this matches the plan; recorded so a reader
  of `PRECEDENCE.md` in the meantime is not misled.

- **note** — `AGENTS.md:54` is 151 characters wide. The rest of the file wraps near 100, and the
  neighbouring lines of the same bullet do too. Style only.
