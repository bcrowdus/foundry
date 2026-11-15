# Stage 04 review, round 1 — range 80a4f75..582b38d

Verdict: PASS — 0 blocking, 6 notes

## Gate, as run here

Run 2026-11-15, from the repository root, Claude Code 2.1.311.

```text
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
```

Each `claude plugin validate` printed "✔ Validation passed", plus the same advice lines as earlier
stages (no README install line, no plugin icon). Neither changes the verdict.

**The eval line.** The contract's bare `claude plugin eval plugins/foundry-brain` was started here
and stopped after its first case, because its own warnings show it cannot score as the baseline
did: with no `--allow-tools` grant it reports `brain-dump-private-note: not granted (missing
--allow-tools grant, or a malformed entry): Write, Edit, Bash` and scores the case 0.67 in all
three runs, with `dated-file-in-raw` and `words-kept` failing because no file can be written. Nine
of `init-brain-source-repo`'s graders print "cannot pass with the granted tools". The line Brinn
decided for stage 02 (`RUN.md`, *Decisions*, 2026-11-15) adds those grants:

```text
$ claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Brinn ran that line in this session's terminal on 2026-11-15 (the permission mode had refused it
when the reviewer tried; it ran under his own hand). The summary table, with every grader of every
run passing:

```text
CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.41
init-brain-source-repo        1.00  100%  3    $0.78
query-brain-current-position  1.00  100%  3    $0.47
3 case(s) · 53s · $1.67
Report: plugins/foundry-brain/evals/results/2026-11-15T14-33-38-114Z/report.html
```

The run printed no exit code (it was typed without `; echo rc=$?`); every case passed and no error
was printed. The baseline (`plugins/foundry-brain/evals/BASELINE.md`) scored each case 1.00 over 3
runs, so no case scores worse. The builder's own result folder,
`evals/results/2026-11-15T14-18-47-225Z/aggregate-result.json`, agrees: `partial: false`,
`casesPassed: 3`, `overallScore: 1`.

## What was checked

- **Contract.** Every *Outputs* item exists: `procedures/` with 10 files, `PROCEDURES.md`, 10
  pointer skills, `RULES.md` with *The project's file* and *Locked rules*,
  `templates/BRAIN-RULES.md`, the `validate_repo.py` change, and the stage 04 row in `RUN.md`. No
  migration, by the decision at `RUN.md` *Decisions* (schema stays 5). Both human checks the
  contract asks for are recorded as Brinn's decisions in `RUN.md`.
- **Tiers.** No `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PROJECT_DIR}` or `$ARGUMENTS` survives in any
  file under `procedures/`, `templates/`, `prompts/`, `PROCEDURES.md` or `RULES.md` (searched). No
  link climbs above the plugin root. Each `SKILL.md` is frontmatter plus one pointer line, matching
  the form stage 03 used.
- **Procedures name actions.** Every `Read`/`Write` hit in the procedures is the English verb, not
  a tool. The two tool names the old skills carried (`Bash`, `Grep`/`Glob` in `query-brain` and
  `consult-brain`) became "from the shell" and "a dedicated search tool".
- **Behaviour kept.** Each old `SKILL.md` body (`git show 80a4f75:...`, frontmatter stripped) was
  diffed against its procedure. In every one of the 10, the only changes are: plugin-root paths
  made plugin-relative, the three substitutions above, the BRAIN-RULES.md paragraph the contract
  adds, `init-brain` step 9's offer of the file, and `validate-brain`'s new step 20 with its
  repair-table row. No step lost or reordered; `validate-brain`'s old step 20 became step 21 and
  nothing refers to it by number.
- **Locked rules and template.** Rules 1, 7, 8, 14 and 29 exist and say what the table claims
  (`RULES.md:16,61,65,91,221`). The template's example "Replaces rule 11, kebab-case filenames
  only" matches rule 11 (`RULES.md:74`). `RULES.md` has 37 numbered rules, so "after rule 37" is
  right.

## Findings

- note — `scaffolding` is on the plain-word table (`shared/plain-language.md:37`) and sits in a
  moved sentence: "it adds declarations and scaffolding". The contract asked for word-for-word
  moves, so it is not this stage's fault; it belongs under *Found along the way* for a later stage —
  `plugins/foundry-brain/procedures/upgrade-brain.md:5`
- note — `init-brain` now reads `<brain-root>/BRAIN-RULES.md` before the brain exists (the file
  cannot exist yet when the procedure refuses to re-initialize). Harmless, and literally what
  contract step 5 asks, but a reader may stop on it. A sentence saying the file is not expected here
  would do — `plugins/foundry-brain/procedures/init-brain.md:12-15`
- note — "Do not assume a dedicated search tool: Claude Code 2.1.224 has none" names a Claude Code
  version in a portable file and reads oddly after the edit (the old text said "has neither",
  naming the two tools). Leave or reword; a preference — `plugins/foundry-brain/procedures/query-brain.md:84`
- note — `validate_repo.py` changes go past contract step 7 ("add foundry-brain to the converted
  list"): `check_commit_scope` now scans every plugin's `procedures/`, and `check_brain_invariants`
  reads procedures instead of skills. `RUN.md` *Found along the way* says stage 01 and 03 notes asked
  for it, and the brain invariants had to move or the check would read empty pointer files, so it is
  reasoned, not shown as a fault — `scripts/validate_repo.py:571-572,689-701,781`
- note — the contract's *Gate* still lists the bare eval line, which cannot pass (shown above). The
  gate text was decided for stage 02 but `stages/04_brain/CONTEXT.md` and the stages after it still
  carry the bare line, so each reviewer must rediscover this — `docs/reorganization-run/stages/04_brain/CONTEXT.md:46`
- note — `templates/consuming-CLAUDE.md` says a brain set up before `BRAIN-RULES.md` "may keep a
  'Local rules on top of the kernel' section here; the procedures still read it", but no procedure
  names that section; they read `CLAUDE.md` as a whole, which is what makes the claim true. Fine as
  it stands — `plugins/foundry-brain/templates/consuming-CLAUDE.md:74-76`
