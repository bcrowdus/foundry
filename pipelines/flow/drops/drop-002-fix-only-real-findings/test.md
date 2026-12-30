# Test: fix only what can really happen

## Reviews

Two rounds, and a third only on the person's yes. Their answer is written here: `Round 3: yes`,
`no` or `not offered`. Findings are ordered by class, then level (blocker, major, minor).

Round 3: not offered

### Round 1 (2026-12-30)

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 8 findings |
| `code-review` | medium | 8 findings |
| `mattpocock-skills:code-review` | none | standards and spec agents, merged below |

| # | Finding | What is wrong | Input | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Outside harm | Harm from an Outside input was both asked about and given no fix | No input | Observed | major | no, read in the text | Two answers | Fixed in `25fd525` | all three | `05_test/CONTEXT.md` |
| 2 | No label | The value just outside and faults with no input fit no label | No input | Observed | major | no, read in the text | Two answers | Fixed in `b8b246f`, not fully: round 2 | fresh, code-review | `templates/pipeline/CONTEXT.md` |
| 3 | Harm blocker | A harm blocker met the repeat rule and round 3 with two answers | No input | Observed | major | no, read in the text | Two answers | Fixed in `d28948f` | fresh, code-review, spec | `05_test/CONTEXT.md` |
| 4 | Glossary | `Triage` was not updated, as the spec requires | No input | Observed | major | no, read in the text | Old rule read | Fixed in `9539205` | fresh, code-review, spec | `GLOSSARY.md` |
| 5 | README | It misstated what gets no code and what forces a return | No input | Observed | minor | no, read in the text | Wrong expectation | Fixed in `af3a5c4` | all three | `README.md` |
| 6 | Pointer for a range | Reviews could be given only a pointer; a later round could miss the range | No input | Observed | minor | no, read in the text | Review without a range | Fixed in `7f73104` | fresh, code-review, spec | `05_test/CONTEXT.md` |
| 7 | Input column | An older `test.md` would get no column | No input | Observed | minor | no, read in the text | Labels not recorded | Fixed in `7ac5a69`, not fully: round 2 | code-review | `05_test/CONTEXT.md` |
| 8 | Auditor path | The auditor was not told where input is defined | No input | Observed | minor | no, read in the text | Own idea of input | Fixed in `31c23e5` | code-review, standards | `audit-steps.md` |
| 9 | Asked too often | Every silent wrong result went to the person, on ordinary input too | No input | Choice | major | no | Many questions | The person chose to narrow it: `6b3d5b7` | fresh | `templates/pipeline/CONTEXT.md` |
| 10 | All not seen | For a new feature every finding about an input goes to the person | No input | Choice | minor | no | Many questions | Left: follows the spec | fresh | `templates/pipeline/CONTEXT.md` |
| 11 | Rule repeated | Test restates parts of the rule in `CONTEXT.md` | No input | Choice | minor | no | Copies can differ | To the new Spec | fresh, standards | `05_test/CONTEXT.md` |
| 12 | Additions | "A test made for it is not real use", and the audit checks where seen | No input | Choice | minor | no | None | Left: clarifies the intent | spec | `templates/pipeline/CONTEXT.md` |
| 13 | Audit row 9 | It does not score where an input was seen | No input | Choice | minor | no | None expected | Left | fresh | `playbook-scale.md` |
| 14 | Summary | The human check does not repeat what the summary names | No input | Note | minor | no | None | Dropped: `CONTEXT.md` says it | fresh | `05_test/CONTEXT.md` |
| 15 | Term | "Range" also names lists in Build | No input | Note | minor | no | None | Dropped | standards | `GLOSSARY.md` |

### Round 2 (2026-12-30), over `bf48f99..6b3d5b7`

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 7 findings |
| `code-review` | medium | 7 findings |
| `mattpocock-skills:code-review` | none | 4 spec and 4 standards findings |

| # | Finding | What is wrong | Input | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Round 3 and Outside harm | The exception names only `Not seen`, and the fix list leaves out a chosen Outside finding | No input | Observed | major | no, read in the text | Two answers | To Spec | all three | `05_test/CONTEXT.md` |
| 2 | Rules with no ends | A refused value has no label | No input | Observed | major | no, read in the text | Two answers | To Spec | fresh, code-review | `templates/pipeline/CONTEXT.md` |
| 3 | Chosen fix | Rounds 1 and 2 do not list a chosen Outside finding among the fixes | No input | Observed | major | no, read in the text | An approved fix skipped | To Spec | code-review | `05_test/CONTEXT.md` |
| 4 | Outside and Edge | "Outside the range" also reads as including the value just outside | No input | Observed | minor | no, read in the text | Two answers | To Spec | fresh | `templates/pipeline/CONTEXT.md` |
| 5 | `No input` wording | Its first clause also fits a value never seen | No input | Observed | minor | no, read in the text | Wrong label | To Spec | fresh, standards | `templates/pipeline/CONTEXT.md` |
| 6 | Glossary | `Triage` reads as the wider harm rule; `Theoretical` lacks the harm exception | No input | Observed | minor | no, read in the text | Old rule read | To Spec | fresh, spec | `GLOSSARY.md` |
| 7 | README | It leaves out some cases that force a return | No input | Observed | minor | no, read in the text | Wrong expectation | To Spec | all three | `README.md` |
| 8 | Input column | It is added only where the drop went back | No input | Observed | minor | no, read in the text | Labels not recorded | To Spec | fresh, code-review | `05_test/CONTEXT.md` |
| 9 | Next review | "Before the next review" can read as after round 1 | No input | Observed | minor | no, read in the text | Review without a range | To Spec | code-review | `05_test/CONTEXT.md` |
| 10 | Plain copies | They define Outside and `No input` differently from the originals | No input | Observed | minor | no, read in the text | The person misreads | Fixed with the new Spec | code-review | `spec-plain.md` |
| 11 | Spec additions | Three clarifications were not written into the spec | No input | Choice | minor | no | Spec and text differ | Fixed with the new Spec | spec | `05_test/CONTEXT.md` |

Round 2 found repeat bugs in rules that round 1 fixed, so the drop went back to Spec.

### Round 1 (2026-12-30, second pass)

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 7 findings and 6 set aside |
| `code-review` | medium | 3 findings |
| `mattpocock-skills:code-review` | none | 7 spec and 5 standards findings |

| # | Finding | What is wrong | Input | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Round 2 fix list | Fixes in round 2 were listed only under the answer "fix", so a round that did not stop skipped them | No input | Observed | major | no, read in the text | Approved or required fixes skipped | Fixed in `969259a` | code-review, spec | `05_test/CONTEXT.md` |
| 2 | Refused value, no label | A value of the wrong kind, such as "abc" for an age, fits no row of the table | No input | Observed | major | no, read in the text | No answer | You chose `Outside`; fixed in this commit's `drop-002 fix:` for wrong-kind values | fresh | `templates/pipeline/CONTEXT.md` |
| 3 | Minor bug at round 2 | The list of small findings left it out, so the agent both had to fix it and could leave it | No input | Observed | major | no, read in the text | Two answers | Fixed in `a0db6f4` and `d8854a8` | fresh, code-review, spec | `templates/pipeline/CONTEXT.md` |
| 4 | Minor repeat with harm | The repeat rule gave it to the agent without the harm exception | No input | Observed | minor | no, read in the text | The person not asked | Fixed in `632e917` and `d8854a8` | code-review, spec | `05_test/CONTEXT.md` |
| 5 | Harmless Outside repeat | The repeat rule let the agent fix what the table gives no code | No input | Observed | minor | no, read in the text | Two answers | Fixed in `a0db6f4` | fresh | `templates/pipeline/CONTEXT.md` |
| 6 | Agent decides Outside | The heading read as the agent deciding what happens, against the table | No input | Observed | minor | no, read in the text | Two answers | Fixed in `5202429` | standards | `templates/pipeline/CONTEXT.md` |
| 7 | Missing range | "Before any further review" could be read as after round 1 | No input | Observed | minor | no, read in the text | Review without a range | Fixed in `8241813` | fresh | `05_test/CONTEXT.md` |
| 8 | Glossary and misuse | Lost data under misuse counted as a bug in one place and not the other | No input | Observed | minor | no, read in the text | Two answers | Fixed in `77173dd` | fresh | `GLOSSARY.md` |
| 9 | README | It left out your choice on other repeats, minor round 2 bugs and refused values | No input | Observed | minor | no, read in the text | Wrong expectation | Fixed in `d8854a8` | fresh, code-review, spec | `README.md` |
| 10 | Repeated outcomes | Test restates some outcomes of the table and the fix list three times | No input | Choice | minor | no, read in the text | Copies can differ | Left: the spec asks for most of these lines | fresh, standards, spec | `05_test/CONTEXT.md` |
| 11 | Round 3 and Outside harm | A chosen fix for harm from an Outside value, or a major Choice fix, gets no round 3 | No input | Choice | minor | no, read in the text | Unreviewed code | Left: follows the spec | fresh | `05_test/CONTEXT.md` |
| 12 | Outside repeat | An Outside finding is Theoretical, so it is never counted as a repeat | No input | Choice | minor | no, read in the text | None: harm already comes to you | Left | spec | `05_test/CONTEXT.md` |
| 13 | Choices at round 3 | A blocker offers three choices, a repeat four | No input | Choice | minor | no, read in the text | One choice not named | Left: follows the spec | fresh | `05_test/CONTEXT.md` |
| 14 | Security message | Harm does not include a security exposure that prints a message | No input | Choice | minor | no, read in the text | Covered by the locked rule on high-risk actions | Left: you chose the harm list | fresh | `templates/pipeline/CONTEXT.md` |
| 15 | Rubric Fail left | The agent may leave a failed rubric rule on a never-seen value | No input | Choice | minor | no, read in the text | Audit stays at Fail | Left | fresh | `05_test/CONTEXT.md` |
| 16 | Fix refused | Nothing says what happens to a bug whose fix adds a promise you turn down | No input | Choice | minor | no, read in the text | Unsettled finding | Left | fresh | `05_test/CONTEXT.md` |
| 17 | Missing test | A missing test is labelled No input even for an Outside value | No input | Choice | minor | no, read in the text | An unneeded test | Left | fresh | `templates/pipeline/CONTEXT.md` |
| 18 | Label names | `Seen` and `Edge` also cover values their names do not suggest | No input | Choice | minor | no, read in the text | Misreading | Left: you chose the names | standards | `templates/pipeline/CONTEXT.md` |
| 19 | Where seen | Test also asks for a missing "where seen" | No input | Choice | minor | no, read in the text | None | Left: follows the intent | spec | `05_test/CONTEXT.md` |
| 20 | Set-aside minor | That a set-aside minor finding is the agent's follows from the class table only | No input | Choice | minor | no, read in the text | None | Left | spec | `05_test/CONTEXT.md` |
| 21 | Long paragraph | "The label comes first" covers several things | No input | Note | minor | no, read in the text | None | Dropped | standards | `05_test/CONTEXT.md` |

### Round 2 (2026-12-30, second pass), over `7c81dab..f833e5e`

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 6 findings |
| `code-review` | medium | 5 findings |
| `mattpocock-skills:code-review` | none | 4 spec and 4 standards findings |

| # | Finding | What is wrong | Input | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Audit and rules with no ends | The audit step drops any wrong-kind value, though for "letters only" the table calls it Edge | No input | Observed | major | no, read in the text | The audit misses a real gap | To Spec | all four | `audit-steps.md` |
| 2 | Promised refusal | A refusal the spec promises for a wrong-kind value is both a bug and Theoretical | No input | Observed | major | no, read in the text | Two answers | To Spec, with a question for you | fresh | `templates/pipeline/CONTEXT.md` |
| 3 | Spec copy of the rule | The spec no longer matches the rule the fixes wrote | No input | Observed | minor | no, read in the text | Later reviews judge by old text | To Spec | code-review, fresh, spec | `spec.md` |
| 4 | Repeat wording | The sentence on a harmless never-seen repeat reads as minor ones only | No input | Observed | minor | no, read in the text | Misreading | To Spec | fresh, code-review | `05_test/CONTEXT.md` |
| 5 | Glossary, two labels | A wrong-kind value on a rule with no ends reads as both Edge and Outside | No input | Observed | minor | no, read in the text | Two answers | To Spec | code-review | `GLOSSARY.md` |
| 6 | README repeat choice | It drops "that would be fixed", so it offers a choice the pipeline does not | No input | Observed | minor | no, read in the text | Wrong expectation | To Spec | fresh, spec, standards | `README.md` |
| 7 | Empty counted as wrong kind | The card named "abc" for this answer and "empty" for the other | No input | Choice | minor | no, read in the text | A blank value gets no code unless it does harm | For you: the spec names it | fresh, code-review | `templates/pipeline/CONTEXT.md` |
| 8 | Rubric Fail left | The agent may leave a minor failed rubric rule at round 2 | No input | Choice | minor | no, read in the text | Audit stays at Fail | Left | fresh | `05_test/CONTEXT.md` |
| 9 | Missing range sentence | Step 2 is hard to read and says one thing twice | No input | Note | minor | no, read in the text | None | Dropped | standards | `05_test/CONTEXT.md` |

### Round 1 (2026-12-30, third pass), over the whole change

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 6 findings |
| `code-review` | medium | 7 findings |
| `mattpocock-skills:code-review` | none | 7 spec and 4 standards points |

| # | Finding | What is wrong | Input | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Edge case after its fix | An edge-case fix written into the spec made the input expected, so it could stop Test and send the drop back | No input | Observed | major | no, read in the text | Two answers | Fixed in `9c719e8` | fresh, spec | `CONTEXT.md` |
| 2 | Security hole | Serious harm did not include a security hole, which only unexpected input would reach | No input | Choice | major | no, read in the text | The agent could leave one | You chose to add it: `0fd6c23` | code-review | `CONTEXT.md` |
| 3 | Expected defined twice | The glossary counted only what the intent states, and reviews got only that section | No input | Observed | minor | no, read in the text | Two answers | Fixed in `47692c4` and `f522f83` | fresh, code-review, spec | `GLOSSARY.md` |
| 4 | Pointer to the spec | The rule that the intent points to a spec rule was dropped, though the audit relies on it | No input | Observed | minor | no, read in the text | A rule stated twice | Fixed in `f522f83` | fresh, code-review, spec | `05_test/CONTEXT.md` |
| 5 | Edge rule at the audit | The edge-case rule read as covering the plan audit, which asks you about each gap | No input | Observed | minor | no, read in the text | Two answers | Fixed in `b9b3643` | fresh, spec | `CONTEXT.md` |
| 6 | README | It left out the edge exception to round 3 and said you are asked only about serious harm | No input | Observed | minor | no, read in the text | Wrong expectation | Fixed in `8a72d95` | fresh, code-review | `README.md` |
| 7 | Audit glossary entry | It still spoke of valid input | No input | Observed | minor | no, read in the text | Old rule read | Fixed in `7748136` | code-review | `GLOSSARY.md` |
| 8 | Minor bug at round 3 | A minor bug is the agent's at round 2 and fixed at round 3 | No input | Choice | minor | no, read in the text | Unreviewed small fix | Left: follows the spec | fresh, code-review | `05_test/CONTEXT.md` |
| 9 | Plugin documents | A project that is not a plugin reads "a plugin's documents allow" | No input | Choice | minor | no, read in the text | Fewer inputs counted as expected | Left: your decision's words | code-review, standards | `CONTEXT.md` |
| 10 | Rubric Fail left | The agent may leave a minor failed rubric rule at round 2 | No input | Choice | minor | no, read in the text | Audit stays at Fail | Left | fresh | `05_test/CONTEXT.md` |
| 11 | Repeated exception | Test repeats "other than an edge case", and "Due" has no glossary entry | No input | Note | minor | no, read in the text | None | Dropped | standards | `05_test/CONTEXT.md` |

### Round 2 (2026-12-30, third pass), over `6b6fb2c..c3a0127`

| Review | Effort | Result |
| --- | --- | --- |
| Fresh-context review | none | 3 findings |
| `code-review` | medium | 5 findings |
| `mattpocock-skills:code-review` | none | 2 spec and 4 standards points |

| # | Finding | What is wrong | Input | Class | Level | Reproduced | Impact | Decision | Reviewer | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Serious harm during Build | The words "at Test", added in round 1, leave no rule that asks you about a serious-harm edge case found while building | No input | Observed | major | no, read in the text | You might not be asked | You chose to fix it here: `drop-002 fix:` for Build and Test | code-review | `CONTEXT.md` |
| 2 | Plain spec | It lacks the two bullets the spec gained in round 1 | No input | Observed | minor | no, read in the text | You read less than the spec says | Fixed in the same commit | fresh | `spec-plain.md` |
| 3 | Signed-off wording | An input added after sign-off could read as an edge case; the line that lists it as expected settles it | No input | Choice | minor | no, read in the text | Misreading | Left | code-review | `CONTEXT.md` |
| 4 | Spec not given to reviews | A review may not get a spec rule the intent does not point to | No input | Choice | minor | no, read in the text | A wrong label | Left | code-review | `05_test/CONTEXT.md` |
| 5 | Security hole, expected input | It is named for edge cases, not in the list of unwritten promises | No input | Choice | minor | no, read in the text | Covered by the locked rule and the blocker level | Left | code-review | `05_test/CONTEXT.md` |
| 6 | Two additions | Reviews get the rule, and the intent points to a spec rule, with no spec line for either | No input | Choice | minor | no, read in the text | None | Left | spec | `05_test/CONTEXT.md` |
| 7 | README grammar | "could ... or opens a security hole" | No input | Note | minor | no, read in the text | Reads badly | Dropped | fresh, code-review, standards | `README.md` |
| 8 | Intent grammar | A doubled "or" | No input | Note | minor | no, read in the text | None | Dropped | fresh | `intent.md` |
| 9 | Wording and wrapping | One sentence is hard to parse and one line is not wrapped | No input | Note | minor | no, read in the text | None | Dropped | standards | `CONTEXT.md` |

Decided by the person, 2026-12-30: the released rule would send the drop back to Spec for finding 1, a
repeat. They overruled it this once, because the signed-off spec already states the rule. No round 3.

## Proof

Written by the proof runner for `drop-002` at commit `424cc62255bceb1e3ea396e555f741774d015fcd`, 2026-12-30T14:40Z.
Generated: edit only the `result:` line of a `manual:` box.

### 1. manual: the person reads the changed contracts and sees each outcome above, written in one place
- result: pass, the person, 2026-12-30: "All looks good"

### 2. manual: the person reads how drop-001's submodule, closed-folder and long-number findings would be treated under the new rules, and sees that each is an edge case: the person's where it could do serious harm, otherwise the agent's and listed with why
- result: pass, the person, 2026-12-30: "All looks good"

### 3. The repository's checks and tests pass: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
- command: `python3 scripts/validate_repo.py && python3 -m unittest discover -s tests`
- exit: 0

```text
plugin versions compared with origin/main at 33679ed
✔ repository structure checks passed
....................................................................................................s.................s.........s....
----------------------------------------------------------------------
Ran 133 tests in 110.435s

OK (skipped=3)
```
