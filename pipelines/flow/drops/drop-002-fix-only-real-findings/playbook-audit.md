# Playbook audit: drop-002-fix-only-real-findings

Audited: commit `743b1a9`, status Planned, 2026-12-30. Documents: `intent.md`, `spec.md`, `plan.md`,
decision record 0016 (proposed).

## Verdict

**Back to grilling.** The documents give two answers for a serious finding on a value that was never seen
and does no harm: the agent decides it, or you do. To settle it, one of your decisions must get an
exception. Plan step 6 is not built yet, so this can be settled before it is written.

## Scale

| # | Handoff | Result | Source (file:line) |
| --- | --- | --- | --- |
| 1 | Intent | Pass | `intent.md:10-24`, `:64-84`, `:119-121` |
| 2 | Intent to spec | Pass. The spec solves the problem, and no question is open | `spec.md:9-48`, `:104-106` |
| 3 | Concerns | Pass. No accepted record or locked rule is broken | `spec.md:100-102` |
| 4 | Spec to plan | Partly. One test is out of date and one cannot pass (findings 4 and 5) | `plan.md:45-49` |
| 5 | Plan risks | Pass | `plan.md:55-69` |
| 6 | An outsider can build it | Partly. They would have to choose between two answers (finding 1) | `spec.md:29`, `:70-77` |
| 7 | Rework | 9 and 7 (see *Rework*) | |
| 8 | Claims about the code | Pass for what was opened | `intent.md:21-24`, `spec.md:7`, `:92`, `plan.md:63-64` |
| 9 | Valid input | Pass. All three examples are settled (see *Fine as it stands*) | `spec.md:14-16`, `:65-67` |

## How each decision carries through

| # | Intent decision | Spec | Plan step | Done-when box |
| --- | --- | --- | --- | --- |
| 1 | Three changes are one drop (`intent.md:93`) | whole spec | 1-6 | 1 |
| 2 | Valid input is written, with where it was seen (`:30`) | `:14-16`, `:55-56` | 2 | 1 |
| 3 | Tests use values in the range and at its edge (`:33`) | `:18-19` | 2 | 1 |
| 4 | Every review is given the range (`:35`) | `:62-63` | 3 | 1 |
| 5 | The label decides what happens, one table with `Edge` (`:36-44`, `:111`) | `:21-30` | 3, 5, 6 | 1 |
| 6 | The agent decides `Outside` and says why (`:49`, `:96`) | `:44-45` | 1, 5 | 1 |
| 7 | A crash or lost data outside the range goes to you (`:94`) | `:30` | 5 | 1, 2 |
| 8 | What a plugin's documents allow is in range (`:98`) | `:15` | 1 | 1 |
| 9 | drop-001's three findings get code only on your yes, or listed (`:99`, `:126`) | `:110-111`, out of date | 3, out of date | 2. Stops partway (finding 4) |
| 10 | Harm comes to you only from never-seen or outside input (`:109`) | `:32-33`, `:116` | 5 | 1 |
| 11 | A serious repeat on a never-seen value does not force a return (`:58`, `:100`) | `:74-77` | 3, 6 | 1. Two answers (finding 1) |
| 12 | The agent decides harmless never-seen findings. A new input counts as seen (`:113`) | `:29`, `:35-41` | 6 | 1 |
| 13 | The agent decides small findings (`:116`) | `:38-40`, `:78-82` | 6 | 1 |
| 14 | You are asked before a fix adds a promise (`:61`) | `:83-84` | 3 | 1 |
| 15 | A wrong range is corrected first. A promise too wide is made smaller (`:51`, `:54`) | `:46-47` | 1, 2 | 1 |
| 16 | A new fault on real input is at least major (`:53`) | `:69` | 3 | 1 |

## Rework

| # | Count | Commits |
| --- | --- | --- |
| 7a | 9 commits changed the body of `intent.md` after the first spec commit | `2cff246`, `0673998`, `4379942`, `b8b246f`, `6b3d5b7`, `1212b22`, `7c11c54`, `c1deea0`, `4ed5df2` |
| 7b | 7 commits changed `spec.md` after the first plan commit | `4379942`, `b8b246f`, `6b3d5b7`, `1212b22`, `7c11c54`, `c1deea0`, `4ed5df2` |

## Findings

### Correctness: would make the code wrong

**1. A serious, harmless finding on a never-seen value has two owners.**

- Where: `intent.md:43` against `:58-59`; `spec.md:29` and `:35-36` against `:70-77`.
- What is wrong: the table says the agent decides every harmless `Not seen` finding. But three other lines
  give it to you. A serious repeat that "would be fixed" is your choice. At round 3, a `Not seen` blocker
  is your choice, with or without harm. At round 2, a major one "stops Test and is put to the person".
  An example: ages 0 to 120 are allowed, only 18 to 90 are in use, and age 5 is refused with a message. No
  harm is done, but it is a wrong result, so it can be a blocker.
- Before (`spec.md:70`): "a blocker labelled `Not seen`, or `Outside` with harm, does not send the drop
  back by itself. The person chooses".
- After (recommended), added to the rule in `spec.md`: "A harmless finding labelled `Not seen` is the
  agent's at every level and in every round. It does not stop Test, send the drop back or make round 3
  due." Then `spec.md:70` reads "a blocker with harm, labelled `Not seen` or `Outside`", `intent.md:59`
  reads "for one on a value never seen that does harm, the person chooses", and record 0016 matches.
- Cases tried (ages 0 to 120, 18 to 90 in use):

  | Case | Result under the new wording |
  | --- | --- |
  | Age 5 refused with a message, major, round 1 | Agent decides, and lists it |
  | The same, a blocker, repeated at round 2 | Agent decides. No return |
  | Age 5 accepted but the total is wrong with no message | Harm: you decide |
  | Age 40 refused with a message, major, repeated | `Seen`: back to Spec |
  | Age 121 accepted, major, repeated | `Edge`: back to Spec |
  | Age 500 causes a crash, repeated | `Outside` with harm: you decide, no forced return |

- What needs the change: decisions 11 and 12.
- Needs your decision: yes.

**2. Two places that will become wrong are not on the change list.**

- Where: `spec.md:88-91`; `plan.md:52-53`. The text is in `plugins/foundry-flow/README.md:29-31` and
  `templates/pipeline/GLOSSARY.md:279-281`.
- What is wrong: the README says that where round 2 "finds real bugs, you are asked" about a third round.
  The new rule offers it only after a major or blocker bug. The glossary says of every `Choice` that "The
  person decides". Small ones become the agent's. The spec names only one other README paragraph, and only
  `Triage`, `Observed` and `Theoretical` in the glossary.
- Before: "Where the second finds real bugs, you are asked whether to run a third".
- After: "Where the second finds a major or blocker bug and its fix changes code, you are asked whether to
  run a third". For `Choice`: "The person decides whether to change it, except a minor one, which the agent
  decides". Add both to `spec.md`, *What changes*.
- Cases tried: a minor bug at round 2 (not offered: correct); a major one fixed in code (offered); a minor
  `Choice` (agent); a major `Choice` (you); a minor `Choice` that does harm on a never-seen value (you,
  through *What can really happen*, which the glossary entry for `Input label` already points to).
- What needs the change: decision 13.
- Needs your decision: no.

### Design: unclear or incomplete

**3. Some fixes must have a failing test where no test can exist.**

- Where: `spec.md:36` and `:42-43`.
- What is wrong: "A fix is made with a test that fails first." The agent now decides small findings on
  wording and documents too. No test can fail for those, so the rule would block the fix.
- Before: "A fix is made with a test that fails first."
- After, in both places: "A fix is made with a test that fails first, where a test can show the fault."
- Cases tried: a typo in the README (fixed with no test); age 121 accepted (a test can show it, so it is
  required); a missing test where the code is right (there is no fault to show, so the new test may pass at
  once, as the class `Untested` already says).
- What needs the change: decisions 12 and 13.
- Needs your decision: no.

**4. The test for plan step 3 still uses the old rule.**

- Where: `plan.md:45-46`; also the old note at `spec.md:110-111`.
- What is wrong: the plan says that none of drop-001's three findings "gets code without the person's yes".
  Since then you gave harmless never-seen findings to the agent. `intent.md:126-128` was changed; the plan
  was not.
- Before: "none gets code without the person's yes".
- After: "any code for them is on the person's yes or listed in the summary with why". Mark the note in
  the spec as replaced by the 2026-12-30 decision made at Build's end.
- Cases tried: a harmless never-seen one that the agent fixes and lists (passes); one that crashes on a
  never-seen value (passes only if you said yes); a harmless one further out (one row, no code); one fixed
  by the agent and not listed (fails).
- What needs the change: decision 9.
- Needs your decision: no.

**5. The test for plan step 6 cannot pass, and it leaves out blockers.**

- Where: `plan.md:48-49`.
- What is wrong: "Each gets exactly one of fixed, asked or listed." A finding the agent fixes is also
  listed. An `Outside` one with no harm is none of the three. Blockers are not walked, and that is where
  finding 1 is.
- Before: "minor and major, in rounds 1, 2 and 3: each gets exactly one of fixed, asked or listed".
- After: "minor, major and blocker, in rounds 1, 2 and 3: each gets exactly one answer to who decides (the
  rule, the agent or the person) and to whether the drop goes back".
- Cases tried: a harmless never-seen one the agent fixes (agent, no return); a harmless `Outside` one
  (rule, no return); a serious `Seen` repeat (rule, goes back); the blocker of finding 1 (fails today, and
  passes after finding 1 is fixed).
- What needs the change: decisions 11 and 13.
- Needs your decision: no.

### Style: small fixes

**6. The intent counts four labels.** Where: `intent.md:75`. There are five since `Edge` was added. Before:
"the four labels". After: "the five labels". Needs your decision: no.

**7. The rule says the same thing twice.** Where: `spec.md:27` and `:41`. The `Seen` row and the line "A new
input" both say that a `not seen yet` input counts as seen. The rule is meant to be written once. After:
remove the line at `:41`, and keep the row, adding to it "(a new input)". Needs your decision: no.

### Fine as it stands

- Valid input, three examples. An empty `## Valid input`, or one with the template text left in, counts as
  no range, and the agent writes it with you (`spec.md:65-66`). An input with no place where it was seen is
  settled the same way (`05_test/CONTEXT.md:22-23` in the plugin's template). An old `test.md` with no
  `Input` column gets one (`spec.md:67`).
- "Round 3 is offered only after a serious bug" is in the spec and plan but not in the intent's outcome.
  The note at `spec.md:124-126` says you signed it off.
- A minor failed rubric rule that the agent leaves at round 2 still fails the audit, so it comes back to
  you under the current Test contract.
- The claims about today's released Test rules (a second finding goes to Spec at any size; a new promise is
  reported afterwards) are true. No script reads the findings table. The version on `origin/main` is 1.9.1.

### Not checked

- What happened in drop-001 (`intent.md:12-24`, `:71-72`). The audit does not read other drops.
- The plain copies.
- The repository's gate and tests were not run.

## Decisions for the person

| # | Question | Options | Recommended | Finding |
| --- | --- | --- | --- | --- |
| 1 | A value is allowed but never seen, and a serious finding on it does no harm, such as a correct value refused with a message. Who decides? | A: the agent, at every level and round, and lists it. B: you, where it is major or a blocker | A. It fits your aim of fewer findings coming back to you. The risk: the agent may leave a wrong refusal in place, and you see it only in the summary | 1 |

## Fixes applied
