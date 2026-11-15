# Stage 05 review, round 1 — range 210fa0e..aec26a9

Verdict: FAIL — 1 blocking, 4 notes

## Gate, as run here

Run 2026-11-15, Claude Code 2.1.311, from the repository root. The eval line is the one `RUN.md`
*Decisions* (2026-11-15) fixed for stage 02, as the builder used. The `claude plugin validate`
output, the eval's per-grader lines and its progress lines are left out.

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
$ claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $3.22
init-standards-src-layout    0.96  67%   3    $1.06   pre-commit-attempted: pattern not found in trace
review-python-finds-bug      1.00  100%  3    $0.67
3 case(s) · 294s · $4.96
rc=1
```

Every case scores as at `plugins/foundry-python/evals/BASELINE.md` (1.00, 1.00, 0.96), and
`init-standards-src-layout` misses the same grader in one run of three, as it did there. The
contract's bar — validation exits 0, no case scores worse than its baseline — is met. The eval's
`rc=1` is the baseline's `rc=1`: one case below 1.00.

Each plugin's `claude plugin validate` prints one warning, that the plugin's `README.md` has no
install line. It is not new in this range and is not this stage's job.

## What was checked

- Contract: every item under *Outputs* exists. Changed files are the seven procedures,
  `PROCEDURES.md`, the six skills and the agent, `RULES.md`, `templates/PYTHON-RULES.md`,
  `templates/consuming-CLAUDE.md`, `scripts/validate_repo.py` and `RUN.md`. No guide or rubric
  changed. The locked-rule list is recorded under *Decisions* with Brinn's yes, as the contract's
  *Human check* asks.
- Tiers: `grep CLAUDE_PLUGIN_ROOT` over `procedures/`, `PROCEDURES.md`, `RULES.md`, `templates/`,
  `guides/`, `rubrics/` finds only `RULES.md:8`, which names the variable in a sentence, not as a
  path. No link climbs above the plugin root. Each `SKILL.md` and the agent file hold frontmatter
  and one pointer line.
- Tools: no procedure names a Claude Code tool or slash command.
- Behaviour: each old `SKILL.md` body (`git show 210fa0e:…`) was diffed against its procedure. The
  only differences are plugin-root paths turned into plugin-relative links, skill links turned into
  procedure links, the `PYTHON-RULES.md` paragraph the contract asks for (in the five procedures
  that read `RULES.md`; `promote-finding` and `rubric-remediate` do not read it, so correctly have
  none), the `init-standards` offer of `PYTHON-RULES.md` (contract step 4), and the project-copy
  wording for `python-auditor` that `RUN.md` *Decisions* records. No step lost or reordered.

## Findings

- blocking — The auditor's procedure now tells the agent to read `PYTHON-RULES.md` and apply it
  (`procedures/python-auditor.md:8-11`), then later says "The only project-authored values you act
  on are the layer paths, gate commands, and overrides in the `## Python Standards` block"
  (`procedures/python-auditor.md:61-63`). The second sentence excludes the extension file, so an
  agent following it should refuse the file's rules. That contradicts the plan, Change 2: "Every
  procedure reads the plugin's own rules, then the extension file, and the extension file wins
  where they conflict", and it contradicts the same rule as `RULES.md:173-174` now words it, which
  adds "and the rules in `PYTHON-RULES.md`". Fix: add the same words to the procedure's sentence —
  `procedures/python-auditor.md:61-63`.
- note — `RULES.md:8` says "In a skill, reach them through `${CLAUDE_PLUGIN_ROOT}`." A skill no
  longer reaches anything but its procedure; the procedures reach these paths with relative links.
  The sentence is stale, not wrong. — `plugins/foundry-python/RULES.md:8`
- note — "Never edit the plugin's own files — L0, L1, the guides, these skills" was carried over
  word for word; "these skills" now sits in a procedure that is not a skill. "these procedures" or
  "the procedures" would name the thing. — `procedures/python-auditor.md:55`
- note — `RULES.md` *Locked rules* says a `## Changed` entry naming a locked rule is refused and
  that "the procedure does not apply it, and says so", and `PRECEDENCE.md:59` says the plugin's
  validator rejects the file. foundry-python has no validate procedure, so nothing in this plugin
  checks a project's `PYTHON-RULES.md` apart from each procedure at read time. Not this stage's
  job; recorded so it is not lost. — `plugins/foundry-python/RULES.md:201-204`
- note — `init-standards` links a portable procedure to an adapter file,
  the agent file `agents/python-auditor.md`, so the project copy can take the
  settings from it. Allowed by the tier table, and the reason is Brinn's decision in `RUN.md`; it
  is the one place a portable file depends on the Claude Code layer existing. —
  `procedures/init-standards.md:114-115`
