# Playbook audit: drop-002-fix-only-real-findings

Audited: commit `a865e6b`, status Planned, 2026-12-30. Documents: `intent.md`, `spec.md`, `plan.md`,
decision record 0016 (proposed). `intent.md` also had one change that was not committed: `audit: yes`.

In this report, **the value just outside** means the first value past an end of the allowed range. For an
age of 0 to 120, it is 121 or -1.

## Verdict

**Back to grilling.** Two of your decisions meet at the value just outside the range. One says a test shows
that it is refused. The other says an input outside the range gets no code and no test. The fix is small,
but it adds an exception to a decision, so you must make it (finding 2).

## Scale

| # | Handoff | Result | Source (file:line) |
| --- | --- | --- | --- |
| 1 | Intent | Pass | `intent.md`: problem 9-24, outcome 26-60, affected 62-74, constraints 76-80, open questions 97-99 |
| 2 | Intent to spec | Pass | `spec.md:9-61`; no open question is left (`spec.md:73-75`) |
| 3 | Concerns | Pass | `spec.md:69-71` says `None.`, and no conflict with an accepted record or a locked rule was found |
| 4 | Spec to plan | Partly | `plan.md:7-15` does not name `playbook-scale.md` (finding 3) |
| 5 | Plan risks | Pass | What could break `plan.md:45-51`, riskiest step `plan.md:42-43`, options turned down `plan.md:53-55` and record 0016 |
| 6 | An outsider can build it | Partly | Findings 1 to 5 |
| 7 | Rework | 1 and 0 | See *Rework* |
| 8 | Claims about the code | Partly | One small claim is wrong: `spec.md:60` (finding 8) |
| 9 | Valid input | no input | The change is to instructions for an agent. No code in it reads what a person types or what a file supplies (`plan.md:31`, `plan.md:51`) |

## How each decision carries through

All line numbers in the first column are in `intent.md`.

| # | Intent decision | Spec | Plan step | Done-when box |
| --- | --- | --- | --- | --- |
| 1 | Each input has a range and where it was seen (30-31) | 14-16, 42-43 | 1, 2 | 103 |
| 2 | Tests inside the range and just outside each end (32-33) | 18, 45-47 | 1, 2 | 103 |
| 3 | Every review is given the range (34) | 49 | 3 | 103 |
| 4 | Each finding has one of four labels (35-42) | 20-27, 50, 58-59 | 1, 3, 4 | 103 |
| 5 | Harm comes to you, and refuse or warn is tried first (44-45) | 29-30 | 1, 3 | 103, 104 |
| 6 | What a plugin's documents allow is in range (46) | 15 | 1 | 103 |
| 7 | The agent decides "outside" and says why (47-48) | 31-32 | 1 | 103 |
| 8 | A wrong range is corrected first (49-50) | 33 | 1 | 103 |
| 9 | A new fault on real input is at least major (51) | 51 | 3 | 103 |
| 10 | A promise that is too wide is made smaller (52) | 34, 44 | 1, 2 | 103 |
| 11 | A repeat that is minor or never seen does not force a return (54-57, 95) | 52-55 | 3 | 103 |
| 12 | Ask before a fix adds a promise (59-60) | 56-57 | 3 | 103 |
| 13 | None of drop-001's three findings gets code without your yes (94) | 79-80 | 3 | 104 |
| 14 | A higher version (74) | 61 | 1 | 106 |

No decision stops partway. One thing that nothing asked for is in finding 6.

## Rework

| # | Count | Commits |
| --- | --- | --- |
| Changes to the body of `intent.md` after the first spec commit (`101c306`) | 1 | `2cff246` |
| Changes to `spec.md` after the first plan commit (`a865e6b`) | 0 | none |

## Findings

Paths that start with `05_test/` or another stage number are under
`plugins/foundry-flow/templates/pipeline/stages/`.

### Correctness: would make the code wrong

**1. Old lines stay that give a finding a second answer.**

- Where: `spec.md:48-60` and `plan.md:39-40`.
- What is wrong: the spec changes *Triage*, *Levels* and two named paragraphs. Other lines still give the
  old answer:
  - `05_test/CONTEXT.md:25` says "fix every Observed bug". Lines 33 and 42 say almost the same for rounds
    2 and 3. A finding on an input never seen, or a harm finding, would be fixed without asking you.
  - `05_test/CONTEXT.md:42-44` sends a blocker at round 3 back, also on an input never seen.
  - `05_test/CONTEXT.md:84-86` and `97-99`, and `GLOSSARY.md:255-258`, say that lost data under misuse is
    a bug. The first example of misuse is an argument outside the usage line, which is an input outside
    the range.
- Before: no bullet in the spec covers these lines.
- After: add this bullet under `05_test/CONTEXT.md` in `spec.md`, and name the glossary's `Observed` with
  it: "Wherever these files say a finding is fixed or is a bug, its label comes first. `Not seen`, and harm
  with any label, go to the person, also at round 3, where such a blocker does not send the drop back by
  itself. `Outside` is `Theoretical`, also where it loses data. Misuse that is not about an input stays as
  it is." Add `every Observed` and `under misuse` to the search at `plan.md:39-40`.
- Cases tried:
  - Input seen, a bad error message: fixed without asking. Correct.
  - Input seen, a wrong result with no message: you are asked. Correct (`intent.md:44-45`).
  - Input never seen, a shown bug: you are asked. Correct.
  - Input outside the range, data lost: `Theoretical`, and you are asked. Correct (`intent.md:89`).
  - A person skips the hook and a live system is written with no message: still a bug. Correct.
  - Round 3, a blocker on an input never seen: you are asked, with no forced return. Correct
    (`intent.md:95`).
- What needs the change: decisions at `intent.md:40`, `44-45` and `89`.
- Your decision: no.

### Design: unclear or incomplete

**2. The value just outside the range has two answers.**

- Where: `intent.md:32-33` against `intent.md:41`, and `spec.md:18` against `spec.md:26`.
- What is wrong: a test must show that 121 is refused. A review that finds 121 accepted is about an input
  outside the range, so it gets "no code, no test".
- Before: "`Outside` | The range does not allow it | Class `Theoretical`: one row, no code, no test".
- After (recommended), in the spec and the intent: "`Outside` is a value further out than the one just
  outside each end. That one value must be refused, and a finding that it is not is triaged by class."
- Cases tried, for an age of 0 to 120:
  - 121 is accepted: a bug by class. Correct.
  - -1 is accepted: a bug by class. Correct.
  - 5,000 is accepted: `Outside`, one row. Correct.
  - 5,000 causes a crash: `Outside`, and you are asked under the harm rule. Correct.
  - A name must be letters only, so there are no ends: one value the rule refuses is the test. A digit that
    is accepted is a bug. For such a rule, say "one value the rule refuses" in place of "just outside each
    end".
- What needs the change: the two decisions named above.
- Your decision: yes.

**3. "Input" means two different things.**

- Where: `spec.md:11-12`, against `01_intent/CONTEXT.md:25-28`, `01_intent/references/intent.md:20-21`,
  `03_plan/references/audit-steps.md:14` and `03_plan/references/playbook-scale.md:17`.
- What is wrong: the spec counts settings and what another program returns. The four other places count
  only what a person types or a file supplies. The spec and plan do not change that wording, and do not
  name `playbook-scale.md` at all.
- Before: "input that a person types or a file supplies".
- After: add to `spec.md` that these four places use "input, as `CONTEXT.md` defines it". Add
  `playbook-scale.md` to `spec.md` and `plan.md`.
- Cases tried: an error message from git is an input. A setting in `flow.json` is an input. A temporary file
  that the change writes and reads back is not. All three are correct.
- What needs the change: "each input the change reads" (`intent.md:30`), and one rule in one place
  (`intent.md:64`).
- Your decision: no.

**4. Nothing says what to write for an input that was never seen.**

- Where: `spec.md:14`, `spec.md:42-43`.
- What is wrong: the intent must say where each input was seen. A new input, such as a new command
  argument, has not been seen. An agent could leave the place empty or name a test.
- Before: "what is allowed for each input, and where that was seen".
- After: "what is allowed for each input, and where it was seen in real use, or `not seen yet`".
- Cases tried: seen in a sign-up form, so name the form. A new argument, so `not seen yet`. A value found
  only in a test made for it, so `not seen yet`. All three are correct.
- What needs the change: `intent.md:30-31` and the label at `intent.md:40`.
- Your decision: yes. It means findings on a new input come to you until it is seen.

**5. A drop that is already open when a project updates has no range.**

- Where: `plan.md:50-51`.
- What is wrong: the plan covers the missing `Input` column. It does not cover an `intent.md` with no
  `## Valid input`, or one that does not say where inputs were seen. Reviews must be given the range.
- Before: "The agent adds the column at its next round."
- After: add "Where `intent.md` has no range for an input the change reads, the agent writes it with the
  person before the next review."
- Cases tried: an open drop that reads a file and has no section, so the range is written first. An open
  drop that reads no input, so nothing is asked. An open drop with ranges but no places seen, so the places
  are added with you. All three are correct.
- What needs the change: "Every review is given the range" (`intent.md:34`).
- Your decision: no.

### Style: small fixes

**6. The spec offers a fourth choice.** `intent.md:55` gives three: fix it, leave it, or promise less.
`spec.md:54` adds "send the drop back". Nothing asked for it. Recommended: add it to the intent, so you
keep the option. Your decision: yes.

**7. Two labels have two names.** `intent.md:40-41` says "In range, not seen" and "Outside the range".
`spec.md:25-26` says "Not seen" and "Outside". Use the short names in both. No decision needed.

**8. One paragraph, not two.** `spec.md:60` says "the two paragraphs" of `README.md`. Both subjects are in
one paragraph, lines 34-36. No decision needed.

**9. The list of affected files is short.** `intent.md:64-74` does not name `README.md`,
`04_build/CONTEXT.md` or `05_test/references/test.md`, which the spec changes. No decision needed.

### Fine as it stands

- The harm rule wins over "Seen". The agent will ask you about real faults that it fixes today without
  asking, such as a wrong result with no message. `intent.md:44-45` says so plainly.
- The three problems in the intent match the current rules (`05_test/CONTEXT.md:83-95`, `60-66`, `68-71`).
- No script reads the findings table. The proof runner reads only `## Proof`.
- The plugin is at version 1.9.1 now, and the version rises in the first step (record 0015).
- What the intent says about the post office entry is true.

### Not checked

- What the intent says about drop-001's passes, rounds and returns. The auditor does not read other drops.
- The full text of drop-001's submodule, closed-folder and long-number findings. The documents give one line
  on each and do not say where to read more.
- The plain copies.

## Decisions for the person

| # | Question | Options | Recommended | Finding |
| --- | --- | --- | --- | --- |
| 1 | A review finds that the value just outside the range is accepted. Is that a bug? | (a) Yes, and "outside" means further out. (b) No, it gets one row, and the test of that value goes | (a) | 2 |
| 2 | What does the intent say for an input that was never seen? | (a) `not seen yet`, and its findings come to you. (b) A test or a document counts as seen | (a) | 4 |
| 3 | Do you keep "send the drop back" as a fourth choice? | (a) Yes, add it to the intent. (b) No, take it out of the spec | (a) | 6 |

## Fixes applied

None yet.
