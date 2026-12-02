# 01_plan — what is wanted, written down as intent.md

One job: turn what someone asked for into a short, plain statement of the problem and the outcome
wanted, before anyone designs anything. The `intent-writer` agent does it.

## Inputs

- The run's `RUN.md`: the request in the words of the person who asked, and the tracker link, if
  there is one
- The tracker item, if `RUN.md` links one
- The project's `CLAUDE.md`, foundry-flow's `RULES.md`, and the project's `FLOW-RULES.md`
- If the project's `CLAUDE.md` declares a brain: what the brain knows about this area
- The intent template, `intent.md`, which ships with the framework

**Do not load** the code or earlier runs. This stage says what is wanted, not how to build it.

## Process

1. **Ask what the request leaves open**, one question at a time, of the person who asked: what is in
   scope and what is not, who and what it affects, the limits it must work within, and how they
   will know it worked. Take every answer the request already gives; ask only for the rest.
2. **Write `01_plan/intent.md`** from the template, with its five sections: Problem, Proposed
   outcome, Affected users and systems, Constraints, Open questions. Plain words, written for the
   product owner, who reads it without this conversation. No design: no file names, no technical
   approach.
3. **Check it the way a cold reader would** (rule 11). Put it through foundry-productivity's
   writer, humanizer and checker: a second agent that reads only the finished file lists what a
   reader would stop at, and one round fixes what it lists. `intent.md` is written for the product
   owner throughout, so it needs no separate `## Summary`.
4. **Offer it to the product owner**, and correct it until it says what they meant.
5. **Settle the open questions.** Each one is answered in the file, marked "for Design" where
   designing is what will answer it, or marked "to fetch" where only a person can get the answer
   (a file, a reading, a command run on a machine the agent cannot reach): say what is needed, who
   fetches it, and the first stage that needs it. Designing does not answer a "to fetch" question,
   so it is never marked "for Design".
6. **Record and commit.** Write the stage 01 row in `RUN.md`, then commit `intent.md` and `RUN.md`
   by explicit path (rule 8).

## Outputs

- `runs/<run>/01_plan/intent.md`
- `runs/<run>/RUN.md`: the stage 01 row

## Gate

- `intent.md` has all five section headings, each with something under it.
- Every open question is answered, marked "for Design", or marked "to fetch" with who fetches it
  and the stage that needs it.
- `intent.md` and `RUN.md` are committed: the commit is named in the stage 01 row.

## Human check

The product owner reads `intent.md` and corrects it until it says what they meant. This is not an
approval stop at any tier (rule 4): once the corrections are in, the flow runs on to Design. The
product owner's last word on the outcome is at the production approval (rule 5).

## On stop

- **The person who asked cannot answer a question that decides the scope.** Write it in `RUN.md` as
  a decision request (rule 7), and stop until they answer.
- **The request is really two pieces of work.** Stop and propose two runs, each with its own
  request, rather than one `intent.md` covering both.
- **The request already looks High-risk** (rule 3). Say so under Constraints, in plain words, and go
  on: Design classifies the risk and sets the tier.
