# 03_plan_and_build — capturing intent, and building only from an accepted plan

One job: the first and third stages of the flow as skills and agents — `capture-intent` with
`intent-writer`, and `plan-build` with `developer` — plus `re-explain`, copied unchanged.

## Inputs

- `RUN.md` *Decisions*
- `docs/ai-native-sdlc.md`: the stage table's rows for 01 Plan and 03 Build, and *Two foundry-sdlc
  roles change place*; the playbook, p.12–13 and p.19–20
- `plugins/foundry-flow/`: `RULES.md`, `docs/stages/01-plan.md` and `03-build.md`, the templates
  stage 02 wrote
- `plugins/foundry-sdlc/procedures/developer.md`, `story-editor.md` and `re-explain.md`, and
  `skills/re-explain/SKILL.md` — sources to copy from, never to edit
- `plugins/foundry-productivity/procedures/write-for-reader.md` — the writer-and-checker pass

## Process

1. **`capture-intent` and `intent-writer`.** The agent asks the analyst's questions one at a time
   (scope, users, constraints, what success looks like) and writes `intent.md` from the template.
   It adds no fact the originator did not give; a gap goes under *Open questions*. Before the file
   is used it goes through the writer and checker: foundry-productivity's, where
   the project declares it, else this plugin's own copies of the writing rules. This replaces the
   Story Editor role.
2. **`plan-build` and `developer`.** Plan first: write `plan.md` from the template, with
   its `## Summary` for Brinn (rule 11). On an M, L or High-risk feature, stop until the run's
   `RUN.md` holds Brinn's plan approval line; on S, go straight on to the build (`RUN.md` *Stage 02
   decisions*). (Corrected 2026-11-15, at stage 02: this said the plan stop was on L and High-risk
   only, and S and M went straight on.) Build test first: commit the test alone, then the change, staging by
   explicit path. foundry-sdlc's Developer rules (no scope growth, no weakened check) come over.
3. **The agents** are ready-made files in `agents/` (`RUN.md` *Decisions*), each a pointer to its
   procedure, with its stage skill preloaded and `Skill` denied.
4. **`re-explain`**, copied from foundry-sdlc word for word apart from its plugin name.
5. **`init-feature-run`** gains nothing here; the agents need no setup step.
6. **Evals**: `capture-intent` writes all five headings, keeps the originator's facts, and adds
   none of a planted list of facts it was not given; `plan-build` on an L feature writes the four
   headings and writes no source file while the plan's approval line is missing. Update `evals/BASELINE.md`.

## Outputs

- `plugins/foundry-flow/`: the three skills, their procedures, the two agents, `PROCEDURES.md`,
  `evals/`
- `RUN.md`, stage 03's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
diff plugins/foundry-sdlc/procedures/re-explain.md plugins/foundry-flow/procedures/re-explain.md; echo rc=$?
```

Validation exits 0; no eval case scores lower than in `evals/BASELINE.md`; the `re-explain` diff
shows only the plugin name.

## Human check

Brinn reads one `intent.md` the eval produced, as the product owner would, before the stage is
sent for review.

## On stop

The writer-and-checker pass needs a second agent the eval harness cannot start. Record it, test the
pass by hand on one file, and paste the result; do not drop the pass.
