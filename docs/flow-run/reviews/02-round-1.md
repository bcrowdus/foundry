# Stage 02 review, round 1 — range c2fad73..9b47b3e

Verdict: FAIL — 1 blocking, 3 notes

Reviewed in a fresh context by `foundry-reviewer`, 2026-11-15. Read: `docs/flow-run/AGENTS.md`,
the stage contract, `docs/ai-native-sdlc.md`, the root `AGENTS.md`, `RUN.md` *Decisions* and
*Stage 02 decisions*, `git log` and `git diff c2fad73..9b47b3e`, and every file the main commit
`357c9ea` added, in full.

## Gate, as run here

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict >/dev/null 2>&1; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
```

The eval, by Brinn's answer A (`RUN.md`, *Stage 02 question*): on a scratch copy of
`plugins/foundry-flow` with the `dependencies` field removed from `plugin.json` and nothing else
changed (file set compared with `find | sort`, identical). The as-shipped run of the contract's
eval line was **not** repeated here: Brinn's decision replaced it, and `RUN.md` already records
its result (0.67, 0.48, 0.50, rc=1, skills not loaded).

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
feature-status-not-approved        1.00  100%  3    $0.37
init-feature-run-writes-workspace  1.00  100%  3    $0.93
start-feature-writes-run           1.00  100%  3    $0.58
3 case(s) · 72s · $1.88
rc=0
```

Every grader passed on every run (9 of 9 runs scored 1.00).

`tools/run_status.py` on a scratch run folder, tier M, six stage files present: the plan approved,
the merge with a file and no row, production with a malformed date:

```
$ python3 plugins/foundry-flow/tools/run_status.py <scratch>/feature-run; echo rc=$?
2026-11-20-payday-list  (tier M)
  00_verify  verify.md    present
  01_plan    intent.md    present
  02_design  spec.md      present
  03_build   plan.md      present  — plan approved by Brinn Crowdus, 2026-11-20
  04_test    evidence.md  present
  05_deploy  review.md    present  — merge: NOT APPROVED, no approval row; production: NOT APPROVED, no approval row
  MALFORMED approval row — date '20-11-2026' is not YYYY-MM-DD: | 2 | 05_deploy | production | Vicki | release manager | 20-11-2026 | message: chat |
rc=1
```

Also run here: a row inside an HTML comment is ignored; a second run made from the untouched
`RUN.md` template reports "tier not set", "plan: tier not set, so not known whether it is needed",
and merge and production NOT APPROVED, rc=0; a folder with no `runs/` exits 2; a `merge` row at
`03_build`, a `production` row signed by the technical lead, and a `Recorded as` of `merge:` with
nothing after it are each reported MALFORMED, rc=1. No file that exists was ever reported approved.

## Checks

1. **Contract.** Every item under *Outputs* exists: `templates/feature-run/` (router, `RUN.md`,
   seven `stages/NN_<name>/CONTEXT.md` each with Inputs, Process, Outputs, Gate, Human check, On
   stop), five stage-file templates, `templates/verifying-your-work.md`, `tools/run_status.py`,
   three skills with procedures, `PROCEDURES.md`, three eval cases and `evals/BASELINE.md`. Under
   `plugins/foundry-sdlc/` only `PRECEDENCE.md` changed; `cmp shared/PRECEDENCE.md
   plugins/foundry-sdlc/PRECEDENCE.md` reports identical. The decision commits `c1a5f53`, `61a9aa5`
   and `7f8f6e8` change stage 01's files (rules 1, 4, 10, 11; stage documents; README; plan
   drawing); each is a decision Brinn recorded under *Stage 02 decisions*, and each file carries a
   dated correction.
2. **Gate.** Above.
3. **Tiers.** `grep -rn CLAUDE_PLUGIN_ROOT plugins/foundry-flow` outside `skills/`: only
   `PRECEDENCE.md:100`, which names the variable in a sentence, not as a path. No link climbs above
   the plugin root. Each `SKILL.md` is frontmatter and one pointer line.
4. **Procedures name actions.** No Claude Code tool or slash command named. `python3 … run_status.py`
   in `procedures/feature-status.md:21` is a script invocation, which the root `AGENTS.md` allows.
5. **Copied, not changed.** Rule 10's council matches its source,
   `../dts7x-tooling/issues/stages/05_test/CONTEXT.md:83-88` (three fresh agents, fix or accept,
   two of three, four rounds, round 4 without a council to the lead). Nothing copied from
   foundry-sdlc in this stage.
6. **Hooks.** None in this stage.
7. **Plain language.** No word `plain-language.md` rules out. `σ` is explained at its first use in
   both `templates/feature-run/stages/06_maintain/CONTEXT.md:17` and `docs/stages/06-maintain.md:11`.

## Findings

- **blocking** — `RUN.md`'s stage 02 row records the range as `c1a5f53..357c9ea`. In git's `A..B`
  form that excludes `A`, so the range drops `c1a5f53`, the commit that changed rules 4, 10 and 11
  and four stage documents. Stage 01's row uses the exclusive form correctly (`7e028d3..7b7b363`,
  where `7e028d3` is the plan-files commit before stage 01). Fix: the row's first hash should be
  `c2fad73`. — `docs/flow-run/RUN.md:12`; shown by:
  ```
  $ git log --oneline c1a5f53..357c9ea
  357c9ea Stage 02: the feature-run workspace, run_status.py, and three skills
  7f8f6e8 Stage 02 decisions: read stage contracts from the plugin, not a project copy
  61a9aa5 Stage 02 decisions: add stage 00 Verify before Plan
  ```
  (three commits; the stage has five, `c2fad73..9b47b3e`).
- note — The contract says `init-feature-run` "copies the router, `FLOW-RULES.md` and an empty
  `runs/` into a project … adds the *Verifying your work* section, and offers the plays … each one
  asked" (`docs/flow-run/stages/02_workspace/CONTEXT.md:36-40`). The procedure installs only the
  router and `runs/` without asking, and offers `FLOW-RULES.md` and the section as the asked-for
  pieces (`plugins/foundry-flow/procedures/init-feature-run.md:4-5`, `:41-51`). The contract
  sentence reads both ways; the procedure took the "asked" reading. If Brinn meant `FLOW-RULES.md`
  and the section to be installed by default, the procedure's step 4 should move them to step 2.
- note — The plan still says "The stage contracts (`CONTEXT.md`) ship in the plugin as templates and
  are copied in by the setup skill" (`docs/ai-native-sdlc.md:162-164`), under the dated correction at
  `docs/ai-native-sdlc.md:108-111` that says they are not copied. One more dated correction on that
  sentence would stop a reader taking the old text as current.
- note — A run the monitor starts skips Verify: its stage 00 row reads "not needed: observed by the
  monitor" (`plugins/foundry-flow/templates/feature-run/stages/06_maintain/CONTEXT.md:21-22`),
  while the router says "Once started, Verify runs on without asking" with no exception
  (`templates/feature-run/CLAUDE.md:42-43`), and `run_status.py` will list `verify.md` as missing
  for every such run (`tools/run_status.py:113-115`). Reasoned, not shown. A line in the router
  naming the exception, or a `verify.md` the monitor writes with its reading as the evidence, would
  make the two agree.
