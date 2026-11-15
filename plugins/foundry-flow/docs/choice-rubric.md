# Choice rubric

Read whenever a stage needs a choice between two or more options that no recorded rule answers in
full, whether a rule in [RULES.md](../RULES.md) or a settled ruling in the project's
`FLOW-RULES.md`. A ruling that answers the question in full settles it before any scoring. The
rubric decides the choice when its lead is clear; otherwise the choice becomes a decision request
([RULES.md](../RULES.md) rule 7).

**Score every option out of 100 points** on the six criteria below. Each point an option gets cites
its source: a recorded rule, a run, a test, the code as it is. Never the scorer's guess; a point with
no source is not given. Show each option's points and its share of all the options' points
together, such as "90 points (50%)".

## Criteria

| # | Criterion | Points | How it is scored | Why this weight |
|---|---|---|---|---|
| 1 | Evidence behind the option | 25 | 25 when the facts behind it are observed or reproduced; 0 when reasoned | Only a shown fact can decide (rule 10) |
| 2 | Matches what the project already does | 25 | 25 when it follows a design the project already settled, or keeps today's behaviour where the spec does not ask for a change | A second way of doing the same thing is a cost every later reader pays |
| 3 | Can be undone | 15 | 15 when a revert undoes it cleanly | A wrong choice that reverts cleanly costs little |
| 4 | Smallest change that meets the need | 15 | 15 for the smallest option that meets the need | Each extra piece is more to test and review |
| 5 | A test can show it | 10 | 10 when a failing test can show it | It separates options only when one cannot be tested |
| 6 | Partial match to a settled ruling | 10 | 10 when a ruling in `FLOW-RULES.md` covers part of the question | A full match is settled before scoring, so this counts only a partial one |

## Worked example

A new check's output, with three options: A follows the design the project's other checks use, B
is a new design, C keeps today's output. Each cell is the points that criterion gives; the share is
the option's points over all three options' points (180).

| Option | Evidence | Matches | Undone | Smallest | Test | Ruling | Points | Share |
|---|---|---|---|---|---|---|---|---|
| A, follow the other checks | 25 | 25 | 15 | 15 | 10 | 0 | 90 | 50% |
| B, a new design | 25 | 0 | 15 | 0 | 10 | 0 | 50 | 28% |
| C, keep today's output | 25 | 0 | 15 | 0 | 0 | 0 | 40 | 22% |

## The bar

The top option is applied without asking only when all of these hold: it scores 85 points or more;
it leads the next option by 20 points or more; the facts behind it are observed or reproduced, never
reasoned; and the work is not High-risk ([RULES.md](../RULES.md) rule 3), and the choice is not a
product judgement (rule 6). In the example, A scores 90 points and leads B by 40, so A is applied. A
top option of 84 points is not applied, whatever its lead; nor is one of 90 points with a lead of 19.

Below the bar, the choice becomes a decision request (rule 7), and the request shows each option's
points and share.

## The record

A choice the rubric applied is written as one line in the run's `RUN.md`, under the stage that made
it:

```
Decided by the rubric: <option> (NN points) over <next> (MM points); evidence: <observed or reproduced> (<where it was seen>)
```

The example's line:

```
Decided by the rubric: follow the other checks (90 points) over a new design (50 points); evidence: reproduced (the run that showed today's output)
```

The technical lead is told of every such line at the next approval the tier keeps, so no choice made
without asking goes unseen.
