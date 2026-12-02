# 06_maintain — watch production and start the next run

One job: when a scheduled check finds a metric outside its normal band, act by how far it has moved,
and turn what is found into a new run. The check is `check_bands.py`; past 2σ, `start_monitor.py`
starts the `monitor` agent, which follows `close-loop`. A person never starts this stage by hand.

## Inputs

- The scheduled check's result: which metric, its reading, and which band it crossed
- The project's bands file, `feature-run/maintain/bands.json`: the metric, its history, and what
  each band does
- The logs and records the metric comes from, read only
- foundry-flow's `RULES.md`, the project's `FLOW-RULES.md`, and any runbook a person approved in
  advance

## Process

1. **Beyond 1σ** (one standard deviation from normal): the check logs the reading with its time.
   Nothing else; the monitor is not started.
2. **Beyond 2σ**: diagnose the cause with read-only tools. Make a new run folder,
   `runs/<date>-<name>/`, and write its `RUN.md` and `01_plan/intent.md`: the anomaly and its
   evidence, a proposed outcome, the affected systems, and open questions, with a `## Summary` for
   the service owner (rule 11). Write the new run's `00_verify/verify.md` too, from the template:
   the reading is the evidence, marked observed, and the verdict is proceed.
3. **Beyond 3σ**: also either propose a fix as a pull request, which goes through every stage like
   any other work, or run a runbook a person approved in advance, and record what it did.
4. **Commit** the new run's files by explicit path (rule 8). The job that started the monitor does
   this, not the monitor: it commits on a branch of the run's own, pushes it, and opens a draft
   pull request, which is the service owner's triage queue. The monitor's tools stay read-only
   outside the run folder.

## Outputs

- Beyond 1σ: a log line
- Beyond 2σ: a new run folder with `RUN.md`, `00_verify/verify.md` and `01_plan/intent.md`
- Beyond 3σ: also the proposed pull request, or the record of the runbook run

## Gate

- Each finding beyond 2σ has its new run, with the reading as evidence.
- The service owner's triage decision (fix now, schedule, or dismiss) is written in the new run's
  `RUN.md` before it moves past Plan.

## Human check

The service owner triages each finding: fix now, schedule it, or dismiss it. Deciding to fix it is
the decision that the work is wanted now.

## On stop

- **The fix would change production directly.** It does not: Maintain never changes production by
  itself. Only an approved runbook, or a pull request through Deploy, does.
- **The data the check reads is missing or stale.** Log that as the finding, and do not diagnose
  from what is missing.

(Corrected 2026-12-02, Brinn, in the flow run's Maintain stage. The bands file read `bands.yaml`;
it is `bands.json`, since a standard-library script cannot read YAML. Step 1 said the monitor logs
past 1σ; the check logs, and the monitor starts only past 2σ, as the playbook has it (p.49, step 3).
Step 4 left the commit to the monitor; the job commits, so the monitor needs no write access
outside its run folder.)
