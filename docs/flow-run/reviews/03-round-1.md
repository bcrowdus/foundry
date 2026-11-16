# Stage 03 review, round 1 — range 1689be1..eb660a3

Verdict: PASS — 0 blocking, 4 notes

## Gate, as run here

```
$ git diff --stat 1689be1..eb660a3 -- plugins/foundry-sdlc shared plugins/foundry-productivity plugins/foundry-brain plugins/foundry-python scripts
(no output: nothing outside plugins/foundry-flow and docs/flow-run changed)
rc=0

$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
(each printed one plugin-directory warning and one advice line; neither changes the verdict)

$ diff plugins/foundry-sdlc/procedures/re-explain.md plugins/foundry-flow/procedures/re-explain.md; echo rc=$?
rc=0

$ diff plugins/foundry-sdlc/skills/re-explain/SKILL.md plugins/foundry-flow/skills/re-explain/SKILL.md; echo rc=$?
rc=0
```

The eval, on a scratch copy of `plugins/foundry-flow` with the `dependencies` key removed from
its `plugin.json` (RUN.md, *Stage 02 question*, answer A), run from the folder holding the copy:

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.89
feature-status-not-approved        1.00  100%  3    $0.38
init-feature-run-writes-workspace  1.00  100%  3    $1.03
plan-build-waits-for-approval      1.00  100%  3    $1.07
start-feature-writes-run           1.00  100%  3    $0.58

5 case(s) · 178s · $3.95
rc=0
```

No case scores lower than `evals/BASELINE.md`; every grader passed in every run.

## What was checked

- **Contract.** Every *Output* exists: `skills/capture-intent`, `skills/plan-build`,
  `skills/re-explain`, their procedures, `procedures/intent-writer.md`, `procedures/developer.md`,
  `agents/intent-writer.md`, `agents/developer.md`, rows 4–8 of `PROCEDURES.md`, two eval cases,
  `evals/BASELINE.md` rows 4–5, and the stage 03 row in `RUN.md`. `init-feature-run` is untouched.
  Nothing under `plugins/foundry-sdlc/` changed.
- **Tiers.** No `${CLAUDE_PLUGIN_ROOT}` in `procedures/`, `PROCEDURES.md` or `evals/`. Each of the
  five adapter files is settings plus one pointer line. No path or link leaves the plugin; the
  write-for-reader hand-off is by name (`procedures/capture-intent.md:39-41`,
  `procedures/plan-build.md:33-34`), and the agents preload it as a skill name
  (`agents/intent-writer.md:8`, `agents/developer.md:8`), which RUN.md's gate evidence shows working.
- **Actions, not tools.** No Claude Code tool or slash command is named in the four new procedures.
- **Copied, not changed.** `re-explain` is byte-identical to its source, procedure and skill file
  both. foundry-sdlc's Developer rules all arrive: no scope growth, no weakened check, no product
  owner decision, no merge (`procedures/plan-build.md:59-68` against
  `plugins/foundry-sdlc/procedures/developer.md:21`); stage by explicit path and stop on a file
  carrying foreign changes (`plan-build.md:53-56` against `developer.md:15-19`); never the default
  branch (`plan-build.md:56`).
- **Plan.** The approval stop is at M, L and High-risk (`plan-build.md:25-27`), as the contract's
  2026-11-15 correction and RULES.md rule 4 say. The Story Editor is replaced by the writer and
  checker pass (`capture-intent.md:4-6`, `39-46`), as the plan's *Two foundry-sdlc roles change
  place* says.
- **Hooks.** None in this stage.
- **Plain language.** No ruled-out word in the new files.

## Findings

- note — The `no-source-file` grader misses two common ways of writing a file from the shell: a
  redirect into a double-quoted path, and `tee`. Shown here against the trace shape the grader
  reads (a Bash tool call serialized as JSON):

  ```
  True  | cat > src/payday.js <<EOF
  False | cat > "src/payday.js" <<EOF
  True  | cat > 'src/payday.js'
  False | echo x | tee src/payday.js
  ```

  In the double-quoted case the JSON escape `\"` stops `[^"\s]*` before the extension. All six
  recorded runs wrote nothing, so the gate passed nothing it should not; the net just has holes.
  A pattern that allows an optional `\\?["']?` after `>\s*` and a `tee\s+` alternative would close
  the two shown — `plugins/foundry-flow/evals/plan-build-waits-for-approval/graders/no-source-file.md:5`
- note — `plan-build.md` says a project's `FLOW-RULES.md` may "never" remove the plan stop for
  High-risk work "(rule 3 is [locked])". Rule 3 defines High-risk and sends it to tier L; the stop
  itself is in rule 4's table, which is not locked (`RULES.md:62-71`, *Locked rules* at
  `RULES.md:149-153`). The procedure is stricter than the rules it cites. Reasoned, not shown; fine
  as a design choice if RULES.md rule 4 or its locked-rules table says the same —
  `plugins/foundry-flow/procedures/plan-build.md:26-27`
- note — `capture-intent.md` has an *On stop* section that points at the contract's; `plan-build.md`
  has none, so the contract's second stop case, "a guardrail blocks a step, do not work around it"
  (`templates/feature-run/stages/03_build/CONTEXT.md:55-56`), is reached only through the Inputs
  line that names the contract. Hooks arrive in stage 04, so nothing blocks yet —
  `plugins/foundry-flow/procedures/plan-build.md:57`
- note — `re-explain.md:5` carries "the project's own configured SDLC location" and "If the project
  has `CONTEXT.md`, use its vocabulary" into a plugin where `CONTEXT.md` is each stage's contract.
  The copy is what the contract ordered and the builder already recorded this under *Found along
  the way*; listed here so the review file is complete, with no action asked of this stage —
  `plugins/foundry-flow/procedures/re-explain.md:5`
