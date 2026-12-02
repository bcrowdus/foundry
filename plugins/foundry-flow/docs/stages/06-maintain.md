# Stage 06 — Maintain

**Purpose.** Watch production after release, and turn what is found into the next piece of work, so
the flow is a loop rather than a line (p.47–51).

**Who does what.**

- A deterministic check, run on a schedule, compares each metric with its bands in its bands
  file, `bands.json`. A person never starts this stage by hand (p.47).
- The `monitor` agent is invoked by that check, and acts by how far the metric has moved (p.48–50):
  - beyond 1σ (one standard deviation from normal): the check logs the reading, with its time, and
    nothing else happens; the agent is not started. The log is what the service owner reads to
    tune the bands;
  - beyond 2σ: it diagnoses the cause with read-only tools, and writes a new run: the diagnosis as
    its `verify.md`, and its `intent.md`;
  - beyond 3σ: it also proposes a fix as a pull request through the normal review gate, or runs a
    runbook a person approved in advance.
- The service owner triages each finding: fix now, schedule it, or dismiss it (p.50).

**The files it writes.** Beyond 2σ, a new run: the diagnosis as its `00_verify/verify.md`, with the
reading as the evidence, and its `01_plan/intent.md` in the Plan stage's format: the anomaly and
its evidence, a proposed outcome, the affected systems, and open questions. The run starts at Plan
(p.50, step 5). Beyond 3σ, also the proposed pull request or
the record of the runbook run. A reading beyond 1σ only is a log line, not a file.

**How it runs.** `tools/check_bands.py` judges the reading; `tools/start_monitor.py` starts the
`monitor` agent past 2σ with only the tools the band allows, then commits what it wrote on a branch
of its own and opens a draft pull request. A GitHub Actions template and a cron line run both:
`templates/ci/maintain.yml` and `templates/maintain/`.

**Its gate.** Each finding beyond 2σ has its new run, with `verify.md` and `intent.md` written, and the service owner's triage
decision is recorded in the new run's `RUN.md`. A proposed fix goes through every stage like any
other work; Maintain never changes production by itself.

(Corrected 2026-12-02, Brinn, in the flow run's Maintain stage: the bands file read `bands.yaml`,
and the 1σ line did not say who logs. A standard-library script cannot read YAML, so it is JSON;
the check logs, and the agent starts only past 2σ. The page also said the diagnosis is written "as
an `intent.md`"; it is the new run's `verify.md`, beside its `intent.md`, as the stage contract
already said.)
