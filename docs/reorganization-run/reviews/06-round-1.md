# Stage 06 review, round 1 — range 980830d..44fe738

Verdict: FAIL — 2 blocking, 3 notes

## Gate, as run here

Run 2026-11-15, from the repository root, in the `foundry-reviewer` session. The eval line is the
one `RUN.md` records for stage 02, not the contract's bare form. Validator advice and warnings
(missing README install line, missing icon) are unchanged from earlier stages and do not change a
verdict; they are left out here.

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
$ claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  1.00  100%  3    $0.63
foundry-doctor-finds-defects      1.00  100%  3    $0.69
story-editor-keeps-criteria       1.00  100%  3    $0.76
3 case(s) · 76s · $2.08
rc=0
$ cd plugins/foundry-sdlc && python3 skills/create-agent/scripts/render_agent.py skills/create-agent/templates/code-reviewer-agent.md.jinja2 --json '{"role_name":"code-reviewer","role_display_name":"Code Reviewer","has_python_standards":true,"has_brain_integration":true,"project_context":"Test project","model":"opus"}' > <scratch>/code-reviewer.md; echo rc=$?
rc=0
$ grep -c '{%\|%}\|{{\|}}' <scratch>/code-reviewer.md; echo "markers-grep rc=$?"
0
markers-grep rc=1
```

Every eval case scored 1.00 in every run, against a baseline of 1.00, 0.93 and 0.93
(`plugins/foundry-sdlc/evals/BASELINE.md`). The rendered agent carries no template marker.

## What was checked and found in order

- **Contract.** Every item under *Outputs* exists: `procedures/` with 10 files, `PROCEDURES.md`
  listing all 10, the 10 pointer skills, `RULES.md`, `templates/SDLC-RULES.md`, the changed link in
  `docs/sdlc/mount-contract.md`, `scripts/validate_repo.py` (foundry-sdlc joins the converted
  list), and stage 06's row in `RUN.md`. No file outside the contract's outputs changed. No link to
  `docs/sdlc/plain-language.md` remains anywhere in the plugin (`grep -rn` found none), which matches
  the builder's statement that none needed fixing.
- **Tiers.** Every `${CLAUDE_PLUGIN_ROOT}` in `procedures/` names the variable in a sentence to
  explain the Claude binding (`create-agent.md:25-26,75,121`, `init-foundry.md:21`,
  `foundry-doctor.md:46`); none is written as a path. Every relative link in `procedures/` resolves
  inside the plugin (checked by script). Each `SKILL.md` is frontmatter and one pointer line.
- **Behaviour kept.** Each of the 10 procedures was diffed against the old `SKILL.md` body
  (`git show 980830d:…`). The only differences are: the `RULES.md` then `SDLC-RULES.md` paragraph
  added to the 8 procedures the decision names; `init-foundry` step 6 (offers `SDLC-RULES.md`);
  `foundry-doctor`'s new *Declarations* check; `create-agent`'s *Adding a role* step 2 (write the
  procedure and list it); `AskUserQuestion` and `$ARGUMENTS` reworded as actions; and the renderer
  path losing its `sdlc/` segment, which `RUN.md` records under *Found along the way*. No step was
  lost or reordered.

## Findings

- blocking — A procedure names slash commands. The `## Examples` section is three Claude Code
  slash-command lines and nothing else; another runtime has no `/create-agent`. Plan Change 1 and
  root `AGENTS.md` both say a procedure names the action, never the tool. Suggested fix: drop the
  section, or keep it as examples of the request text (`architect`, `code-reviewer python`,
  `qa python "FastAPI service…"`) with no leading slash — `plugins/foundry-sdlc/procedures/create-agent.md:140-146`
- blocking — The same, in `init-foundry`: step 5 says "mention `/init-tracker` in the report", and
  the detection table's *Install it with* column holds `/plugin install foundry-python@foundry-marketplace`
  and `/plugin install foundry-brain@foundry-marketplace`. Suggested fix: "mention the `init-tracker`
  procedure" and "give the runtime's command to install that plugin", leaving the Claude Code command
  to the adapter — `plugins/foundry-sdlc/procedures/init-foundry.md:65` and `init-foundry.md:25-26`
- note — The locked-rules table's second row reads `| 2 | 3 | …`: a bare number in the *Rule*
  column, which a reader has to resolve against the section headings. `PRECEDENCE.md` asks for the
  rule "by its number or heading"; "Section 3, High-risk" would be both — `plugins/foundry-sdlc/RULES.md:96`
- note — The detection table names skills in Claude Code's `plugin:skill` form
  (`foundry-python:init-standards`, `foundry-brain:init-brain`) and the paragraph above it says to
  detect a sibling "by whether its skills are available to you in this session". Another runtime
  would detect the sibling's procedures, not its skills. Not blocking: the surrounding text already
  says the detection is by availability, not by path, which is the portable idea —
  `plugins/foundry-sdlc/procedures/init-foundry.md:20-26`
- note — The `## Changed` entry in the `SDLC-RULES.md` template's example replaces "rule 2, one to
  four acceptance criteria". `RULES.md` has sections, not numbered rules, so "rule 2" reads as
  section 2 (*Work-item contract*) by accident. The example would be clearer naming the rule the
  way the locked-rules table does, by heading — `plugins/foundry-sdlc/templates/SDLC-RULES.md:22`
