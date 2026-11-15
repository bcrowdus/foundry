# Stage 03 review, round 1 — range 8e2894f..78e7a72

Verdict: FAIL — 1 blocking, 5 notes

## Gate, as run here

Run 2026-11-15, Claude Code 2.1.311, from the repository root, working tree clean at 78e7a72. The
eval line is the one Brinn decided for stage 02 (`RUN.md`, *Decisions*), since the contract's bare
line cannot run the cases. The `claude plugin validate` output is cut to its last lines; each
printed "✔ Validation passed".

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

$ claude plugin eval plugins/foundry-productivity --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                         SCORE PASS% RUNS COST    NOTES
humanize-keeps-facts         1.00  100%  3    $0.69
init-writing-declares        1.00  100%  3    $0.46
session-handoff-writes-file  1.00  100%  3    $0.49
3 case(s) · 51s · $1.64
rc=0

$ python3 plugins/foundry-productivity/tools/lint_text.py known-fault.md; echo rc=$?
known-fault.md:3: `make` has 1 plain words beside it, fewer than 4: 'Run `make`.'
known-fault.md:3: a bare code '§4.2'; say what it means
known-fault.md:3: 'canonical' is in the plain-word table; use the plain word
known-fault.md:5: a sentence of 24 words, over 20: 'This sentence is far too long for a reader because it keeps '
rc=1

$ python3 plugins/foundry-productivity/tools/lint_text.py clean.md; echo rc=$?
ok    clean.md: no fault a script can see
rc=0
```

`known-fault.md` held a "# Summary" heading, the sentence "The canonical copy of the report changed,
as §4.2 asks. Run `make`." and one 24-word list item. `clean.md` held "# Summary" and two short plain
sentences. Both were written in a scratch folder outside the repository.

Also run, outside the contract's gate, because the contract's step 3 asks for it and `RUN.md` says
it was tested only by piping input:

```text
$ echo '{"source":"startup","cwd":"<proj>"}' | python3 plugins/foundry-productivity/hooks/session_handoff_hook.py; echo rc=$?
rc=0
$ echo 'garbage' | python3 plugins/foundry-productivity/hooks/session_handoff_hook.py; echo rc=$?
rc=0
$ echo '{"source":"clear","cwd":"<proj>"}' | python3 plugins/foundry-productivity/hooks/session_handoff_hook.py; echo rc=$?
{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "SESSION HANDOFF for **foundry-reviewer**, from .claude/session-handoff/foundry-reviewer.md (the newest unused file; no session name was given; now .consumed). ...
rc=0
$ ls <proj>/.claude/session-handoff
foundry-reviewer.md.consumed
$ echo '{"source":"clear","cwd":"<proj>"}' | python3 plugins/foundry-productivity/hooks/session_handoff_hook.py; echo rc=$?
rc=0
$ echo '{"source":"clear","cwd":"<folder with no .claude>"}' | python3 plugins/foundry-productivity/hooks/session_handoff_hook.py; echo rc=$?
rc=0
```

`git status --short` was empty after the eval run: `evals/results/` is ignored, so the gate leaves
no change behind.

## What was checked

- **The contract.** Every item under *Outputs* exists: the plugin with its manifest, `RULES.md` with
  a `## Locked rules` table, `PROCEDURES.md`, five procedures, four skills, one agent, the hook, two
  tools, two templates, three eval cases with `BASELINE.md`; the three shared sources and their copies
  in productivity and sdlc; the validator's table and converted list; the marketplace entry; stage
  03's row in `RUN.md`.
- **The tiers.** `${CLAUDE_PLUGIN_ROOT}` appears only in the four `SKILL.md` files, the agent file
  and `hooks/hooks.json`, and in one sentence of `PRECEDENCE.md` that explains the variable. Every
  `../` link in `procedures/` stays inside the plugin. The sdlc links that moved
  (`docs/sdlc/agent-roles/story-editor.md:5` climbs three levels to the plugin root, not above it)
  resolve inside foundry-sdlc.
- **Adapters.** Each `SKILL.md` and `agents/plain-checker.md` holds frontmatter and the one pointer
  line, and each pointer names a procedure that exists.
- **Procedures name actions.** No Claude Code tool or slash command is named in `procedures/`.
  `/clear` appears only in `skills/session-handoff/SKILL.md:3` (adapter) and the manifests.
- **Behaviour kept.** No skill was moved in this stage. Against the dts7x sources: `shared/humanizer.md`
  differs from `_shared/procedures/tooling-humanizer.md` only in the *Use in this repo* section
  (`diff` showed lines 393–396 against 393–399 and nothing else); `shared/writing-rules.md` carries
  dts7x's rules 5 to 29 in order as rules 1 to 25, with the card sections, tracker and named reader
  removed, and the four left-out details are listed in `RUN.md` *Found along the way*;
  `procedures/session-handoff.md` keeps dts7x's three steps and both *On the other side* steps, adding
  only the `.gitignore` check as step 2.
- **Plain language.** Read the plugin's `RULES.md`, `PROCEDURES.md`, `README.md`, the five
  procedures, both templates and `shared/writing-rules.md`. No word from `plain-language.md`'s table
  appears in them outside a table that lists it as a word to avoid.

## Findings

- blocking — `tools/session_handoff.py:17` reads "itself ported from ICM's." The contract says "Do
  not copy anything specific to dts7x: card sections, Kanbn, ICM, Brinn's name as the reader", and
  ICM is left as a bare name with no meaning beside it (writing rule 13 in the plugin's own
  `writing-rules.md`). Drop the clause or say what ICM is. — `plugins/foundry-productivity/tools/session_handoff.py:16-17`
- note — `.claude/session-handoff/` is one runtime's folder, written as the location in portable
  files: `procedures/session-handoff.md:27-28`, `:60`, `:73`, `:88` and `RULES.md:41`. The rule
  "names the action, never the tool" is about tools, so this is not shown against it, but a project
  under another runtime has no `.claude/` folder, and `tools/session_handoff.py:34` hard-codes the
  same path. A name such as "the project's handoff folder, `.claude/session-handoff/` under Claude
  Code" would keep the procedure portable. — `plugins/foundry-productivity/procedures/session-handoff.md:28`
- note — The lint's plain-word table holds only the twelve rows of writing rule 22. Run from here,
  `plain_word_table(WRITING_RULES)` returned `prose, canonical, idempotent, invariant, orthogonal,
  heuristic, semantics, provenance, granular, granularity, salient, nuance, artifact, upstream,
  downstream`. The words `plain-language.md` rules out (`copy`, `boilerplate`, `scaffolding`,
  `cadence`, `narrative`) are in a table headed `| Formal | Plain |`, which the lint does not read, so
  a draft containing "the cadence is weekly" passes the lint. That matches the contract ("reads its
  plain-word table from `writing-rules.md`"), so it is a design question, not a defect: either rule
  22's table gains those rows, or the lint also reads `plain-language.md`. —
  `plugins/foundry-productivity/tools/lint_text.py:37`, `shared/writing-rules.md:75-88`,
  `shared/plain-language.md:22-39`
- note — Files outside the contract's *Outputs* changed: `FOUNDRY.md`, `README.md`,
  `docs/getting-started.md`, and seven files under `plugins/foundry-sdlc/` (`README.md`, two docs,
  `work-items.md`, `story-editor.md`, and three skills). Each change is a link or a count that the
  move of `plain-language.md` broke, so leaving them would have failed the validator's link check.
  The builder recorded the rest of what those files still need under *Found along the way*. Nothing
  to fix; recorded so the scope is visible. — `git diff 8e2894f..78e7a72 --stat`
- note — `shared/humanizer.md:2` reads "Copied in by Brinn on 2026-10-28", and the body cites its
  patterns as "§1" to "§26" and says "Change prose only" (`:43`). The contract asked for the file
  "unchanged except its *Use in this repo* section", so the builder was right to leave them, and
  `RUN.md` already puts the question to Brinn. One more point for that decision: the note on line 2
  names Brinn and a dts7x date, which a project outside Brinn's would not recognise. —
  `shared/humanizer.md:2`
- note — `shared/writing-rules.md:79` lists "idempotent" as a word to replace with "safe to run
  twice". Brinn's own working agreement names idempotent among the technical words that need no
  definition. This is the contract's *Human check* (whether anything of his own leaked in, or
  anything general was lost), so it is his call, not a review finding. — `shared/writing-rules.md:79`

## For Brinn

Nothing blocking is open past this round. Two of the notes above are decisions the contract leaves
to you: whether "idempotent" belongs in the plain-word table (`shared/writing-rules.md:79`), and
whether the humanizer's "unchanged" promise or the plain-language standard wins for its header note
and its "§" codes (`shared/humanizer.md:2`, `:22`, `:43`).
