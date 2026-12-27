# 06_deploy: finish every tested drop in one pass

One job: take each drop at Tested that the person has read to Done: decisions accepted, terms and
knowledge moved out, folders deleted.

## Inputs

- Each drop at `status: Tested`.
- This project: the Done log `../../drops/index.md`, the glossary, the decision records folder, the
  release notes where `flow.json` names them.
- `references/done-log-line.md`, `../../CONTEXT.md`, `../../FLOW-RULES.md`.

## Process

1. With a clean tree (a new post office entry is committed by itself first), bring each drop's branch to the main branch by fast-forward, rebasing a
   branch that is behind. Then, with all of them merged, run
   `python3 -m pipelines.flow.tools.proof drop-NNN` for each, so every proof is of the code being
   deployed. Commit the proofs together. Where a proof fails or a fix is needed, set every merged
   drop to `status: Testing`, fix, run all the proofs again and set them back to `Tested`. Run them
   again too if the main branch gains any other change before Done.
2. **Deploying.** For each drop: `status: Deploying`; tick each box whose result the proof holds;
   where there are release notes, add its entry with a `card: drop-NNN` line. Then run
   `python3 -m pipelines.flow.tools.drops check`; it must pass.
3. **Decisions.** Mark each record named in `adr:` as `status: accepted`, corrected to what was
   built. A decision made during Build or Test gets its record now, and its number in `adr:`. Where
   anything that outlives the drop, such as a record or a feature rubric, points to `spec.md` for a
   rule, write the rule into it: the drop is deleted.
4. **Glossary.** Where the project keeps one, add the terms under `## Terms and decisions` to it: one plain meaning
   per term, in the layout the file already uses.
5. **Deployed.** `status: Deployed`. Show the person everything that will move, at once, in plain
   words (`../../CONTEXT.md` *Plain words*), as the two tables under *What the person is shown*.
6. **Done.** Do this after their yes, and before you set any drop to `Done`. The main branch may have
   changed while you waited, and the check does not look for that once a drop is `Done`.
   - Where the project has a remote, fetch. If the remote's main branch has new commits, merge them
     into yours. If git refuses, tell the person.
   - Run the check again.
   - If it reports a stale proof, set every drop of the pass to `status: Testing`. Commit what steps 2
     to 4 wrote. Run the proofs again, as in step 1. Set the drops back to `Tested` and repeat from
     step 2. Keep what is already written. Ask the person again.

   Then `status: Done`, run the check while the folders exist, and per drop move other lasting
   content out (rules, knowledge notes; where `CLAUDE.md` declares a brain, capture the knowledge
   there), put each *left behind* row marked as kept where it says, add its Done-log line, and
   delete its folder.
7. Commit once, on the main branch, as `../../CONTEXT.md` *Commits* says. Post office entries added
   at step 6 are not part of it: commit them straight after (`../../post-office/CONTEXT.md`
   *Commits*).
8. **Brain digest.** Where `CLAUDE.md` declares a brain, run the digest that `FLOW-RULES.md`
   lists under Deploy, once for the batch, after the Deploy commit. It makes its own commit of
   what it writes. Show the person what it wrote and wait until they have read it. Where no digest
   is listed, or its plugin is not there, say so and go on.
9. **Retro, optional.** After that, offer the retro that `FLOW-RULES.md` lists under Deploy.
   The person types it or skips it. What it finds is something for the post office, or a lasting
   note: change nothing for it in this pass.

`Deploying` and `Deployed` are never committed.

## What the person is shown

For each drop, two tables. The first has a row for every release note, decision record, glossary
term, rule and knowledge note, written already or still to move.

**What moves out of drop-NNN**

| # | What | Where it goes | State | Source |
| --- | --- | --- | --- | --- |
| 1 | Release note for the export button | `CHANGELOG.md` | Written | `CHANGELOG.md` |
| 2 | Record 0007, exports are plain CSV | Accepted; now says why other formats were left out | Written | 0007 |
| 3 | A note on how large files are written | The project's knowledge folder | Drafted at `{path}` | none |

*State* is `Written`, `Drafted at {path}` or `Ready; added with the final commit`.

The second has a row for everything left behind: each known gap, declined finding, open question
and thing left undone.

**What is left behind**

| # | What | Where it is kept |
| --- | --- | --- |
| 1 | An export over 1 GB has not been tried | The post office, as a bug |
| 2 | Declined: a progress bar | Lost when the folder is deleted |

Something to be worked on later is best kept in the post office (`../../post-office/CONTEXT.md`):
add the entry at step 6, on their yes, and commit it by itself after the Deploy commit. A fact to remember
goes in the lasting notes.

With nothing to list, write `None.` in place of the table. Their yes at step 6 lets go of each row
that says it will be lost.

## Definition of done

Every drop meets all of these, each on a result read after the last edit. Items 1 to 4 hold before
`status: Done`, except the gate, which runs at the Deploy commit. Item 5, and the gate, are met by
that commit: the Deploy is not finished until it has passed.

1. **The checks pass:** the proof at step 1, the drop check, and the gate at the Deploy commit.
2. **The documents match the change.** Every decision record, rule, contract, guide and glossary
   entry the drop touches says what is now true.
3. **The release note is written**, where the project keeps release notes.
4. **Nothing open is lost.** Each open question, declined finding and thing left undone is in the
   post office or the lasting notes, or the person has said to let it go.
5. **It is committed**, on the main branch.

## Human check

The person reads what moves out of each drop and what is left behind, and says yes, and reads what a
digest wrote.
