# close-loop — turn a metric past its band into a new run

Do stage 06, Maintain, for one finding: a scheduled check has judged a metric reading past 2σ, and
what it means must become the next piece of work. Diagnose the cause from what can be read, write a
new run's `verify.md` and `intent.md`, and past 3σ propose a fix or run a runbook the release manager
approved in advance. The finding re-enters the flow at Plan (playbook p.50, step 5).

A deterministic check starts this procedure, never a person (p.47). This procedure does not commit,
push or open a pull request: the job that started it does all three.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block.
- The finding, as given when this procedure was started: the metric, the reading, the mean, the
  standard deviation, the band, the rule that set it, and the band's action, tools and routes. And
  the new run's folder, named by the job.
- The stage contract: the project's own copy at `feature-run/stages/06_maintain/CONTEXT.md` if there
  is one, otherwise the framework's
  [templates/feature-run/stages/06_maintain/CONTEXT.md](../templates/feature-run/stages/06_maintain/CONTEXT.md).
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`, which names the
  service owner and lists the runbooks approved in advance under `## Runbooks`.
- The bands file the finding names, its history file and its log.
- The framework's templates for the [run record](../templates/feature-run/RUN.md),
  [verify.md](../templates/stage-files/verify.md) and [intent.md](../templates/stage-files/intent.md).

## Steps

1. **Read the finding.** If its action is not `diagnose` or `propose`, write nothing and report
   that the band only logs; the check has already logged it. If the job named no run folder, stop
   and say so: the folder is the only place this procedure may write.
2. **Check the data is real.** Read the history file and the log. If the history is missing, stale
   (its newest reading is older than the window), or the reading cannot be traced to it, the
   finding is about the data, not the metric: write that as the diagnosis, and do not diagnose the
   metric from what is missing (the contract's *On stop*).
3. **Diagnose the cause by reading only.** Look at what changed around the time the reading moved:
   the commits and merged runs in the window, the CI runs, the logs the band's tools can reach.
   Mark each finding observed, reproduced or reasoned (rule 10). Say what was looked at and found
   nothing, as well as what was found. Write no file outside the run folder while diagnosing, and
   change no code, test or setting, even to try something.
4. **Write the new run's `RUN.md`** in the run folder, from the template:
   - **Request:** the metric, the band and the rule, in one line, such as "`ci_test_failure_rate`
     past 2σ: two of the last three readings past 2σ, above the mean";
   - **Asked by:** "Maintain's scheduled check";
   - **Tracker:** none; **Started:** today; Risk and Tier left "not set", for Design;
   - the stage 00 row: the result "proceed — the reading is the evidence, observed", and today's
     date under Done;
   - the stage 01 row: the result "written by Maintain; waits for the service owner's triage", and
     no Done date, so the run goes no further until the service owner decides.
5. **Write `00_verify/verify.md`**, the diagnosis, from the template. Start it with `## Summary` for
   the service owner (rule 11): what moved, by how much, the likely cause and how sure, and that
   they decide fix now, schedule, or dismiss. *Claim* is the reading against its band; *What was
   checked* holds each command run, or file read, with what it showed; *Verdict* is proceed, with
   the evidence marked observed. A summary written here is not cold-checked, since this procedure
   runs with no person and no fresh context to read it: add "summary not cold-checked" to the stage
   00 row.
6. **Write `01_plan/intent.md`** from the template, in the Plan stage's format and its plain words,
   for the product owner: *Problem* is the anomaly and its evidence; *Proposed outcome* is the
   metric back inside its band and what that means to the people it affects; *Affected users and
   systems*; *Constraints*; *Open questions*, each marked for Design or "to fetch". Add no fact the
   diagnosis did not find.
7. **Past 3σ, propose a fix or run a runbook**, only where the finding's action is `propose`:
   - **A runbook**, only one listed under `## Runbooks` in `FLOW-RULES.md` with the release
     manager's name and date, and named in the band's routes as `runbook:<name>`. Run its command
     exactly as listed. Record in *Decisions* what was run, when, what it printed and its exit
     code. A runbook is the release manager's approval given in advance (rule 5) for that command
     only.
   - **A fix**, where the band's routes hold `pull_request`: the smallest change that addresses the
     cause, made only to the files the band's tools allow, with the test that shows it. It rides
     in the same draft pull request as the run, and goes through every stage like any other work:
     write in *Decisions* that the fix is proposed, not reviewed, and that Build takes it up or
     discards it.
   - Where neither is possible, because no runbook is listed or no tool allows the fix, say so in
     *Decisions*, and leave the finding as a diagnosis.
8. **Report**, in plain words, to whoever started you: the run folder, the band and the cause found,
   each file written, any runbook run or fix proposed, and that the service owner triages next.

## What Maintain never does

- **Change production by itself.** Only a runbook the release manager approved in advance, or a
  pull request through Deploy, does.
- **Write outside the new run's folder**, except a proposed fix past 3σ.
- **Commit, push, merge or approve anything.** The job commits and opens the draft pull request; the
  service owner triages; the run's own stages approve.
- **Decide the triage.** Fix now, schedule, or dismiss is the service owner's decision, written in
  the run's `RUN.md` *Decisions* before the run moves past Plan.

## Triage, after this procedure

The service owner reads the draft pull request and writes one decision in the run's `RUN.md`
*Decisions*, with the date and who decided; where `FLOW-RULES.md` names no service owner, the
technical lead triages:

- **Fix now:** write today's date under Done in the stage 01 row, and the run goes on to Design.
  A product-facing finding goes to the product owner first (p.50, step 6).
- **Schedule:** the run waits at Plan; say when it will be picked up.
- **Dismiss:** say why, close the pull request, and tune the bands file if the reading was noise.
  A dismissal is how the bands are tuned.

When a fix ships, add an eval case for the incident, so the same failure is caught next time (p.50,
step 7).
