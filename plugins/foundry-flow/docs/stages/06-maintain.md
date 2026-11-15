# Stage 06 — Maintain

**Purpose.** Watch production after release, and turn what is found into the next piece of work, so
the flow is a loop rather than a line (p.47–51).

**Who does what.**

- A deterministic check, run on a schedule, compares each metric with its bands in `bands.yaml`. A
  person never starts this stage by hand (p.47).
- The `monitor` agent is invoked by that check, and acts by how far the metric has moved (p.48–50):
  - beyond 1σ (one standard deviation from normal): the reading is logged, with its time, and
    nothing else happens. The log is what the service owner reads to tune the bands;
  - beyond 2σ: it diagnoses the cause with read-only tools, and writes the diagnosis as an
    `intent.md`;
  - beyond 3σ: it also proposes a fix as a pull request through the normal review gate, or runs a
    runbook a person approved in advance.
- The service owner triages each finding: fix now, schedule it, or dismiss it (p.50).

**The file it writes.** Beyond 2σ, the diagnosis as an `intent.md` in the Plan stage's format:
the anomaly and its evidence, a proposed outcome, the affected systems, and open questions. It
starts the next feature's run at Plan (p.50, step 5). Beyond 3σ, also the proposed pull request or
the record of the runbook run. A reading beyond 1σ only is a log line, not a file.

**Its gate.** Each finding beyond 2σ has its `intent.md` written, and the service owner's triage
decision is recorded in the new run's `RUN.md`. A proposed fix goes through every stage like any
other work; Maintain never changes production by itself.
