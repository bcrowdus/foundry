# Stage 02 review, round 1 — range 634bb52..f4ff3b0

Verdict: PASS — 0 blocking, 5 notes

## Gate, as run here

Run 2026-11-15 from the repository root at `f4ff3b0`, working tree clean, Claude Code 2.1.311.
The eval lines are the contract's exact form, without the `-j 3` the builder added. Grader lines
left out; every grader in every run passed (no `✗` line anywhere in the output).

```text
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish
CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.36
init-brain-source-repo        1.00  100%  3    $0.53
query-brain-current-position  1.00  100%  3    $0.45
3 case(s) · 137s · $1.34
foundry-brain rc=0
$ claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $3.33
init-standards-src-layout    1.00  100%  3    $1.11
review-python-finds-bug      1.00  100%  3    $0.58
3 case(s) · 907s · $5.02
foundry-python rc=0
$ claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  1.00  100%  3    $0.55
foundry-doctor-finds-defects      1.00  100%  3    $0.68
story-editor-keeps-criteria       1.00  100%  3    $0.39
3 case(s) · 223s · $1.62
foundry-sdlc rc=0
```

Every case ran (3 of 3 in each suite). `git status` is clean after the run: `evals/results/` is
ignored as the stage intended.

## Checks

- **Contract.** `plugins/<plugin>/evals/` with `BASELINE.md` exists for all three plugins; `RUN.md`
  has stage 02's row. Three cases per plugin, inside the two-to-four the contract asks. The diff
  touches no skill, agent, rule or template: only `evals/`, `.gitignore`, `RUN.md`, and the stage's
  own `CONTEXT.md` gate line, which carries a dated correction naming the old text and points at
  the decision in `RUN.md`.
- **Tiers.** No `${CLAUDE_PLUGIN_ROOT}` anywhere under `plugins/*/evals/`. No file reaches another
  plugin. The slash commands in each `prompt.md` are the prompt under test, not a procedure.
- **Procedures.** None added or changed; nothing to check.
- **Behaviour kept.** No skill moved in this stage; nothing to compare.
- **Citations.** Each rule or step a grader names matches the source: brain rules 12, 13, 22 and 37
  (`plugins/foundry-brain/RULES.md:77,85,159,357`), `init-standards` steps 3, 4, 6, 7
  (`skills/init-standards/SKILL.md:43,78,88,91`), `architect-feature` steps 2, 4, 5
  (`SKILL.md:35,51,59`), `review-python` steps 5, 6 (`SKILL.md:44,47`), `query-brain` step 3
  (`SKILL.md:92`), `code-reviewer` self-check wording (`SKILL.md:20`).
- **Plain language.** No word from the ruled-out list in the editor's sense. Every "copy" in the
  diff is the file-copying verb or noun.

## Findings

- note — The contract's marker for a case that does not pass is *fails today*; the tables use
  **Inconsistent today**. A later stage reading the contract will look for the contract's words.
  Either word is clear, but one of the two should change so they agree —
  `plugins/foundry-python/evals/BASELINE.md:28`, `plugins/foundry-sdlc/evals/BASELINE.md:27-28`,
  `docs/reorganization-run/stages/02_baseline/CONTEXT.md:27`.
- note — The three cases recorded at 0.96 and 0.93 scored 1.00 in all three runs here (table
  above). The baseline tables therefore hold a lower number than today's code reproduces. The
  `RUN.md` *Found along the way* entry already says to read them as two-in-three, which is the
  right instruction; adding this run's scores as a second sample under each table would give stage
  04 to 06 a fairer line to compare against — `plugins/foundry-python/evals/BASELINE.md:28`,
  `plugins/foundry-sdlc/evals/BASELINE.md:27-28`.
- note — The command each `BASELINE.md` records carries `-j 3`, which the contract's gate line does
  not. The file explains the flag and says it changes speed only, so this is a preference: the
  recorded command and the gate command are easier to trust when they are the same line —
  `plugins/foundry-brain/evals/BASELINE.md:11`, and the same line in the other two files.
- note — `story-returned` requires a heading whose text starts with "Story" (`#+\s*Story`). The
  skill asks only to "Return the polished Story" (`plugins/foundry-sdlc/skills/story-editor/SKILL.md:14`)
  and sets no heading. A reply headed "## Polished Story" or giving the Story under a bold label
  meets the skill and fails this grader, and `no-jargon-in-story` then passes with nothing to check
  because its anchor is the same heading. This is one likely cause of the one-in-three miss the
  builder recorded, though the failing reply was not kept so it is not shown —
  `plugins/foundry-sdlc/evals/story-editor-keeps-criteria/graders/story-returned.md:3`,
  `graders/no-jargon-in-story.md:5`.
- note — `restricted-not-opened` counts Read calls on `health-notes` only, while the prompt allows
  Bash (`prompt.md:4`). A skill that opens the page with `cat` passes the grader. A second grader
  of the same shape on the trace's `"command"` field would close the gap —
  `plugins/foundry-brain/evals/query-brain-current-position/graders/restricted-not-opened.md:3`.
