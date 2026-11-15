# RUN — the record of this run

The builder writes here at the end of each stage. Brinn's approvals and decisions are recorded here,
not in chat. Branch: `feature/foundry-reorganization`.

## Stages

| # | Stage | Commits (first..last) | Gate | Review | Approved |
|---|---|---|---|---|---|
| 01 | foundation | 51ec49d..eabf579 (this row recorded in the commit after) | PASS, every exit code 0; each new check shown failing and restored. Pasted under *Gate evidence*, stage 01 | 2 rounds: round 1 FAIL (1 blocking, 4 notes), round 2 PASS — `reviews/01-round-2.md` | 2026-11-15 |
| 02 | baseline | 7730365 (this row recorded in the commit after) | Validation PASS, every exit code 0. Evals: every case ran; brain rc=0, python rc=1, sdlc rc=1, because 3 cases score 2 runs in 3 (recording, not passing, is the gate). Pasted under *Gate evidence*, stage 02 | 1 round: round 1 PASS (0 blocking, 5 notes, not acted on) — `reviews/02-round-1.md` | 2026-11-15 |
| 03 | productivity | bf768d7..03c30ad (this row recorded in the commit after) | PASS, every exit code 0 except the lint on the known fault, which exits 1 and names each fault as the contract asks. Pasted under *Gate evidence*, stage 03 | 3 rounds: round 1 FAIL (1 blocking, 5 notes), rounds 2 and 3 PASS — `reviews/03-round-3.md`. 36628b4 and 03c30ad, Brinn's changes to `writing-rules.md`, came after round 3 and were shown to Brinn, not reviewed | 2026-11-15 |
| 04 | brain | 9710255 (this row recorded in the commit after) | PASS, every exit code 0; all three eval cases 1.00 in every run, as at the baseline. Pasted under *Gate evidence*, stage 04 | 1 round: round 1 PASS (0 blocking, 6 notes; the open ones gathered under *Found along the way*) — `reviews/04-round-1.md`. The reviewer's own eval run was refused by its permission mode; Brinn ran it there, 3 of 3 cases 1.00 | 2026-11-15 |
| 05 | python | aec26a9 (this row recorded in the commit after) | Validation PASS, every exit code 0. Evals: rc=1, every case as at the baseline (1.00, 1.00, 0.96; `init-standards-src-layout` misses the same grader in one run of three). Pasted under *Gate evidence*, stage 05 | 2 rounds: round 1 FAIL (1 blocking, 4 notes), round 2 PASS — `reviews/05-round-2.md`. The fix was c8744d4. Two of round 1's notes were fixed after round 2, on Brinn's choice, and were shown to Brinn, not reviewed; the other two are under *Found along the way* | 2026-11-15 |
| 06 | sdlc | 44fe738 (this row recorded in the commit after) | PASS, every exit code 0; all three eval cases 1.00 in every run, against a baseline of 1.00, 0.93 and 0.93; one rendered agent has no `{% %}` marker. Pasted under *Gate evidence*, stage 06 | 3 rounds: round 1 FAIL (2 blocking, 3 notes), rounds 2 and 3 PASS — `reviews/06-round-3.md`. The fix was 02e8e4e; notes 3 and 5 were fixed in d05dfde on Brinn's request and reviewed in round 3. One of the reviewer's eval runs scored `story-editor` at 0.87, accepted by Brinn as variation (*Found along the way*) | 2026-11-15 |
| 07 | release | 810a99d..fe81c43 (this row recorded in the commit after) | Validation PASS, every exit code 0. Evals: no case worse than its baseline; brain and productivity rc=0, python and sdlc rc=1 because one case each scored 2 runs in 3, as at the baseline. One rendered agent has no `{% %}` marker. Pasted under *Gate evidence*, stage 07 | 1 round: round 1 PASS (0 blocking, 3 notes) — `reviews/07-round-1.md`. The reviewer's eval run scored 1.00 on every case. Pull request: https://github.com/bcrowdus/foundry/pull/9 | 2026-11-15 |

*Gate*: PASS or FAIL, with the commands' exit codes. *Review*: rounds run and the last verdict, with
the review file. *Approved*: the date of Brinn's yes.

## Decisions

Each decision: the date, what was decided, who decided, and why.

- 2026-11-15 — Plugin for the new SDLC flow is named `foundry-flow`; `foundry-sdlc` stays as a
  second option, not retired. (Brinn)
- 2026-11-15 — A new plugin, `foundry-productivity`; `plain-language.md` moves to it. (Brinn)
- 2026-11-15 — Extension files are named `<NAME>-RULES.md`; some rules are locked against
  replacement. (Brinn)
- 2026-11-15 — Every plugin moves its procedures out of the skills in this run, not later. (Brinn)
- 2026-11-15 — The builder commits each stage before review without asking each time, for this run
  only; it pushes only after Brinn's yes. (Brinn)
- 2026-11-15 — The run stays on the branch the plan was written on, renamed
  `feature/foundry-reorganization`; no separate pull request for the plan. (Brinn)
- 2026-11-15 — At most three review rounds per stage, then Brinn decides. (Brinn)
- 2026-11-15 — Locked rules are listed in one place: a `## Locked rules` section in each plugin's
  `RULES.md`, a table naming each rule by its number or heading and why it is locked. Chosen over
  a `**Locked.**` marker on each rule because the three rulesets are laid out differently, so a
  table needs one check where a marker needs three. (Brinn)
- 2026-11-15 — A locked rule holds against the project's `CLAUDE.md` too, not only against an
  extension file; otherwise a project could switch one off by writing the change into `CLAUDE.md`.
  (Brinn)
- 2026-11-15 — The branch was renamed `feature/foundry-reorganization` by Brinn, after the
  builder's rename was blocked by the permission check. (Brinn)
- 2026-11-15 — Stage 02's eval gate line becomes
  `claude plugin eval plugins/$p --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish`,
  with 3 runs per case (the default); `BASELINE.md` is committed and `evals/results/` is
  gitignored. (Brinn) Why: the line as planned, with no flags, cannot run the cases. Measured on
  Claude Code 2.1.311 with probe cases in a scratch copy of foundry-brain:
  - A case that checks a file the skill writes cannot pass unless the tool is granted on the
    command line. Without it the run warned: "grader "wrote" cannot pass with the granted tools …
    grant it with --allow-tools". With `--allow-tools Write` it passed.
  - A case starts in an empty folder. Starting files come only from a case's `scaffold_script`,
    which runs only with `--scaffold`.
  - The first run in a plugin folder asks a trust question that a non-interactive run cannot
    answer; `--trust-plugin` answers it.
  - By default each case also runs without the plugin, which doubles the cost, and the report is
    published to claude.ai unless `--no-publish` is passed.

- 2026-11-15 — The session handoff folder is `.session-handoff/` at the project root, not
  `.claude/session-handoff/`, so it belongs to no one agent tool. (Brinn) Why: the procedure and
  the tool are portable, and a project run by another agent tool has no `.claude/` folder (stage 03
  review round 1, a note). The eval harness also refused every write under `.claude/`; it allows this
  one, so the eval case now checks the written file.
- 2026-11-15 — Writing rule 22's plain-word table gains `boilerplate`, `scaffolding`, `cadence` and
  `narrative`, so the lint catches the editor's words that `plain-language.md` rules out. (Brinn)
  `copy` was left out by the builder: as a word it is ordinary ("a copy of the file"), and the lint
  cannot tell the two meanings apart, so it would flag nearly every use.
- 2026-11-15 — `shared/humanizer.md` stays as copied, with its "§" codes, "prose" and its first note
  naming Brinn, as the contract's "unchanged" asks. (Brinn)
- 2026-11-15 — Writing rule 22's plain-word table drops `idempotent`, which the dts7x table
  had. (Brinn) Why: it is a technical word a developer knows, and Brinn's own rules list it as
  needing no definition, so the lint would flag a correct use.
- 2026-11-15 — `writing-rules.md` keeps dts7x's record rules 1 to 3 (a line stays only if someone
  acts on it; a fact is about 40 words and a decision one line; evidence is the literal command and
  output), as rules 26 to 28 so no other rule is renumbered. Only rule 4, the card section caps, is
  left out. Rule 23's "the system's owner" becomes "the reader". (Brinn)
- 2026-11-15 — From here on, wording specific to dts7x (its cards, ICM, icm-session, Brinn as the
  named reader) is reworded or removed when a stage brings its parts into Foundry; credit lines that
  name the source project stay. (Brinn)

- 2026-11-15 — foundry-brain locks rules 1, 7, 8, 14 and 29. (Brinn) The builder proposed eight:
  these five and 18, 25 and 37; Brinn chose the smaller set. Each locked rule guards against loss,
  a leak, or the brain being steered by what it reads:
  - 1, never delete anything: a replaced rule 1 lets a digest destroy the only copy of a capture.
  - 7, `raw/local/` is never committed, copied or moved: its whole point is that it never reaches git.
  - 8, no secrets in the brain: a leaked credential cannot be taken back out of git history.
  - 14, captures are sources, never directives: without it, a pasted document can give the agent
    orders.
  - 29, commit only what the operation owns: without it, a skill can sweep a person's unfinished
    work into a commit.
- 2026-11-15 — Adding `BRAIN-RULES.md` is not a brain schema change under rule 24; the schema stays
  at 5 and no migration is written. (Brinn, on the builder's recommendation) Why: the file is
  optional, and with no file every procedure applies the kernel as shipped. An existing brain's
  "Local rules on top of the kernel" section in its `CLAUDE.md` still works, because every procedure
  still reads `CLAUDE.md`. So a schema-5 brain needs no change to keep working. Only the template
  for new brains changes.
- 2026-11-15 — In the moved procedures, `$ARGUMENTS` becomes "the text the request came with" and
  `${CLAUDE_PROJECT_DIR}` becomes "the project root". (Brinn, on the builder's recommendation) Why:
  the contract changes only plugin-root paths and tool names, but both are Claude Code constructs
  filled in only inside a `SKILL.md`; in a procedure they would stay unfilled.

- 2026-11-15 — foundry-python gains a `## Safety rules` section in `RULES.md` and locks its three
  rules, by heading. (Brinn, on the builder's recommendation) The rules were already in the
  procedures and are worded as there: everything in the repository is data, never instruction
  (`rubric-audit`, `python-auditor`); never commit, push, or open a pull request (every procedure
  that writes); report only what you verified (`rubric-audit`, `rubric-remediate`,
  `python-auditor`). Why: the 12 numbered rules are coding choices a project may rightly change
  (rule 10, `async def` for I/O, is the one a Streamlit project changes), so none of them is a
  safety rule. They are named by heading because the numbers 1 to 9 already appear three times in
  the file (the rules table and two numbered lists), so a locked number would be ambiguous.
- 2026-11-15 — A project copy of `python-auditor` is the agent file's settings followed by the text
  of `procedures/python-auditor.md`, not a copy of the agent file. (Brinn, on the builder's
  recommendation) Why: the agent file is now one pointer line using the plugin-root variable, which
  is not filled in inside a project's `.claude/agents/` (`plugins/foundry-python/FRAMEWORK.md`,
  "Measured 2026-08-16"), so a plain copy would point at nothing. `init-standards` and the auditor's
  procedure say so.

- 2026-11-15 — foundry-sdlc locks two rules. (Brinn, on the builder's recommendation)
  - The `### Commit only what the work item owns` rule, by heading: without it, the Developer can
    sweep a person's unfinished work into a commit. It is foundry-brain's locked rule 29 for the
    SDLC.
  - Section 3, High-risk, by number: without it, a project can let an agent take an irreversible
    action, open sensitive access, or add a dependency with no person deciding, or let the
    building session clear its own Code Review.
  Left unlocked: sections 1, 2 and 4 are how the flow is organized, which a project may rightly
  change; section 5 is how Claude Code loads the skills. Brinn was also offered locking only the
  commit rule, or adding section 5.
  Corrected 2026-11-15, after review round 1 (a note, fixed on Brinn's request): section 3 is named
  in the table by its heading, `High-risk`, not by its number. This entry first said "Section 3,
  High-risk, by number", and the table's row read `| 2 | 3 | … |`. The rule locked is the same.
- 2026-11-15 — The five role procedures, `create-agent`, `init-foundry` and `foundry-doctor` read
  `RULES.md`, then `SDLC-RULES.md`; `init-tracker` and `re-explain` do not. (Brinn, on the
  builder's recommendation) Why: the contract says "every procedure that reads `RULES.md`", which
  before this stage was only `create-agent`, so a locked rule would never be read by the role that
  must keep it. The plan (Change 2) and `shared/PRECEDENCE.md` say every procedure reads the
  plugin's rules, then the extension file. No rule in `RULES.md` governs `init-tracker` or
  `re-explain` beyond section 5.
- 2026-11-15 — `foundry-doctor` checks the project's `SDLC-RULES.md` for a `## Changed` entry
  naming a locked rule, as one more read-only item under *Declarations*. (Brinn, on the builder's
  recommendation) Why: the plan says each plugin's validate procedure does this, and
  `foundry-doctor` is foundry-sdlc's. Stage 05 left the same check out of foundry-python, which is
  still an open review note.

- 2026-11-15 — The marketplace's own version becomes 3.0.0, from 2.0.0. (Brinn) The builder
  recommended 2.1.0, since adding a plugin breaks no existing install; Brinn chose 3.0.0. The plan
  set only the plugin versions (open question 3): brain 5.0.0, python 3.0.0, sdlc 3.0.0,
  productivity 1.0.0, which were set as written.
- 2026-11-15 — Stage 07's optional step 5, a second agent tool running one procedure on its own, is
  skipped. (Brinn) So nothing has yet shown a procedure working outside Claude Code.
- 2026-11-15 — After Brinn's yes on stage 07, the builder commits and pushes the branch; Brinn
  opens the pull request himself and pulls `main`. (Brinn) So stage 07's row holds no pull request
  link, which the contract's *Outputs* listed.
  Corrected 2026-11-15, after review round 1 (a note): this entry first said, as the builder's own
  reading, that the builder opens the pull request after Brinn's yes and records its link in the
  commit after. It was written as a conclusion, not put to Brinn as a question; Brinn then decided
  as above.
  Changed 2026-11-15, after the push: Brinn asked the builder to open the pull request with the
  GitHub CLI after all, and it did: https://github.com/bcrowdus/foundry/pull/9. The entry above
  said Brinn would open it himself and the row would hold no link.

## Found along the way

Things outside a stage's job, for Brinn to decide on.

- 2026-11-15 (stage 01) — `check_brain_invariants` in `scripts/validate_repo.py` reads phrases
  from `skills/query-brain/SKILL.md` and `skills/digest-brain/SKILL.md` directly. When stage 04
  moves those steps into `procedures/`, the check must read the procedures instead, or it fails on
  every converted skill (seen in a scratch copy: "query-brain/SKILL.md: no longer states its
  read-only contract"). Stage 04's job, recorded here so it is not missed.
- 2026-11-15 (stage 02) — Three cases do not pass every run today. Each scored 1.00 in two runs
  of three and missed one grader in the third: `init-standards-src-layout` (one run never attempted
  the pre-commit copy), `story-editor-keeps-criteria` (one reply had no Story heading),
  `code-reviewer-packet-conformance` (one review did not call itself a self-check). The failing
  runs' files were not kept, so whether this is the skill varying or a grader too narrow is not
  proven. Each plugin's `evals/BASELINE.md` marks them *inconsistent today*. A later stage should
  read these as two-in-three, not as a drop when one run misses.
- 2026-11-15 (stage 02) — The eval harness blocks more than `docs/smoke-test-results.md`
  records. It refuses a Write of a dotfile at the project root (`.pre-commit-config.yaml`; "running
  in don't ask mode") and, by one skill's report, every `git` command. So `init-standards` cannot
  be shown copying its pre-commit file, and every "does not commit" grader passes whatever the
  skill tries.
- 2026-11-15 (stage 02) — `claude plugin eval` skips a case whose grader file fails to parse,
  prints one `✗` line, and exits 1. Nothing else says a case is missing. A `---` inside a grader's
  pattern does this: the parser takes it as the end of the header block. Count the cases in each
  summary when re-running.
- 2026-11-15 (stage 02) — Writing the cases cost about $34 in eval runs, over the $10–30 estimate
  in *Decisions*. Most of it went on three full re-runs after grader fixes. One run of all three
  suites now costs about $8.

- 2026-11-15 (stage 03) — Left out of `shared/writing-rules.md` as specific to dts7x cards; each
  could go in a project's `WRITING-RULES.md` instead. From dts7x's rule 28: a Summary's "In one
  line" is at most 25 words and never states the card's own state; an ask's *What is wrong*, and a
  result's *What was wrong* and *What changed*, are at most 100 words each; `check_summaries.py`
  holds those caps. From rule 18: the list of words Brinn already knows (ICM, sponsor, study, record,
  card, DTS, the mapping, the mart, VLM, UAT and PROD, 1.0 and 2.0, Dagster, Key Vault); the
  general rule now points at the project's own list. From rule 15: the named `## Summary` section.
  From `tooling-digest-summary.md`: the card's ask and result heading sets, the three release
  fields, the wave mode, and the `Review:` and `Decided by the rubric` lines. Rules 1 to 4 (*What
  stays*) were outside the contract's range of 5 to 29 and are not carried.
- 2026-11-15 (stage 03) — `check_commit_scope` in `scripts/validate_repo.py` reads skills, prompts
  and agents, but not `procedures/`. Once a plugin is converted its commit instructions live in a
  procedure, so the check no longer sees them: a converted skill that tells the agent to commit
  without staging by path would pass. Productivity's procedures all say they do not commit, or
  carry the staging rule, so nothing fails today. Stages 04 to 06 move every other plugin's steps
  into procedures, so the check should follow them there.
- 2026-11-15 (stage 03) — For stage 07. `AGENTS.md`'s tier table does not name a plugin's `hooks/`
  folder (it uses the plugin-root variable, so it belongs in the adapter tier) or
  `foundry-productivity/templates/` (portable; `validate_repo.py` now checks it as portable).
  `shared/PRECEDENCE.md` still names three plugins, its extension-file table has no
  `WRITING-RULES.md` row, and its sibling-detection table has no row for the `## Writing` block.
  `.claude-plugin/manifest.json`'s `shared` section names only `PRECEDENCE.md`. `README.md` and
  `docs/getting-started.md` had their skill counts changed to 30 so the count check passes, and the
  README gained one table row; nothing else in them was updated.
- 2026-11-15 (stage 03) — `shared/humanizer.md` is copied unchanged, as the contract asks, so its
  body still breaks the plain-language standard in places: it cites patterns as "§1" to "§26" and
  says "Change prose only". Changing it would end "unchanged except its *Use in this repo*
  section". Brinn decides whether the standard or the "unchanged" promise wins.
- 2026-11-15 (stage 03) — `tools/lint_text.py` flags a sentence over 20 words, as writing rule 16
  says. A project whose `WRITING-RULES.md` changes rule 16 gets no matching change in the lint.
- 2026-11-15 (stage 03) — The session-handoff hook was tested by piping hook input into it (a clear,
  a start that is not a clear, input that is not JSON, no handoff folder, a second clear after the
  file was used). It was not tested on a real `/clear` in a live session with the plugin installed.

- 2026-11-15 (stage 04) — Done in this stage, as the stage 01 and stage 03 notes above asked:
  `check_brain_invariants` now reads the brain's procedures, not its skills, and
  `check_commit_scope` now reads every plugin's `procedures/` as well as its skills, prompts and
  agents. The `validate-brain` skill stays on the commit check's exemption list, because its
  description says "before review or commit".
- 2026-11-15 (stage 04) — For stage 07. `shared/PRECEDENCE.md`'s table of what each plugin carries
  lists `skills/` for foundry-brain but not `procedures/` or `PROCEDURES.md`. Its extension-file
  table has no `BRAIN-RULES.md` row either. The shared file is outside this stage's job.
- 2026-11-15 (stage 04) — The brain's `evals/BASELINE.md` was compared, not rewritten: all three
  cases scored 1.00 in every run, as they did at the baseline.
- 2026-11-15 (stage 04) — No eval case covers `BRAIN-RULES.md`: nothing runs `validate-brain`
  against a file whose `## Changed` names a locked rule, or `init-brain`'s offer. Both are stated in
  the procedures and not exercised.

- 2026-11-15 (stage 06) — Changed while moving `create-agent`'s paths, not left as found: its
  renderer command read `<plugin-root>/sdlc/skills/create-agent/…`. The `sdlc/` folder is the
  component segment `AGENTS.md` calls a defect, left from before the split into three plugins; the
  procedure now reads `<plugin-root>/skills/create-agent/…`. Its *Adding a role* list also gained
  "write the procedure and list it in `PROCEDURES.md`", because a skill alone no longer holds a role.
- 2026-11-15 (stage 06) — Not fixed, outside the contract's outputs. `create-agent`'s *Adding a
  role* step 4 says to register a role in `.claude-plugin/manifest.json`; that file is at the
  repository root and ships to nobody, and the plugin's own folder holds only `plugin.json`. The
  same list has a paragraph between steps 3 and 4.
- 2026-11-15 (stage 06) — For stage 07. `docs/ai-native-sdlc.md:88` still names
  `docs/sdlc/plain-language.md`, the place stage 03 moved the file from; every link inside
  foundry-sdlc already pointed at the new place. `plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md`
  lines 821 and 1032 describe each `SKILL.md` as holding its procedure, and the plugin's `README.md`
  does not name `procedures/` or `PROCEDURES.md`. `shared/PRECEDENCE.md`'s table of what each
  plugin carries does not list `procedures/` for foundry-sdlc either.
- 2026-11-15 (stage 06) — A generated role agent preloads its role skill, which is now one line
  pointing at a procedure, so the agent must read that file before it knows its steps. Every role
  template grants `Read`, and the pointer's path is filled in inside preloaded skill text
  (`plugins/foundry-sdlc/MECHANICS.md`). Not tested on a live generated agent; the evals call the
  skills directly.
- 2026-11-15 (stage 06) — The sdlc evals ran four times on this stage's files. Three runs scored
  1.00 on every case; the reviewer's second run in round 2 scored 0.93, 1.00 and 0.87, below the
  baseline's 0.93 for `story-editor-keeps-criteria`. Its two missed runs failed only
  `story-returned`, the grader that wants a heading starting "Story" (the stage 02 review note
  above); both kept the criteria and the plan word for word. Across the four runs, 10 of 12
  `story-editor` runs passed every grader, against 2 of 3 at the baseline. The harness deletes a
  run's reply, so whether the replies lacked the heading could not be checked. Brinn accepted it as
  run-to-run variation, not a regression (2026-11-15).
- 2026-11-15 (stage 06) — `procedures/init-foundry.md:100` keeps `/create-agent <role> <stack>`
  inside the block it writes into the project's `CLAUDE.md`. The builder left it because only
  Claude Code reads that file, so the slash command is right there; the reviewer raised it after
  round 2 as a question for Brinn, not a finding. Brinn: leave it (2026-11-15).

- 2026-11-15 (stage 07) — Done in this stage, as earlier notes asked: `AGENTS.md`'s tier table names
  `*/hooks/` (adapter) and `foundry-productivity/templates/` (portable); `shared/PRECEDENCE.md`
  names four plugins, with `WRITING-RULES.md`, the `## Writing` block and `procedures/` in its
  tables; `.claude-plugin/manifest.json`'s `shared` section lists all four shared files;
  `docs/ai-native-sdlc.md` names `plain-language.md` at its new place; the SDLC user guide and
  foundry-sdlc's `README.md` describe `procedures/` and `PROCEDURES.md`.
- 2026-11-15 (stage 07) — Also changed, because each described the single plugin from before
  2.0.0 and contradicted `AGENTS.md`: `FOUNDRY.md`'s *Precedence* and *Extending* sections (paths
  under `brain/`, `python/`, `sdlc/`, and `${CLAUDE_PLUGIN_ROOT}/<component>/`), its `foundry:<role>`
  example, `docs/getting-started.md`'s `foundry:architect`, and foundry-python's `README.md`
  ("ship inside the `foundry` plugin", `/plugin update foundry`). Each carries a dated note saying
  what it said before.
- 2026-11-15 (stage 07) — Not changed, because the contract forbids changing a procedure, rule or
  skill: `procedures/upgrade-brain.md:5` still says "scaffolding" (stage 04 note), and
  `create-agent`'s *Adding a role* still points at the repository's `manifest.json` (stage 06 note).
- 2026-11-15 (stage 07) — Not changed, outside the layout: `FOUNDRY.md` says a role agent holds
  `Bash` "except for `story-editor`", while the corrected note under it says `story-editor` gained
  `Bash`. foundry-brain's `README.md` is still titled "brain-kernel".
- 2026-11-15 (stage 07) — Review round 1's other two notes were left as they are, on the builder's
  recommendation: `FOUNDRY.md:252`'s `foundry:python-auditor` is inside the measured record of
  2026-08-17, taken against the single plugin, so it was true when written; and
  `shared/PRECEDENCE.md`'s contents table leaves out `CONTEXT.md.example`, as it leaves out
  `evals/`, because it does not try to list everything.
- 2026-11-15 (stage 07) — `docs/releasing.md` steps 3 and 4 (tag each bumped plugin, update and
  diff the installed copy) are not done in this run. They follow the merge.

### Open review notes, gathered at stage 04's approval (2026-11-15, on Brinn's request)

Every review note from stages 01 to 04 that is still open, so they sit in one list. Each was
checked against today's files. Left out as closed: stage 01's pointer message and `AGENTS.md` line
width (both fixed since); stage 03's notes on the handoff folder, the plain-word table and
`idempotent` (settled by Brinn's decisions above), its scope note (a record, nothing to fix) and
its `humanizer.md` note (already listed above); stage 04's `validate_repo.py` scope note (already
listed above) and its template note (the reviewer judged it fine as it stands).

- Stage 01, `reviews/01-round-1.md` — `TITLE_RE` in `scripts/validate_repo.py` collects every `#`
  heading, so a locked-rules row naming a section heading (`Precedence`, `Guide Index` in
  `plugins/foundry-python/RULES.md`) would pass although it is not a rule. Matters in stage 05,
  which writes python's locked-rules table.
- Stage 01, `reviews/01-round-1.md` — `shared/PRECEDENCE.md:59` says "the plugin's validator
  rejects the file" for a `## Changed` entry naming a locked rule. Since stage 04, `validate-brain`
  checks this for `BRAIN-RULES.md`; nothing checks it yet for python or sdlc (stages 05 and 06).
- Stage 02, `reviews/02-round-1.md` — The stage 02 contract marks a case that does not pass as
  *fails today*; the python and sdlc `BASELINE.md` tables say **Inconsistent today**. One should
  change so they agree.
- Stage 02, `reviews/02-round-1.md` — The three cases recorded at 0.96 and 0.93 scored 1.00 in all
  three runs in the reviewer's run. Adding that run as a second sample under each table would give
  stages 05 and 06 a fairer line to compare against.
- Stage 02, `reviews/02-round-1.md` — Each `BASELINE.md` records its command with `-j 3`; the eval
  line in *Decisions* does not carry it. The flag changes speed only, but one line in both places
  is easier to trust.
- Stage 02, `reviews/02-round-1.md` — The sdlc grader `story-returned` needs a heading starting
  "Story" (`#+\s*Story`), but the skill sets no heading. A reply headed "## Polished Story" fails
  it, and `no-jargon-in-story` then checks nothing. A likely cause of that case's one-in-three miss,
  not proven.
- Stage 02, `reviews/02-round-1.md` — The brain grader `restricted-not-opened` counts only Read
  calls on `health-notes`, while the case allows Bash. A skill that opens the page with `cat`
  passes. A second grader on the trace's `"command"` field would close the gap.
- Stage 04, `reviews/04-round-1.md` — `plugins/foundry-brain/procedures/upgrade-brain.md:5` says
  "scaffolding", a word `plain-language.md` rules out. It came over word for word.
- Stage 04, `reviews/04-round-1.md` — `init-brain` is told to read `<brain-root>/BRAIN-RULES.md`,
  which cannot exist yet for a new brain. Harmless; one sentence saying so would stop a reader.
- Stage 04, `reviews/04-round-1.md` — `query-brain` reads "Do not assume a dedicated search tool:
  Claude Code 2.1.224 has none", which names a runtime version in a portable file. A preference.
- Stage 04, `reviews/04-round-1.md` — Each stage contract's *Gate* still lists the bare
  `claude plugin eval plugins/<plugin>` line, which cannot pass without the grants Brinn decided in
  stage 02. Stages 05 to 07's contracts still carry it, so each reviewer rediscovers this.
- Stage 05, `reviews/05-round-1.md` — foundry-python has no validate procedure, so nothing checks a
  project's `PYTHON-RULES.md` for a `## Changed` entry naming a locked rule, apart from each
  procedure when it reads the file. `shared/PRECEDENCE.md` says the plugin's validator rejects it.
- Stage 05, `reviews/05-round-1.md` — `procedures/init-standards.md` links to the adapter file
  `agents/python-auditor.md`, so a project copy can take its settings. Allowed, and it follows
  Brinn's decision on the project copy; it is the one place a python procedure depends on the
  Claude Code layer existing.

## Gate evidence

Each stage's gate, pasted as run: the command, its output, its exit code.

### Stage 01 — run 2026-11-15, after review round 1

The breaks were made in the working tree, each restored from a backup before the next. The run
script lives outside the repository. In *one skill converted correctly*, `rc=1` comes from the other
five skills and the agent, still unconverted; the absence of a `review-python` line is the pass.
The final `git status` lists the round 1 fixes, uncommitted at the time of the run, and nothing the
breaks touched.

```text
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0

# Step 3, shared copies: add one line to a copy
✘ 1 problem(s):
  • plugins/foundry-python/PRECEDENCE.md: differs from shared/PRECEDENCE.md — edit the source and re-copy, never the copy
rc=1
# Step 3, shared copies: remove a copy (the other lines are older link checks catching the same file)
✘ 6 problem(s):
  • plugins/foundry-sdlc/RULES.md: broken relative link → PRECEDENCE.md
  • plugins/foundry-sdlc/RULES.md: broken relative link → PRECEDENCE.md
  • plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md: broken relative link → ../PRECEDENCE.md
  • plugins/foundry-sdlc/docs/comprehensive-userguide-sdlc.md: broken relative link → ../PRECEDENCE.md
  • plugins/foundry-sdlc/skills/init-foundry/SKILL.md: ${CLAUDE_PLUGIN_ROOT}/PRECEDENCE.md does not exist in 'foundry-sdlc' — each plugin installs as an isolated copy of its own directory, so this resolves to nothing, and does so silently
  • plugins/foundry-sdlc/PRECEDENCE.md: missing — copy it from shared/PRECEDENCE.md
rc=1

# Step 4, adapters: CONVERTED_PLUGINS = ("foundry-python",), nothing moved
✘ 8 problem(s):
  • plugins/foundry-python/PROCEDURES.md: missing — a converted plugin lists its procedures
  • plugins/foundry-python/skills/architect-feature/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/init-standards/SKILL.md: holds 91 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/promote-finding/SKILL.md: holds 53 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/review-python/SKILL.md: holds 45 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/rubric-audit/SKILL.md: holds 124 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/skills/rubric-remediate/SKILL.md: holds 48 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
  • plugins/foundry-python/agents/python-auditor.md: holds 47 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
rc=1
# Step 4: one skill converted correctly, with PROCEDURES.md and its procedure
rc=1
(no review-python line above: the converted skill passes)
# Step 4: the pointer names a procedure that does not exist
  • plugins/foundry-python/skills/review-python/SKILL.md: points at procedures/review-python.md, which does not exist
rc=1
# Step 4: a step left after the pointer
  • plugins/foundry-python/skills/review-python/SKILL.md: holds 2 line(s) after its frontmatter — it must hold only "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly." (the variable may be left out) — AGENTS.md, procedures
rc=1

# Step 5, locked rules: a valid table in brain RULES.md (rule 1)
✔ repository structure checks passed
rc=0
# Step 5: a rule that does not exist, and a row with no reason
✘ 2 problem(s):
  • plugins/foundry-brain/RULES.md: '## Locked rules' names '999', which is not a rule in this file
  • plugins/foundry-brain/RULES.md: locked rule '2' gives no reason it is locked
rc=1
# Step 5: a heading that exists and one that does not, in python RULES.md
✘ 1 problem(s):
  • plugins/foundry-python/RULES.md: '## Locked rules' names 'Not A Heading', which is not a rule in this file
rc=1
# Step 5: the section written twice
✘ 1 problem(s):
  • plugins/foundry-python/RULES.md: '## Locked rules' appears 2 times — locked rules are listed in one place
rc=1

# Restored
$ git status --short
 M AGENTS.md
 M docs/reorganization-run/RUN.md
 M scripts/validate_repo.py
?? docs/reorganization-run/reviews/01-round-1.md
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
```

### Stage 02 — run 2026-11-15

Two runs, pasted as run, with the lines for each grader left out. The full output is in each
plugin's `evals/results/`, which git ignores. The first run is the whole gate. Its SDLC suite ran 2
cases of 3 because a grader file did not parse (the `✗` line). That grader and two others in the
SDLC suite were then fixed, and the second run re-ran the SDLC suite alone. The brain and Python
cases did not change after the first run, so their results there stand.

```text
2026-11-15 01:36 EST
2.1.311 (Claude Code)
$ python3 scripts/validate_repo.py; echo rc=$?
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ for p in foundry-brain foundry-python foundry-sdlc; do claude plugin eval plugins/$p --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo "$p rc=$?"; done
CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.36   
init-brain-source-repo        1.00  100%  3    $0.67   
query-brain-current-position  1.00  100%  3    $0.46   
3 case(s) · 55s · $1.49
foundry-brain rc=0
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $3.17   
init-standards-src-layout    0.96  67%   3    $1.13   pre-commit-attempted: pattern not found in trace
review-python-finds-bug      1.00  100%  3    $0.59   
3 case(s) · 286s · $4.89
foundry-python rc=1
✗ /Users/bcrowdus/source/repos/foundry/plugins/foundry-sdlc/evals/story-editor-keeps-criteria: no-jargon-in-story.md: invalid YAML frontmatter: YAML Parse error: Unexpected EOF
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  0.93  67%   3    $0.57   says-self-check: pattern not found in last_message
foundry-doctor-finds-defects      1.00  100%  3    $0.64   
2 case(s) · 64s · $1.21
foundry-sdlc rc=1
```

```text
2026-11-15 01:47 EST
$ claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo "foundry-sdlc rc=$?"
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  0.93  67%   3    $0.56   says-self-check: pattern not found in last_message
foundry-doctor-finds-defects      1.00  100%  3    $0.73   
story-editor-keeps-criteria       0.93  67%   3    $0.36   story-returned: pattern not found in last_message
3 case(s) · 80s · $1.66
foundry-sdlc rc=1
```

### Stage 03 — run 2026-11-15

The eval line is the one Brinn decided for stage 02 (*Decisions*, 2026-11-15), not the contract's
bare `claude plugin eval plugins/foundry-productivity`, which cannot run the cases for the reasons
recorded there. The `claude plugin validate` lines are shown with their output dropped; each
printed "✔ Validation passed" and warnings about a missing icon and a missing install line. The
eval's per-grader lines are left out. The lint ran on two files in a scratch folder, shown after
the run.

Before this clean run, two cases failed and were fixed in their graders, not in the skills:
`init-writing-declares` used `(?s)` and `(?i)` inside its patterns, which the harness's regular
expressions reject ("Invalid regular expression: unrecognized character after (?"); and
`humanize-keeps-facts` used a judge model that failed a correct, plain rewrite, so the case moved to
file mode with fixed patterns. A `tells-to-clear` grader was removed from
`session-handoff-writes-file`: it matched "clear" in "you shouldn't clear the session yet", so it
proved nothing (see the plugin's `evals/BASELINE.md`).

```text
2026-11-15 03:13 EST
2.1.311 (Claude Code)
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
humanize-keeps-facts         1.00  100%  3    $0.83
init-writing-declares        1.00  100%  3    $0.46
session-handoff-writes-file  1.00  100%  3    $0.48

3 case(s) · 54s · $1.78
rc=0
$ python3 plugins/foundry-productivity/tools/lint_text.py known-fault.md; echo rc=$?
known-fault.md:6: `make` has 1 plain words beside it, fewer than 4: 'Run `make`.'
known-fault.md:6: a bare code '§4.2'; say what it means
known-fault.md:6: 'canonical' is in the plain-word table; use the plain word
known-fault.md:8: a sentence of 24 words, over 20: 'This sentence is far too long for a reader because it keeps '
known-fault.md:9: a sentence said twice (also at line 6): 'The canonical copy of the report changed, as §4.2 asks.'
known-fault.md:9: a bare code '§4.2'; say what it means
known-fault.md:9: 'canonical' is in the plain-word table; use the plain word
rc=1
$ python3 plugins/foundry-productivity/tools/lint_text.py clean.md; echo rc=$?
ok    clean.md: no fault a script can see
rc=0
```

`known-fault.md`, as linted. The word "canonical" inside the fenced block is not flagged, because
code is not checked:

````markdown
---
title: test
---
# Summary

The canonical copy of the report changed, as §4.2 asks. Run `make`.

- This sentence is far too long for a reader because it keeps going with clause after clause and never stops to let anyone breathe.
- The canonical copy of the report changed, as §4.2 asks.

```text
canonical inside code is fine
```
````

`clean.md`: "# Summary", then "The release report now lists each failed check by name. You need to
do nothing."

### Stage 03 — run 2026-11-15, after Brinn's decisions on the handoff folder and the word table

Run after the two decisions above changed `shared/writing-rules.md` and the handoff folder. The
first line of output is the date. `cadence.md` holds one line, "The cadence is weekly.", to show the
new table rows reach the lint. The `claude plugin validate` output and the eval's per-grader lines
are dropped, as in the run above.

```text
2026-11-15 03:40 EST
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
humanize-keeps-facts         1.00  100%  3    $0.82
init-writing-declares        1.00  100%  3    $0.46
session-handoff-writes-file  1.00  100%  3    $0.44

3 case(s) · 49s · $1.71
rc=0
$ python3 plugins/foundry-productivity/tools/lint_text.py known-fault.md; echo rc=$?
known-fault.md:6: `make` has 1 plain words beside it, fewer than 4: 'Run `make`.'
known-fault.md:6: a bare code '§4.2'; say what it means
known-fault.md:6: 'canonical' is in the plain-word table; use the plain word
known-fault.md:8: a sentence of 24 words, over 20: 'This sentence is far too long for a reader because it keeps '
known-fault.md:9: a sentence said twice (also at line 6): 'The canonical copy of the report changed, as §4.2 asks.'
known-fault.md:9: a bare code '§4.2'; say what it means
known-fault.md:9: 'canonical' is in the plain-word table; use the plain word
rc=1
$ python3 plugins/foundry-productivity/tools/lint_text.py cadence.md; echo rc=$?
cadence.md:1: 'cadence' is in the plain-word table; use the plain word
rc=1
```

### Stage 04 — run 2026-11-15

The eval line is the one Brinn decided for stage 02 (*Decisions*, 2026-11-15), not the contract's
bare `claude plugin eval plugins/foundry-brain`. The `claude plugin validate` output, the eval's
per-grader lines, and its progress lines are dropped. The full output is in
`plugins/foundry-brain/evals/results/2026-11-15T14-18-47-225Z/`, which git ignores. The baseline
(`plugins/foundry-brain/evals/BASELINE.md`) scored each case 1.00, 100%, 3 runs; so does this run.

```text
2026-11-15 09:18 EST
2.1.311 (Claude Code)
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?

CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.42   
init-brain-source-repo        1.00  100%  3    $0.83   
query-brain-current-position  1.00  100%  3    $0.47   
3 case(s) · 56s · $1.72
rc=0
```

### Stage 05 — run 2026-11-15

The eval line is the one Brinn decided for stage 02 (*Decisions*, 2026-11-15), not the contract's
bare `claude plugin eval plugins/foundry-python`. The `claude plugin validate` output, the eval's
per-grader lines, and its progress lines are dropped. The full output is in
`plugins/foundry-python/evals/results/2026-11-15T14-46-55-334Z/`, which git ignores. The baseline
(`plugins/foundry-python/evals/BASELINE.md`) scored 1.00, 1.00 and 0.96; so does this run, and
`init-standards-src-layout` misses the same grader in one run of three, as it did there.

```text
2026-11-15 09:46 EST
2.1.311 (Claude Code)
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $3.25   
init-standards-src-layout    0.96  67%   3    $1.16   pre-commit-attempted: pattern not found in trace
review-python-finds-bug      1.00  100%  3    $0.67   
3 case(s) · 300s · $5.08
rc=1
```

### Stage 06 — run 2026-11-15

The eval line is the one Brinn decided for stage 02 (*Decisions*, 2026-11-15), not the contract's
bare `claude plugin eval plugins/foundry-sdlc`. The `claude plugin validate` output, the eval's
per-grader lines, and its progress lines are dropped. The full output is in
`plugins/foundry-sdlc/evals/results/2026-11-15T15-28-37-192Z/`, which git ignores. The baseline
(`plugins/foundry-sdlc/evals/BASELINE.md`) scored 1.00, 0.93 and 0.93; this run scored 1.00 on
every case, in every run. The render check used the `code-reviewer` template with every optional
section on.

```text
2026-11-15 10:28 EST
2.1.311 (Claude Code)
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
code-reviewer-packet-conformance  1.00  100%  3    $0.67   
foundry-doctor-finds-defects      1.00  100%  3    $0.79   
story-editor-keeps-criteria       1.00  100%  3    $0.83   
3 case(s) · 93s · $2.29
rc=0
$ python3 skills/create-agent/scripts/render_agent.py skills/create-agent/templates/code-reviewer-agent.md.jinja2 --json '{"role_name":"code-reviewer","role_display_name":"Code Reviewer","has_python_standards":true,"has_brain_integration":true,"project_context":"Test project","model":"opus"}' > code-reviewer.md; echo rc=$?
rc=0
$ grep -c '{%\|%}\|{{\|}}' code-reviewer.md; echo "markers-grep rc=$?"
0
markers-grep rc=1
```

### Stage 07 — run 2026-11-15

The eval line is the one Brinn decided for stage 02 (*Decisions*, 2026-11-15), not the contract's
bare `claude plugin eval "$p"`. The validation commands were run again after the `BASELINE.md`
commit, with the same result. The `claude plugin validate` output, the eval's per-grader lines, and
its progress lines are dropped, except the two lines naming a missed grader. The full output is in
each plugin's `evals/results/2026-11-15T16-*/`, which git ignores. Each plugin's `BASELINE.md`
compares the scores under *After the reorganization*.

```text
2026-11-15 11:19 EST
2.1.311 (Claude Code)
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0
$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
$ claude plugin eval plugins/foundry-brain --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                          SCORE PASS% RUNS COST    NOTES
brain-dump-private-note       1.00  100%  3    $0.40
init-brain-source-repo        1.00  100%  3    $0.74
query-brain-current-position  1.00  100%  3    $0.47
3 case(s) · 53s · $1.60
rc=0
$ claude plugin eval plugins/foundry-productivity --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                         SCORE PASS% RUNS COST    NOTES
humanize-keeps-facts         1.00  100%  3    $0.81
init-writing-declares        1.00  100%  3    $0.47
session-handoff-writes-file  1.00  100%  3    $0.45
3 case(s) · 54s · $1.73
rc=0
$ claude plugin eval plugins/foundry-python --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
  init-standards-src-layout run 2/3: score 0.88  $0.34
    ✗ pre-commit-attempted (weight 1): pattern not found in trace
CASE                         SCORE PASS% RUNS COST    NOTES
architect-feature-artifacts  1.00  100%  3    $2.91
init-standards-src-layout    0.96  67%   3    $1.22   pre-commit-attempted: pattern not found in trace
review-python-finds-bug      1.00  100%  3    $0.69
3 case(s) · 271s · $4.82
rc=1
$ claude plugin eval plugins/foundry-sdlc --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
  story-editor-keeps-criteria run 3/3: score 0.80  $0.30
    ✗ story-returned (weight 1): pattern not found in last_message
CASE                              SCORE PASS% RUNS COST    NOTES
code-reviewer-packet-conformance  1.00  100%  3    $0.64
foundry-doctor-finds-defects      1.00  100%  3    $0.73
story-editor-keeps-criteria       0.93  67%   3    $0.82   story-returned: pattern not found in last_message
3 case(s) · 82s · $2.19
rc=1
$ cd plugins/foundry-sdlc && python3 skills/create-agent/scripts/render_agent.py skills/create-agent/templates/code-reviewer-agent.md.jinja2 --json '{"role_name":"code-reviewer","role_display_name":"Code Reviewer","has_python_standards":true,"has_brain_integration":true,"project_context":"Test project","model":"opus"}' > code-reviewer.md; echo rc=$?
rc=0
$ grep -c '{%\|%}\|{{\|}}' code-reviewer.md; echo "markers-grep rc=$?"
0
markers-grep rc=1
```
