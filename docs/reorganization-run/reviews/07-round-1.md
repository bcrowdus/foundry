# Stage 07 review, round 1 — range d035aef..ba81927

Verdict: PASS — 0 blocking, 3 notes

## Gate, as run here

Run 2026-11-15 from the repository root, in the reviewer's own context. The eval line is the one
Brinn decided for stage 02, as `RUN.md` records.

```text
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict >/dev/null 2>&1; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.40
init-brain-source-repo        1.00  100%  3    $0.72
query-brain-current-position  1.00  100%  3    $0.57
3 case(s) · 57s · $1.69
rc=0
$ claude plugin eval plugins/foundry-productivity --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                         SCORE PASS% RUNS COST    NOTES
humanize-keeps-facts         1.00  100%  3    $0.84
init-writing-declares        1.00  100%  3    $0.47
session-handoff-writes-file  1.00  100%  3    $0.43
3 case(s) · 50s · $1.73
rc=0
$ claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $3.13
init-standards-src-layout    1.00  100%  3    $1.17
review-python-finds-bug      1.00  100%  3    $0.68
3 case(s) · 297s · $4.98
rc=0
$ claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  1.00  100%  3    $0.62
foundry-doctor-finds-defects      1.00  100%  3    $0.78
story-editor-keeps-criteria       1.00  100%  3    $0.77
3 case(s) · 84s · $2.17
rc=0
$ cd plugins/foundry-sdlc && python3 skills/create-agent/scripts/render_agent.py skills/create-agent/templates/code-reviewer-agent.md.jinja2 --json '{"role_name":"code-reviewer","role_display_name":"Code Reviewer","has_python_standards":true,"has_brain_integration":true,"project_context":"Test project","model":"opus"}' > <scratch>/code-reviewer.md; echo rc=$?
rc=0
$ grep -c '{%\|%}\|{{\|}}' <scratch>/code-reviewer.md; echo "markers-grep rc=$?"
0
markers-grep rc=1
```

Every command exited 0. Every eval case scored 1.00 in all three runs here, so no case is worse
than its baseline. The builder's run (`RUN.md`, *Gate evidence*, stage 07) had
`init-standards-src-layout` at 0.96 and `story-editor-keeps-criteria` at 0.93, each missing one
grader in one run of three, the same as their baselines; this run did not reproduce either miss.
The per-run progress lines are dropped from the paste above; the full log is in the reviewer's
scratch folder, which ships nowhere.

## What was checked, and held

- **The contract.** `shared/PRECEDENCE.md` lists the four plugins, adds the ownership boundary
  (*Writing tools and session handoff belong to foundry-productivity*), the `WRITING-RULES.md`
  row, the `## Writing` detection row and a dated change-log row; the four copies carry no links
  and `validate_repo.py` proves them identical. `FOUNDRY.md`, `README.md`,
  `docs/getting-started.md`, `docs/releasing.md` and the brain, python and sdlc `README.md`s
  describe four plugins, `procedures/`, the extension files and the shared copies. Versions are
  brain 5.0.0, python 3.0.0, sdlc 3.0.0, productivity 1.0.0 as the plan's open question 3 says;
  marketplace 3.0.0 and "four" per `RUN.md` *Decisions*. Each `BASELINE.md` has an *After the
  reorganization* section whose scores match the gate output. No procedure, rule or skill changed
  in the range (`git diff --stat`: 25 files, none under `procedures/`, `skills/`, or a `RULES.md`).
- **Claims against the tree.** Skill counts (10, 6, 10, 4 = 30); the four `templates/<NAME>-RULES.md`
  files; a `## Locked rules` table in every `RULES.md`, with the rules the READMEs name (brain 1,
  7, 8, 14, 29; python's three; sdlc's two); the productivity skill names in getting-started
  section 7; `hooks/session_handoff_hook.py`; the contents table in `PRECEDENCE.md` against each
  plugin's root; the `foundry-sdlc:<role>` prefix; the pointer line quoted in `FOUNDRY.md` against
  `plugins/foundry-sdlc/skills/architect/SKILL.md`. Every relative link in the 25 changed Markdown
  files resolves.
- **Tiers and tools.** No `${CLAUDE_PLUGIN_ROOT}/` path in any `procedures/` file; no link climbs
  out of a plugin. Not re-examined beyond that: the stage changed no adapter or procedure file.
- **Plain language.** None of the ruled-out words in the added lines.

## Findings

- note — The contract's *Outputs* include "The pull request" and "stage 07's row, with the pull
  request link"; neither exists yet (`gh pr list --head feature/foundry-reorganization --state all`
  returns nothing; `origin/feature/foundry-reorganization` is at d035aef). `RUN.md` *Decisions*
  records the builder's reading that the run's `AGENTS.md` (push only after Brinn's yes) governs,
  so the pull request comes after approval. That reading is sound, and pushing now would break the
  run's rule, so this does not block. But the run's rules say a decision the plan did not make is
  written "as a question with a recommendation" and put to Brinn, not chosen; the entry is written
  as a conclusion. Raised under *For Brinn* so he decides it explicitly. —
  `docs/reorganization-run/RUN.md:152-155`, `docs/reorganization-run/stages/07_release/CONTEXT.md:40-42`
- note — `FOUNDRY.md:252` still says "The plugin's agent loads as **`foundry:python-auditor`**",
  the single-plugin prefix from before 2.0.0; under per-plugin installs it loads as
  `foundry-python:python-auditor`. The stage corrected the same stale prefix two places in this
  file (`FOUNDRY.md:190-196`) and left this one. Outside the layout, so a *Found along the way*
  item rather than a stage fix. — `FOUNDRY.md:252`
- note — `shared/PRECEDENCE.md`'s contents table lists `foundry-sdlc`'s root without
  `CONTEXT.md.example`, which is there (`ls plugins/foundry-sdlc`). The table omits `evals/` for
  every plugin too, so it is plainly not meant to be exhaustive; a preference only. —
  `shared/PRECEDENCE.md:85`

## For Brinn

The contract says stage 07 opens the pull request; the run's `AGENTS.md` says nothing is pushed
before your yes. The builder read the two together as "push and open the pull request after the
yes, then record the link". Confirm that reading, or direct the builder to push and open the pull
request now so it can be reviewed inside this stage. Either way the pull request itself gets your
full review, which the contract's *Human check* already requires.
