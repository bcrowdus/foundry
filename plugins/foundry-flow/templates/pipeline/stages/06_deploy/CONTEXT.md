# 06_deploy: finish every tested drop in one pass

One job: take each drop at Tested that the person has read to Done: decisions accepted, terms and
knowledge moved out, folders deleted.

## Inputs

- Each drop at `status: Tested`.
- This project: the Done log `../../drops/index.md`, the glossary, the decision records folder, the
  release notes where `flow.json` names them.
- `references/done-log-line.md`, `../../CONTEXT.md`, `../../FLOW-RULES.md`.

## Process

1. With a clean tree, bring each drop's branch to the main branch by fast-forward, rebasing a
   branch that is behind. Then, with all of them merged, run
   `python3 -m pipelines.flow.tools.proof drop-NNN` for each, so every proof is of the code being
   deployed. Commit the proofs together. Where a proof fails or a fix is needed, set every merged
   drop to `status: Testing`, fix, run all the proofs again and set them back to `Tested`. Run them
   again too if the main branch gains any other change before Done.
2. **Deploying.** For each drop: `status: Deploying`; tick each box whose result the proof holds;
   where there are release notes, add its entry with a `card: drop-NNN` line. Then run
   `python3 -m pipelines.flow.tools.drops check`; it must pass.
3. **Decisions.** Mark each record named in `adr:` as `status: accepted`, corrected to what was
   built. A decision made during Build or Test gets its record now, and its number in `adr:`.
4. **Glossary.** Where the project keeps one, add the terms under `## Terms and decisions` to it: one plain meaning
   per term, in the layout the file already uses.
5. **Deployed.** `status: Deployed`. Show the person everything that will move, at once, in plain
   words (`../../CONTEXT.md` *Plain words*).
6. **Done.** On their yes: `status: Done`, run the check while the folders exist, then per drop
   move other lasting content out (rules, knowledge notes; where `CLAUDE.md` declares a brain,
   capture the knowledge there), add its Done-log line, and delete its folder.
7. Commit once, on the main branch, as `../../CONTEXT.md` *Commits* says.
8. **Brain digest.** Where `CLAUDE.md` declares a brain, run the digest that `FLOW-RULES.md`
   lists under Deploy, once for the batch, after the Deploy commit. It makes its own commit of
   what it writes. Show the person what it wrote and wait until they have read it. Where no digest
   is listed, or its plugin is not there, say so and go on.
9. **Retro, optional.** After that, offer the retro that `FLOW-RULES.md` lists under Deploy.
   The person types it or skips it. What it finds is something to start a drop for, or a lasting
   note: change nothing for it in this pass.

`Deploying` and `Deployed` are never committed.

## Definition of done

Every drop meets all of these, each on a result read after the last edit. Items 1 to 4 hold before
`status: Done`, except the gate, which runs at the Deploy commit. Item 5, and the gate, are met by
that commit: the Deploy is not finished until it has passed.

1. **The checks pass:** the proof at step 1, the drop check, and the gate at the Deploy commit.
2. **The documents match the change.** Every decision record, rule, contract, guide and glossary
   entry the drop touches says what is now true.
3. **The release note is written**, where the project keeps release notes.
4. **Nothing open is lost.** Each open question, declined finding and thing left undone is in the
   lasting notes, or the person has said to let it go.
5. **It is committed**, on the main branch.

## Human check

The person reads what moves out of each drop and says yes, and reads what a digest wrote.
