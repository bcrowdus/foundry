# Stage 01 review, round 1 — range 7e028d3..29e9197

Verdict: FAIL — 1 blocking, 7 notes

Reviewed in a fresh context from the stage contract (`docs/flow-run/stages/01_foundation/CONTEXT.md`),
`docs/flow-run/AGENTS.md`, `RUN.md` *Decisions*, the plan, the repository `AGENTS.md`, the full diff,
and the foundry-sdlc sources the copied rules name. Every item under the contract's *Outputs* exists.
The copied rules 3, 6, 7, 8 and 9 match their foundry-sdlc sources, with only the changes the
contract and `RUN.md` *Decisions* ask for. No `${CLAUDE_PLUGIN_ROOT}` path appears in a foundry-flow
portable file (the one mention, `plugins/foundry-flow/PRECEDENCE.md:100`, is in a sentence). No link
or path reaches a sibling plugin. The plugin has no adapter files or hooks yet, so checks 3 (adapter
shape), 4 and 6 have nothing to examine.

## Gate, as run here

```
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
```

Each `claude plugin validate` run printed "✔ Validation passed" plus the README install-line advice
for every plugin alike; no icon warning appeared in these runs.

The two fault checks the contract asks for, run here and restored with `git checkout --`:

```
$ echo "broken line" >> plugins/foundry-flow/plain-language.md; python3 scripts/validate_repo.py; echo rc=$?
✘ 1 problem(s):
  • plugins/foundry-flow/plain-language.md: differs from shared/plain-language.md — edit the source and re-copy, never the copy
rc=1

$ (RULES.md "## Locked rules" row 3 changed to name rule 11) python3 scripts/validate_repo.py; echo rc=$?
✘ 1 problem(s):
  • plugins/foundry-flow/RULES.md: '## Locked rules' names '11', which is not a rule in this file
rc=1

$ (both restored) python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ git status --porcelain
(empty)
```

## Findings

- blocking — The Maintain gate requires an `intent.md` for every reading past one standard
  deviation, which the same file and the playbook page it cites say is only logged. Line 11 says
  "beyond 1σ: the reading is logged"; line 18 says "in every case an `intent.md`"; line 20 says
  "Each finding beyond 1σ has its `intent.md` written". The playbook, p.50, sets `1sigma: { action:
  log }` and writes `intent.md` at step 5, after a diagnosis, so the stage would open a run folder
  for every logged reading. Fix: the gate and "the file it writes" apply from 2σ, or the 1σ row says
  what the log line is for — `plugins/foundry-flow/docs/stages/06-maintain.md:11`, `:18`, `:20`;
  `pdftotext -f 50 -l 50 docs/AI-Native-SDLC-Playbook.pdf -` lines 7 and 23.
- note — "starts in plan mode" names a Claude Code feature in a portable document. The playbook
  (p.19) and the plan (line 170) use the phrase, but the stage document is the portable copy;
  "starts by writing the plan, and builds nothing until it is accepted" says the same without the
  tool — `plugins/foundry-flow/docs/stages/03-build.md:7`.
- note — A stale plugin count survived the PRECEDENCE change: "with four separate installs that is
  the normal case" while line 3 now says five. Present in `shared/` and all five copies —
  `shared/PRECEDENCE.md:169`.
- note — Two marketplace descriptions still say "no dependency on the other three"; there are four
  siblings now, and foundry-flow does depend on foundry-productivity, so "no dependency on the other
  plugins" would be the accurate line — `.claude-plugin/marketplace.json:29`, `:35`.
- note — The plan's correction for the dependency decision missed one line: "or the plugin's own
  shared copy when that plugin is absent" still describes the dropped copies, while lines 205 and
  239 carry the dated correction. The ship table also still lists `create-agent` as a skill, which
  `RUN.md` *Decisions* removed; only the *Open questions* summary (line 301) records that —
  `docs/ai-native-sdlc.md:141`, `:219`.
- note — foundry-sdlc's locked High-risk section carries a rule foundry-flow has no counterpart
  for: High-risk work "gets the same conformance review at greater depth: checked explicitly
  against each condition that made it High-risk, with no benefit of the doubt extended to an
  unverified claim" (`plugins/foundry-sdlc/RULES.md:54-57`). The contract asked for the test and
  its three questions, which were copied faithfully, so this is not a lost copy; but
  `plugins/foundry-flow/docs/stages/05-deploy.md:8-11` describes the reviewer with no extra depth
  for tier L or High-risk work, so nothing in foundry-flow makes a High-risk review stricter than a
  Normal one. Reasoned, not shown — a later stage that writes the reviewer's procedure is the
  place to settle it.
- note — Plain language: "the cold checker" is foundry-productivity's term and is not explained
  where a product owner's reader meets it — `plugins/foundry-flow/README.md:32`,
  `plugins/foundry-flow/docs/stages/01-plan.md:11`.
- note — `plugins/foundry-sdlc/PRECEDENCE.md` changed in this range (`git diff 7e028d3..29e9197
  --stat`). The contract's step 8 requires it ("Copy to every plugin") and `validate_repo.py` fails
  without it, so the change is correct; but `reviewer.md` check 1 ("Nothing under
  `plugins/foundry-sdlc/` changed") and `docs/flow-run/AGENTS.md` ("foundry-sdlc is not changed")
  read as forbidding it. Not a fault of the stage; see *For Brinn*.

## For Brinn

- Should the run's rule "foundry-sdlc is not changed" (`docs/flow-run/AGENTS.md`, *Rules every
  stage obeys*, and `reviewer.md` check 1) say explicitly that re-copying a shared document from
  `shared/` into foundry-sdlc is allowed? Every stage that touches `PRECEDENCE.md` will trip the
  check as written, and the validator requires the copy.
