# 05_test: review the build, then write the proof

One job: review the committed build, fix what is observed, and prove every `## Done when` box.

## Inputs

- This drop: its commits since its branch left the main branch, `intent.md`, `spec.md` if any.
- Every drop: `references/test.md`, `../../CONTEXT.md`, `../../FLOW-RULES.md`.

Not the plain copies: the reviews and the proof work from the originals.

## Process

1. `status: Testing`; copy `references/test.md` to the drop as `test.md`. Where the drop already
   has one, because it went back, keep it: add this pass's rounds under `## Reviews`, below the
   earlier ones and above `## Proof`, with the date in each heading.
2. **Round 1**, over the whole change, on the committed build. Run one review by a reviewer in a
   fresh context, one that did not build it, against the spec (or intent) and the project's rules.
   It always runs and needs no plugin. Run with it each review that `FLOW-RULES.md`
   *Reviews at Test* marks `yes` and whose *When* holds, each in a context that did not build the
   change. Give every review the `## Valid input` of `intent.md`, and the spec rule it points to, in
   this and every later round. Before a review starts, write with the person any range for an input
   the change reads, and where it was seen, that `intent.md` lacks. In a drop already part way through
   Test, that is before its next review.
3. Under `## Reviews`, list each review with its effort level and its result. A listed review
   whose plugin is not there is `skipped, plugin not installed`, and the drop carries on. One
   whose *When* does not hold is `skipped`, with the reason.
4. **Triage** every finding (below) into the round's one table, adding an `Input` column where a
   table has none. Then fix every Observed bug that is not left to the person or the agent, every
   finding the person chooses to have fixed and every one the agent decides to fix, each with a test
   that fails first where a test can show the fault, and in its own commit, its message starting
   `drop-NNN fix:`. A fix that adds or changes a list or range is checked as *Lists and ranges* in
   `stages/04_build` says.
5. **Round 2**, only when round 1's fixes changed code or contracts (tests alone do not count): the
   same reviews, over the fix commits only. A rubric audit's Fail is run again either way (below).
   Triage into the round's own table. A major or blocker Observed bug found here stops Test: show
   the person the counts, and they choose to fix and go on, or to send the drop back to Build (or to
   Spec or Plan, when the design is wrong). *The same rule twice* (below) can take that choice away.
   A harmless one labelled `Not seen` does not stop Test. The agent fixes or leaves each minor one
   that is not left to the person, and lists it. Whether or not Test stopped, unless the drop is sent
   back, fix the Observed findings that are not left to the person or the agent, every finding the
   person chooses or the agent decides to fix, and any Untested one that is cheap or that a rubric
   rule needs.
6. **Round 3, only on the person's yes.** Offer it only when round 2 found a major or blocker Observed
   bug and fixing it changed code. A harmless one labelled `Not seen` does not count. Show what round 2 found, by class, say whether you recommend another look and
   why, and ask. Never start it without a yes, and **there is no round 4**.
   - It covers only the code that round 2's fixes changed, not the drop's documents.
   - It runs only Claude Code's `code-review`, at `low`, and `mattpocock-skills:code-review`, each
     where `FLOW-RULES.md` *Reviews at Test* marks it `yes` and its plugin is there. List a missing
     one as in the other rounds. Where neither can run, say so and do not offer the round.
   - Fix only the Observed findings, any finding the person chooses or the agent decides to fix, and any Untested one that is cheap or that a rubric rule needs. A blocker, or a finding
     that shows the design is wrong, is not fixed here: tell the person, and send the drop back to
     Build, Spec or Plan. *The label comes first* (below) changes this for some blockers
     on a value never seen or further out, and *The same rule twice* (below) holds here too.
   - Every finding left unfixed stays in its table in `test.md`, with the reason.
7. **The proof, last.** Commit everything, then run `python3 -m pipelines.flow.tools.proof drop-NNN`. A
   person fills each `manual:` box's `result:` line. Commit it. A later change outside the drop's
   documents makes the proof stale.
8. `status: Tested`; run the check.

**A rubric audit that said Fail runs again after the fix**, even where only tests changed. Every
such run is by a reviewer that did not make the fix, and grades each failed item again as well as
the fixes. Where round 2 or a later pass is about to run the audit, that run counts: give it the
failed items. Otherwise, once the fixes are committed and before the proof, run that audit alone and
list the result in the round's review table. This is not a new round. Triage what it finds into the
same round's table. Where it still fails, do not patch on: show the person what is left, and they
choose to fix it or to send the drop back. *The same rule twice* (below) can take the first choice
away. A fix they choose is followed by the same run again.

**The same rule twice.** A repeat finding is one that round 2 or 3 finds, as an Observed bug or as
a Choice finding that the person wants fixed, in a rule of behaviour that an earlier round's fix was
for, written down or not. So is one that an audit run again finds in a rule its Fail's fix was for.
Such a rule says, for example, what an input may be or what happens after a failure.

- A repeat finding that is a major or a blocker and is labelled `Seen`, `Edge` or `No input` is not patched
  again. Tell the person, and send the drop back to Spec (`../../CONTEXT.md` *Going back*).
- For any other major or blocker repeat that would be fixed, save a harmless one labelled
  `Not seen`, the person chooses: fix it, leave it, make the promise smaller, or send the drop back.
  Say what it affects and whether that can be undone.
- A minor repeat is the agent's, save one that does harm and is labelled `Not seen` or `Outside`.
  A harmless one labelled `Not seen` is the agent's too.

A drop sent back defines the rule in the spec, once. Where it is about input, `## Valid input` in
`intent.md` points to the spec and does not restate it; where each input was seen stays there. Prefer a rule for what is allowed to a list
of what is refused. A drop that skipped Spec gets one now.

**A fix that changes behaviour.** Where a fix would add behaviour that neither `intent.md` nor
`spec.md` states (a new refusal, say), ask the person before fixing, and recommend an answer. Ask
too where it would change a decision they made. Where a fix changes what `intent.md` or `spec.md`
says the change does, update both to match, with the plain copies, and tell the person what
changed.

A hard bug that shows up here is diagnosed with the skill `FLOW-RULES.md` lists for it, where there
is one. Where the cause changes the plan, the drop goes back to Plan (`../../CONTEXT.md`
*Going back*).

Where `FLOW-RULES.md` has no *Reviews at Test* table, run Claude Code's `code-review` at `medium`
beside the fresh review, where it is available, and tell the person that `init-flow` offers the
other reviews.

## Triage: a bug is observed, not imagined

Every finding gets one class, and the class decides what happens to it, unless its label or level
leaves it to someone else (below). **A promise** is something
`intent.md`, `spec.md` or a rule says. A crash, lost data or a write to a live system under correct
use breaks a promise whether or not one is written, and so does a silent write to a live system or
lost data under misuse.

**The label comes first.** Each finding also gets a label for where its input stands. The table in
`../../CONTEXT.md` *What can really happen* gives the labels, what each does with and without harm,
and which small findings are the agent's. Where it leaves a finding to the person or the agent, that
holds over every line of this file on what is fixed or is a bug. At round 3 too, a blocker that does
harm, labelled `Not seen` or `Outside`, does not send the drop back by itself: the person chooses to
fix it, leave it or send the drop back. A harmless one labelled `Not seen` never does. A finding
labelled `Outside` is `Theoretical`, also where it loses data. Misuse that is not about an input is
triaged as below.

| Class | Means | What happens |
| --- | --- | --- |
| Observed | Breaks a promise, and is shown: a failing test, or a command on a real path, gives a wrong result or a crash. A failed rubric rule is Observed, shown by the audit's Fail, unless it fails only for a missing test. | Fixed in this round, with a test that fails first. Where no test can show a failed rubric rule, run that audit again instead. |
| Plausible | A concrete path through correct use to a broken promise, not yet reproduced. | Try to reproduce it with a test. The test fails: it is Observed. It passes, or none can be written: the person decides, or the agent where it is minor. |
| Choice | Behaviour that could be better, where no promise is broken. | The person decides, or the agent where it is minor. A fix is a change of behaviour (above). One left unfixed stays in the table. |
| Untested | The code is right, but a behaviour has no test, or a test can fail while the code is right. | Not a bug. Fixed when cheap (one short test, no change to the code); it need not fail first. A rubric rule that fails only because a test is missing is Untested, and must still be fixed. |
| Theoretical | Needs misuse (and neither silently writes to a live system nor loses data), an input the controls already reject or one labelled `Outside`, or an environment this code does not run in. Controls are such things as types, lint, tests, argument validation, the gate and the hook. | Not a bug. One row naming the control that stops it, or why the input is `Outside`, and no fix unless the person chooses one for harm. |
| Note | Style, naming or advice; nothing is wrong and no rule is broken. | In round 1, fixed when it is one line in a file the drop already touches. Otherwise dropped. |

**Misuse** is use the docs do not allow: arguments outside the usage line, editing generated text
such as `## Proof` by hand, or skipping the hook. A misuse that is refused cleanly is working as
designed. Anything that silently writes to a live system or loses data is a bug even under misuse.

**Levels:** blocker (a wrong result, data loss or a broken safety rail under correct use); major (a
wrong result on a reachable edge, or a check that misses what it should catch); minor (wording,
messages, a cosmetic gap, or a broken rule that gives no wrong result). A new fault on real input
that worked before is at least major.

**Set aside is still listed.** Anything a review reports but sets aside, because the spec allows
it, say, still gets a row in that round's table, as a Choice where no other class fits, and is named
in the summary the person reads. This holds in every round, and covers only what a review reported:
do not look for more.

A finding that two reviews report is one row naming both. A finding the person raised names them.
Rows are ordered by class, then level.

## Human check

Sum up the reviews for the person, naming what a review set aside, what the agent decided, with what
it did and why, and any part of a list or range
that `plan.md` lists under `## Not watched by a test`. The person reads the reviews and
the proof. The drop waits at Tested for Deploy.
