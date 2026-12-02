# RULES.md — foundry-flow

The rules no stage of the flow may break: how a feature moves from one stage to the next, who
approves and when, how risk is judged, and how a finding or a choice is decided. What each stage
does is in [docs/stages/](docs/stages/); how a tier is set is in
[docs/triage-rubric.md](docs/triage-rubric.md); how a choice between options is scored is in
[docs/choice-rubric.md](docs/choice-rubric.md).

A project extends these rules in its own `FLOW-RULES.md` (see *The project's file*, below). Every
procedure reads this file, then that one.

The roles below are the playbook's. A small team gives several roles to one person: the **product
owner** says what is wanted and accepts the intent; the **release manager** authorizes production;
the **technical lead** is also the engineer and code owner, and approves the plan and the merge
where the tier keeps those approvals; the **service owner** triages what Maintain finds in
production: fix now, schedule, or dismiss. The project names who holds each role in its
`FLOW-RULES.md`; where it names no service owner, the technical lead triages.

## Rules

1. **One file per stage, committed, and read by the next stage.** Each feature has one run folder,
   `feature-run/runs/<date>-<name>/`, holding its `RUN.md` and each stage's file: `verify.md`
   (Verify), `intent.md` (Plan), `spec.md` (Design), `plan.md` and then the change with its tests (Build), `evidence.md`
   (Test), `review.md` with the pull request (Deploy). Maintain writes the next feature's
   `intent.md`. A stage reads the files before it from that folder, and a chat message is never a
   stage's output.

2. **No stage starts until the stage before it is recorded as done in the run's `RUN.md`.** Done
   means the earlier stage's file is committed, its gate passed, and, where the tier keeps an
   approval at that point (rule 4), the approval line is written in `RUN.md`: who approved, what,
   and the date. A script reads those lines. A file that exists is never treated as approved, and an
   approval given in chat counts only once it is written there.

3. **Normal and High-risk.** Every piece of work begins as **Normal**. The classification describes
   the agent's proposed action and decision, not the subject the application deals with. Work, or
   one step within it, is **High-risk** when an agent would need to:

   - cause or authorize a real-world effect outside a recorded, bounded procedure, such as moving
     money, changing live user or client data, changing production infrastructure, changing access
     or authentication, or making an outside commitment;
   - access, expose, grant, revoke or keep real sensitive data or privileged production access
     beyond an already approved, bounded procedure;
   - choose a product, policy, security, dependency or material-cost trade-off that no recorded
     rule answers; or
   - go on without credible evidence that the effect is bounded and can be recovered.

   **Recoverable** means more than being able to revert code: the agent knows the approved recovery
   procedure, its scope, and how it restores the affected data, access or service without a new
   loss or exposure. A payment, a disclosure or a message already sent does not become recoverable
   because the code can be changed afterwards.

   Ask in this order:

   1. Does the next action affect a live person, system, account or commitment?
   2. If yes: is it fully bounded by recorded authority and a credible recovery procedure?
   3. Does the agent need to choose a product or trade-off with no recorded answer?

   Treat it as High-risk if a live effect is not fully bounded, or if question 3 is yes or unknown.
   Otherwise keep it Normal. Work found to be High-risk part way through is reclassified then, and
   its tier becomes L (rule 4). A person may approve a bounded procedure once; later work that stays
   inside its recorded limits can be Normal.

   High-risk work always keeps the technical lead's approval of the plan, before any build. A
   project's rules may change which approvals a tier keeps (rule 4), but never remove this one.

4. **The tier sets which approvals the work keeps.** At Design the agent sets the tier, S, M or L,
   from [docs/triage-rubric.md](docs/triage-rubric.md), writes the row that decided it in `RUN.md`,
   and picks the higher tier when it is unsure. The technical lead may change it. High-risk work is
   tier L whatever its size.

   | Tier | The release manager approves | The technical lead approves | Stops |
   | :-- | :-- | :-- | :-: |
   | S: small, Normal | production (rule 5) | the merge of the pull request | 2 |
   | M: new work, Normal | production (rule 5) | the plan, and the merge | 3 |
   | L, or any High-risk | production (rule 5) | the plan, and the merge | 3 |

   Every other step runs on without asking: the intent, the design and its spec, the build, the
   tests, the review agent, the release notes. Tests are never a stop, and the spec is never one.
   The product owner reads no spec. At the plan approval the technical lead reads the spec with the
   plan, and checks both against what the product owner asked for in `intent.md`.

   Tier L keeps tier M's stops. What it adds is depth of review: the Test and Deploy checks hold
   L work to each condition that put it in tier L, and give an unchecked claim no benefit of the
   doubt.

   The technical lead's approval of the merge is the decision; the merge itself is a step. An agent
   may merge the pull request once that approval row and the release manager's production row
   (rule 5) are both written in `RUN.md`, and never before, so the merged change carries its own
   authorization.

5. **The release manager approves before production, at every tier.** Nothing reaches production
   without the release manager's approval line in `RUN.md`. No tier removes this approval. A
   development or test environment needs no approval. A runbook Maintain may run, such as a
   rollback, is approved by the release manager in advance instead: listed under `## Runbooks` in
   `FLOW-RULES.md` with the release manager's name and the date, which is the release manager's
   approval for that command only.

6. **A criterion is objective or product judgement.** An acceptance criterion is **objective** when
   a test, query, screenshot comparison, browser assertion or other repeatable pass-or-fail check
   can prove it. It is **product judgement** when it asks whether something is clear, useful,
   trustworthy or otherwise right in a way no check can prove. An agent never certifies a product
   judgement criterion as met, whatever it read or clicked through. The criterion is put to the
   product owner at the production approval (rule 5), not as a stop of its own.

7. **An undecided question becomes a decision request, then the work stops.** When an agent meets a
   question that no rule, recorded ruling or earlier approval answers, it writes in `RUN.md`: the
   proposed action, its effect, the safeguards or recovery path, and the exact decision needed. It
   may recommend an option. Then it stops and asks the person who owns the decision. A decision
   request is not a delivery item: if the answer creates new work, that work starts its own run at
   Plan. A choice between options is first scored with
   [docs/choice-rubric.md](docs/choice-rubric.md), which decides it only when its lead is clear;
   otherwise it becomes a decision request.

8. **Stage by explicit path.** Before staging, inspect `git status`, list the exact paths this stage
   wrote, stage those by name, and re-read the staged diff before committing. Never `git add -A`,
   `git add .` or `git commit -a`: a person's unfinished work lives in the same folder, and a broad
   stage puts it into a commit they never reviewed. Where a file the stage owns already carried
   changes this run did not write, stop and ask rather than commit them.

9. **Independence of review is a property of the context, not the skill.** The Test and Deploy
   checks run in a context that did not build the change, and on a different model or provider
   where the project can supply one, so the verdict is not shaped by the assumptions that produced
   the code. A check run inside the building session is a self-check: useful, but it does not clear
   the stage, and its report says so.

10. **Every finding says how it is known, and only a shown finding blocks.** Each finding is marked
    **observed** (seen in a run, a log or the code as it is), **reproduced** (made to happen again
    on purpose), or **reasoned** (worked out by reading, with no sign it happens). An observed or
    reproduced finding may block. A reasoned finding is a note: it never blocks, and it says what
    would show it.

    A blocking finding at Test or Deploy sends the work back to Build: a new fix commit, then the
    check again in a fresh context. Each pass is a round, and there are at most four:

    | Round | A shown finding |
    | :-: | :-- |
    | 1 | Goes back to Build |
    | 2 or 3 | Goes to a council: three fresh agents, each given the finding and the change, vote **fix** or **accept** on each finding, weighing whether a real input ever reaches it. Two of three decides. A round whose findings are all accepted passes; any fix vote goes back to Build |
    | 4 | No council. A finding still open goes to the technical lead |

    Each council vote is written in `RUN.md`, one line per finding: the verdict, and the votes for
    it. An accepted finding is recorded, not lost: it may start its own run at Plan.

11. **What a person reviews has a summary written for them.** Every stage file a person reads at
    an approval stop, every decision request, and every report to a person carries a short summary
    at its top, under `## Summary`: what was done or found, what it means, and what the person must
    decide, with the context a reader needs who never saw the conversation. It is written with
    foundry-productivity's writer and humanizer and read by its cold checker before it is offered.
    The rest of the file is for the agents. `intent.md` is written for the product owner throughout,
    so it needs no separate summary.

## Locked rules

A project's `FLOW-RULES.md`, and its `CLAUDE.md`, may add to these rules with a stricter local rule,
but may never replace them. A `## Changed` entry that names one is refused: the procedure does not
apply it, and says so. Chosen by Brinn, 2026-11-15.

| # | Rule | Why it is locked |
|---|---|---|
| 1 | 3 | Without it, a project can let an agent take an irreversible action, open sensitive access, or choose a trade-off nobody decided, with no person in the way |
| 2 | 5 | Without it, a change can reach production with no named person deciding it should; no tier removes this approval |
| 3 | 8 | Without it, a stage can sweep a person's unfinished work into a commit they never reviewed |

## The project's file

`FLOW-RULES.md` is the project's extension file, as [PRECEDENCE.md](PRECEDENCE.md) describes. It
lives in the project's `feature-run/` folder unless the project's `CLAUDE.md` names another place.
Its `## Added` section holds local rules, numbered on their own ("Local rule 1"), including the
project's settled rulings quoted word for word; its `## Changed` section names each rule here that
it replaces, by number, with the reason, who decided, and when. The shape is in
[templates/FLOW-RULES.md](templates/FLOW-RULES.md).

## Change log

| Date | Change |
|---|---|
| 2026-11-15 | First version, with the plugin. Rule 3 is copied from foundry-sdlc's `docs/sdlc/agentic-flow.md`, *Normal and High-risk work*, with "Product Owner Review" left out, since approvals here are set by tier. Rule 6 is copied from foundry-sdlc's `docs/sdlc/work-items.md`, *Acceptance criteria*, changed as Brinn decided on 2026-11-15: a product-judgement criterion goes to the product owner at the production approval, where foundry-sdlc makes it High-risk with a stop of its own. Rule 7 is copied from foundry-sdlc's `RULES.md` section 3 and `docs/sdlc/knowledge-capture.md`, with the choice rubric added. Rule 8 is copied from foundry-sdlc's `RULES.md`, *Commit only what the work item owns*. Rule 9 is copied from foundry-sdlc's `RULES.md` section 3. Rules 4 and 5 are Brinn's decision of 2026-11-15 on which approvals each tier keeps. Rules 2 and 10, and the tiers, follow the `dts7x-tooling` project's issue pipeline. |
| 2026-11-15 | Brinn, during the run's stage 02. Rule 4: the spec is no longer an approval stop at any tier, and tier M now keeps the plan approval. The old table read "M: the spec, and the merge" and "L: the spec, the plan, and the merge", and said the technical lead checks the spec against `intent.md`; that check moves to the plan approval. Tier L keeps M's stops and adds depth of review. An agent may merge once the merge approval is written. Rule 10: the review loop and its council, copied from `dts7x-tooling`'s `issues/stages/05_test/CONTEXT.md`, *The council*. Rule 11 added: a summary written for the person, from `dts7x-tooling`'s `_shared/procedures/tooling-digest-summary.md`. Rule 1: stage 00 Verify and its `verify.md` added before Plan, from `dts7x-tooling`'s `01_verify` and `02_triage` stages. |
| 2026-11-15 | Brinn, after stage 03's review. Rule 3: High-risk work always keeps the plan approval, and a project's rules cannot remove it. Before, that stop came only from rule 4's table, which is not locked, so a project could have removed it for High-risk work too. |
| 2026-12-02 | Brinn, in the flow run's Review and Release stage. Rule 4: an agent merges only once the production row is written too. It read "once that approval row is written in `RUN.md`", meaning the merge row alone, which left the production row to be written after the merge, on the default branch. |
| 2026-12-02 | Brinn, in the flow run's Maintain stage. Rule 5: a runbook Maintain may run is approved by the release manager in advance, under `## Runbooks` in `FLOW-RULES.md`. It read only "Nothing reaches production without the release manager's approval line in `RUN.md`", which left a pre-approved rollback with no approval it could point to. The roles paragraph adds the service owner, who triages Maintain's findings. |
