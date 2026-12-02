# 10_release — the documents, the versions, the pull request

One job: make every document name foundry-flow, set the versions, pass the gates, and open the
pull request.

## Inputs

- `RUN.md`: every stage's row, *Decisions* and *Found along the way*
- `shared/PRECEDENCE.md`, `FOUNDRY.md`, `README.md`, `AGENTS.md`, `docs/getting-started.md`,
  `docs/releasing.md`, `docs/ai-native-sdlc.md`
- Each plugin's `README.md` and `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and
  `manifest.json`

**Do not change** any procedure, rule or skill, except to fix a fault step 4's proof finds. Any
other fault found here goes to *Found along the way*.

## Process

1. **Documents.** `FOUNDRY.md`, `README.md`, `docs/getting-started.md` and foundry-flow's
   `README.md`: five plugins; foundry-flow and foundry-sdlc as the two choices for a delivery flow,
   and how a project picks one; the skill counts. `docs/ai-native-sdlc.md`: its status line says
   built, with a dated note of what it said before.
2. **Versions.** foundry-flow 1.0.0. Stage 01 changed `shared/PRECEDENCE.md`, so by
   `docs/releasing.md` every plugin that carries it is released too: a patch version each, since a
   project need not change anything. The marketplace's version and its description ("four" becomes
   "five"); how much the marketplace's number goes up is Brinn's call, as it was last time.
3. **After-run evals.** Run every plugin's suite once more; add an *After foundry-flow* section to
   each `BASELINE.md`. Only `shared/PRECEDENCE.md` changed in the other four, so their scores should
   not move.
4. **The full proof** (added 2026-12-01, Brinn; `RUN.md`, *Stage 05 closed early*). In a test
   project, not a real one, carry one small change through every stage of the flow, each with its
   own skill, from `start-feature` to a merged pull request in that project, and record it in
   `docs/flow-run/proof.md` the way stage 05 did. Also run the hooks on Windows (`RUN.md`, *Stage
   04 review*). A fault either finds is fixed under *On stop* below, which allows the procedure
   change *Do not change* otherwise forbids.
5. **Pull request.** The run's only one (`RUN.md` *Decisions*). After Brinn's yes, push and open it
   against `main`. Its body lists each stage, its commits, its review verdicts and Brinn's approval dates, from `RUN.md`.
6. **After the merge**, `docs/releasing.md` steps 3 and 4: tag each released plugin, update the
   installed copies, and compare each against the working tree.

## Outputs

- The documents above, the version numbers, the marketplace
- The pull request
- `RUN.md`, stage 10's row, with the pull request link

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
for p in plugins/*; do claude plugin eval "$p" --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo "$p rc=$?"; done
```

Validation exits 0, and no eval case in any plugin scores worse than its baseline.

## Human check

Brinn runs the full review on the pull request. The run ends when he merges it.

## On stop

The pull request review, or step 4's proof, finds a defect. Fix it on the branch in a new commit,
record it in `RUN.md`, and ask `foundry-reviewer` to review that commit as round N of stage 10.
