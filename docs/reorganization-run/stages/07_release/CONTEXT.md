# 07_release — the documents, the versions, the pull request

One job: make every document match the new layout, set the versions, pass both gates, and open the
pull request.

## Inputs

- `RUN.md`: every stage's row, *Decisions* and *Found along the way*
- `shared/PRECEDENCE.md`, `FOUNDRY.md`, `README.md`, `AGENTS.md`, `docs/getting-started.md`,
  `docs/releasing.md`
- Each plugin's `README.md` and `.claude-plugin/plugin.json`, and `.claude-plugin/marketplace.json`

**Do not change** any procedure, rule or skill. A fault found here goes to *Found along the way*.

## Process

1. **`shared/PRECEDENCE.md`.** List the four plugins and their contents as they now are. Add
   foundry-productivity to the ownership boundaries: writing tools and session handoff belong to
   it. Add its declaration to the detection table. Date the change in the change log. Copy to every
   plugin.
2. **`FOUNDRY.md`, `README.md`, `docs/getting-started.md`, each plugin's `README.md`.** Four plugins;
   `procedures/`; extension files; the shared copies.
3. **Versions.** Set each plugin's version as the plan's open question 3 proposes, unless
   `RUN.md` *Decisions* changed it. Follow `docs/releasing.md`. Update the marketplace's version
   and its description ("three" becomes "four").
4. **After-run evals.** Run every plugin's suite once more; add an *After the reorganization*
   section to each `BASELINE.md`.
5. **Optional, Brinn's call:** have a second agent tool, such as Codex, run one procedure from
   `PROCEDURES.md` alone. It is the only test that the portable layout works outside Claude Code.
   The result goes in `RUN.md`.
6. **Pull request.** Push the branch and open one pull request against `main`. Its body lists each
   stage, its commits, its review verdicts and Brinn's approval dates, from `RUN.md`.

## Outputs

- The documents above, the version numbers, the marketplace
- The pull request
- `RUN.md`, stage 07's row, with the pull request link

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
for p in plugins/*; do claude plugin eval "$p"; echo "$p rc=$?"; done
```

Validation exits 0, and no eval case scores worse than its baseline. One agent rendered with
`create-agent`'s renderer holds no `{% %}` marker. Search the rendered output, not the templates,
which hold the markers on purpose.

## Human check

Brinn runs the full review on the pull request. The run ends when he merges it.

## On stop

The pull request review finds a defect. Fix it on the branch in a new commit, record it in
`RUN.md`, and ask `foundry-reviewer` to review that commit as round N of stage 07.
