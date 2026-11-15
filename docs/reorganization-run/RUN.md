# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-reorganization`.

## Stages

| # | Stage | Commits (first..last) | Gate | Review | Approved |
|---|---|---|---|---|---|
| 01 | foundation | 51ec49d..eabf579 (this row recorded in the commit after) | PASS, every exit code 0; each new check shown failing and restored. Pasted under *Gate evidence*, stage 01 | 2 rounds: round 1 FAIL (1 blocking, 4 notes), round 2 PASS — `reviews/01-round-2.md` | 2026-11-15 |
| 02 | baseline | 7730365 (this row recorded in the commit after) | Validation PASS, every exit code 0. Evals: every case ran; brain rc=0, python rc=1, sdlc rc=1, because 3 cases score 2 runs in 3 (recording, not passing, is the gate). Pasted under *Gate evidence*, stage 02 | 1 round: round 1 PASS (0 blocking, 5 notes, not acted on) — `reviews/02-round-1.md` | 2026-11-15 |
| 03 | productivity | | | | |
| 04 | brain | | | | |
| 05 | python | | | | |
| 06 | sdlc | | | | |
| 07 | release | | | | |

*Gate*: PASS or FAIL, with the commands' exit codes. *Review*: rounds run and the last verdict, with
the review file. *Approved*: the date of Brinn's yes.

## Decisions

Each decision: the date, what was decided, who decided, and why.

- 2026-11-15 — Plugin for the new SDLC flow is named `foundry-flow`; `foundry-sdlc` stays as a
  second option, not retired. (Brinn)
- 2026-11-15 — A new plugin, `foundry-productivity`; `plain-language.md` moves to it. (Brinn)
- 2026-11-15 — Extension files are named `<NAME>-RULES.md`; some rules are locked against
  replacement. (Brinn)
- 2026-11-15 — Every plugin moves its procedures out of the skills in this run, not later. (Brinn)
- 2026-11-15 — The builder commits each stage before review without asking each time, for this run
  only; it pushes only after Brinn's yes. (Brinn)
- 2026-11-15 — The run stays on the branch the plan was written on, renamed
  `feature/foundry-reorganization`; no separate pull request for the plan. (Brinn)
- 2026-11-15 — At most three review rounds per stage, then Brinn decides. (Brinn)
- 2026-11-15 — Locked rules are listed in one place: a `## Locked rules` section in each plugin's
  `RULES.md`, a table naming each rule by its number or heading and why it is locked. Chosen over
  a `**Locked.**` marker on each rule because the three rulesets are laid out differently, so a
  table needs one check where a marker needs three. (Brinn)
- 2026-11-15 — A locked rule holds against the project's `CLAUDE.md` too, not only against an
  extension file; otherwise a project could switch one off by writing the change into `CLAUDE.md`.
  (Brinn)
- 2026-11-15 — The branch was renamed `feature/foundry-reorganization` by Brinn, after the
  builder's rename was blocked by the permission check. (Brinn)
- 2026-11-15 — Stage 02's eval gate line becomes
  `claude plugin eval plugins/$p --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish`,
  with 3 runs per case (the default); `BASELINE.md` is committed and `evals/results/` is
  gitignored. (Brinn) Why: the line as planned, with no flags, cannot run the cases. Measured on
  Claude Code 2.1.311 with probe cases in a scratch copy of foundry-brain:
  - A case that checks a file the skill writes cannot pass unless the tool is granted on the
    command line. Without it the run warned: "grader "wrote" cannot pass with the granted tools …
    grant it with --allow-tools". With `--allow-tools Write` it passed.
  - A case starts in an empty folder. Starting files come only from a case's `scaffold_script`,
    which runs only with `--scaffold`.
  - The first run in a plugin folder asks a trust question that a non-interactive run cannot
    answer; `--trust-plugin` answers it.
  - By default each case also runs without the plugin, which doubles the cost, and the report is
    published to claude.ai unless `--no-publish` is passed.

## Found along the way

Things outside a stage's job, for Brinn to decide on.

- 2026-11-15 (stage 01) — `check_brain_invariants` in `scripts/validate_repo.py` reads phrases
  from `skills/query-brain/SKILL.md` and `skills/digest-brain/SKILL.md` directly. When stage 04
  moves those steps into `procedures/`, the check must read the procedures instead, or it fails on
  every converted skill (seen in a scratch copy: "query-brain/SKILL.md: no longer states its
  read-only contract"). Stage 04's job, recorded here so it is not missed.
- 2026-11-15 (stage 02) — Three cases do not pass every run today. Each scored 1.00 in two runs
  of three and missed one grader in the third: `init-standards-src-layout` (one run never attempted
  the pre-commit copy), `story-editor-keeps-criteria` (one reply had no Story heading),
  `code-reviewer-packet-conformance` (one review did not call itself a self-check). The failing
  runs' files were not kept, so whether this is the skill varying or a grader too narrow is not
  proven. Each plugin's `evals/BASELINE.md` marks them *inconsistent today*. A later stage should
  read these as two-in-three, not as a drop when one run misses.
- 2026-11-15 (stage 02) — The eval harness blocks more than `docs/smoke-test-results.md`
  records. It refuses a Write of a dotfile at the project root (`.pre-commit-config.yaml`; "running
  in don't ask mode") and, by one skill's report, every `git` command. So `init-standards` cannot
  be shown copying its pre-commit file, and every "does not commit" grader passes whatever the
  skill tries.
- 2026-11-15 (stage 02) — `claude plugin eval` skips a case whose grader file fails to parse,
  prints one `✗` line, and exits 1. Nothing else says a case is missing. A `---` inside a grader's
  pattern does this: the parser takes it as the end of the header block. Count the cases in each
  summary when re-running.
- 2026-11-15 (stage 02) — Writing the cases cost about $34 in eval runs, over the $10–30 estimate
  in *Decisions*. Most of it went on three full re-runs after grader fixes. One run of all three
  suites now costs about $8.

## Gate evidence

Each stage's gate, pasted as run: the command, its output, its exit code.

### Stage 01 — run 2026-11-15, after review round 1

The breaks were made in the working tree, each restored from a backup before the next. The run
script lives outside the repository. In *one skill converted correctly*, `rc=1` comes from the other
five skills and the agent, still unconverted; the absence of a `review-python` line is the pass.
The final `git status` lists the round 1 fixes, uncommitted at the time of the run, and nothing the
breaks touched.

```text
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0

# Step 3, shared copies: add one line to a copy
✘ 1 problem(s):
  • plugins/foundry-python/PRECEDENCE.md: differs from shared/PRECEDENCE.md — edit the source and re-copy, never the copy
rc=1
# Step 3, shared copies: remove a copy (the other lines are older link checks catching the same file)
✘ 6 problem(s):
  • plugins/foundry-sdlc/RULES.md: broken relative link → PRECEDENCE.md
  • plugins/foundry-sdlc/RULES.md: broken relative link → PRECEDENCE.md
  • plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md: broken relative link → ../PRECEDENCE.md
  • plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md: broken relative link → ../PRECEDENCE.md
  • plugins/foundry-sdlc/skills/init-foundry/SKILL.md: ${CLAUDE_PLUGIN_ROOT}/PRECEDENCE.md does not exist in 'foundry-sdlc' — each plugin installs as an isolated copy of its own directory, so this resolves to nothing, and does so silently
  • plugins/foundry-sdlc/PRECEDENCE.md: missing — copy it from shared/PRECEDENCE.md
rc=1

# Step 4, adapters: CONVERTED_PLUGINS = ("foundry-python",), nothing moved
✘ 8 problem(s):
  • plugins/foundry-python/PROCEDURES.md: missing — a converted plugin lists its procedures
  • plugins/foundry-python/skills/architect-feature/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/init-standards/SKILL.md: holds 91 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/promote-finding/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/review-python/SKILL.md: holds 45 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/rubric-audit/SKILL.md: holds 124 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/rubric-remediate/SKILL.md: holds 48 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/agents/python-auditor.md: holds 47 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
rc=1
# Step 4: one skill converted correctly, with PROCEDURES.md and its procedure
rc=1
(no review-python line above: the converted skill passes)
# Step 4: the pointer names a procedure that does not exist
  • plugins/foundry-python/skills/review-python/SKILL.md: points at procedures/review-python.md, which does not exist
rc=1
# Step 4: a step left after the pointer
  • plugins/foundry-python/skills/review-python/SKILL.md: holds 2 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
rc=1

# Step 5, locked rules: a valid table in brain RULES.md (rule 1)
✔ repository structure checks passed
rc=0
# Step 5: a rule that does not exist, and a row with no reason
✘ 2 problem(s):
  • plugins/foundry-brain/RULES.md: '## Locked rules' names '999', which is not a rule in this file
  • plugins/foundry-brain/RULES.md: locked rule '2' gives no reason it is locked
rc=1
# Step 5: a heading that exists and one that does not, in python RULES.md
✘ 1 problem(s):
  • plugins/foundry-python/RULES.md: '## Locked rules' names 'Not A Heading', which is not a rule in this file
rc=1
# Step 5: the section written twice
✘ 1 problem(s):
  • plugins/foundry-python/RULES.md: '## Locked rules' appears 2 times — locked rules are listed in one place
rc=1

# Restored
$ git status --short
 M AGENTS.md
 M docs/reorganization-run/RUN.md
 M scripts/validate_repo.py
?? docs/reorganization-run/reviews/01-round-1.md
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
```

### Stage 02 — run 2026-11-15

Two runs, pasted as run, with the lines for each grader left out. The full output is in each
plugin's `evals/results/`, which git ignores. The first run is the whole gate. Its SDLC suite ran 2
cases of 3 because a grader file did not parse (the `✗` line). That grader and two others in the
SDLC suite were then fixed, and the second run re-ran the SDLC suite alone. The brain and Python
cases did not change after the first run, so their results there stand.

```text
2026-11-15 01:36 EST
2.1.311 (Claude Code)
$ python3 scripts/validate_repo.py; echo rc=$?
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ for p in foundry-brain foundry-python foundry-sdlc; do claude plugin eval plugins/$p --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo "$p rc=$?"; done
CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.36   
init-brain-source-repo        1.00  100%  3    $0.67   
query-brain-current-position  1.00  100%  3    $0.46   
3 case(s) · 55s · $1.49
foundry-brain rc=0
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $3.17   
init-standards-src-layout    0.96  67%   3    $1.13   pre-commit-attempted: pattern not found in trace
review-python-finds-bug      1.00  100%  3    $0.59   
3 case(s) · 286s · $4.89
foundry-python rc=1
✗ /Users/bcrowdus/source/repos/foundry/plugins/foundry-sdlc/evals/story-editor-keeps-criteria: no-jargon-in-story.md: invalid YAML frontmatter: YAML Parse error: Unexpected EOF
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  0.93  67%   3    $0.57   says-self-check: pattern not found in last_message
foundry-doctor-finds-defects      1.00  100%  3    $0.64   
2 case(s) · 64s · $1.21
foundry-sdlc rc=1
```

```text
2026-11-15 01:47 EST
$ claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo "foundry-sdlc rc=$?"
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  0.93  67%   3    $0.56   says-self-check: pattern not found in last_message
foundry-doctor-finds-defects      1.00  100%  3    $0.73   
story-editor-keeps-criteria       0.93  67%   3    $0.36   story-returned: pattern not found in last_message
3 case(s) · 80s · $1.66
foundry-sdlc rc=1
```
