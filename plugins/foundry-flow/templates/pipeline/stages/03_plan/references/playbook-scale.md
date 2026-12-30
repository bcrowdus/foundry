# Playbook audit scale

The handoff tests an audit scores, after the AI-native SDLC Playbook. Results: `Pass`, `Partly`,
`Fail`, `no spec` where Spec was skipped, or `no input` for row 9. Row 7 is two counts, never a pass
or fail. Row 9 is this pipeline's own, not the Playbook's.

| # | Handoff | Test |
| --- | --- | --- |
| 1 | Intent | Says what is wanted, why, the constraints, what is affected and the open questions |
| 2 | Intent to spec | The spec solves the stated problem; each open question is answered or carried forward |
| 3 | Concerns | The spec, or the plan without one, flags each rule or decision record it cannot satisfy |
| 4 | Spec to plan | The plan names the files, the order and the tests that prove it |
| 5 | Plan risks | The plan says what could break, the riskiest step and the options turned down |
| 6 | An outsider can build it | An engineer who never saw the conversation could build from these documents |
| 7 | Rework | Commits that change the body of `intent.md` after the first spec commit; commits to `spec.md` after the first plan commit |
| 8 | Claims about the code | Every function, line and behaviour the documents state about existing code is opened and true |
| 9 | Expected inputs | For each input the change reads, the documents say what goes in and what should come out, and settle each edge case tried that is likely or could do serious harm |

## Verdict

The first line that holds wins:

1. `Back to grilling`: fixing a finding would change a decision the person made. Adding an exception
   to a decision changes it.
2. `Fix first`: any other correctness or design finding.
3. `Ready for Build`: only style findings, or none.
