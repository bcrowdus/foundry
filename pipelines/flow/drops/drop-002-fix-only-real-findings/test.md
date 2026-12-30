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

## Proof

Written by the proof runner.
