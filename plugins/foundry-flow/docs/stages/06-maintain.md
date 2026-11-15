# Stage 06 — Maintain

**Purpose.** Watch production after release, and turn what is found into the next piece of work, so
the flow is a loop rather than a line (p.47–51).

**Who does what.**

- A deterministic check, run on a schedule, compares each metric with its bands in `bands.yaml`. A
  person never starts this stage by hand (p.47).
- The `monitor` agent is invoked by that check, and acts by how far the metric has moved (p.48–50):
  - beyond 1σ (one standard deviation from normal): the reading is logged;
  - beyond 2σ: it diagnoses the cause with read-only tools;
  - beyond 3σ: it proposes a fix as a pull request through the normal review gate, or a runbook a
    person approved in advance.
- The service owner triages each finding: fix now, schedule it, or dismiss it (p.50).

**The file it writes.** At 2σ a diagnosis; at 3σ a proposed pull request or a runbook run; and in
every case an `intent.md` that starts the next feature's run at Plan (p.50).

**Its gate.** Each finding beyond 1σ has its `intent.md` written, and the service owner's triage
decision is recorded in the new run's `RUN.md`. A proposed fix goes through every stage like any
other work; Maintain never changes production by itself.
