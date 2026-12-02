# Procedures — foundry-flow

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill or
an agent that points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-feature-run](procedures/init-feature-run.md) | A project starts using the feature flow: make its `feature-run/` folder, declare it in `CLAUDE.md`, and offer `FLOW-RULES.md`, the *Verifying your work* section and the guardrail hooks. Run again to bring the guardrails copied into the project up to date |
| 2 | [start-feature](procedures/start-feature.md) | A person decides a feature or bug is wanted now: make its run folder and `RUN.md` from a one-line request or a tracker link |
| 3 | [feature-status](procedures/feature-status.md) | Someone asks where the runs stand: each stage's file, and each approval the tier keeps, never counting a file that exists as approved |
| 4 | [verify-request](procedures/verify-request.md) | A run has started and waits at Verify: in a context that did not write the request, reproduce the bug or show the feature absent, look for conflicting work, and write `verify.md` with one verdict |
| 5 | [capture-intent](procedures/capture-intent.md) | A run has passed Verify and waits at Plan: ask what the request leaves open, one question at a time, and write `intent.md` for the product owner, adding no fact nobody gave |
| 6 | [design-spec](procedures/design-spec.md) | A run has passed Plan and waits at Design: write `spec.md` with one to four acceptance criteria and how each is checked, classify the risk, and set the tier |
| 7 | [plan-build](procedures/plan-build.md) | A run has passed Design and waits at Build: write `plan.md` before any code, stop for the plan approval where the tier keeps it, then build test first |
| 8 | [verify-change](procedures/verify-change.md) | A run has passed Build and waits at Test: in a context that did not build the change, show each acceptance criterion holds, write `evidence.md`, and route the run; fixes nothing |
| 9 | [review-change](procedures/review-change.md) | A run has passed Test and waits at Deploy: in a context that did not build the change, run `REVIEW.md`'s passes on the pull request, check it against `spec.md` and `plan.md`, write `review.md`, and route the run; fixes and approves nothing |
| 10 | [prepare-release](procedures/prepare-release.md) | The technical lead has approved a run's merge: write the release notes, ask for the production approval and the product owner's answers, then merge once both are written; deploys nothing |
| 11 | [request-verifier](procedures/request-verifier.md) | The agent for the Verify stage: follows `verify-request`, and does no other stage's work |
| 12 | [intent-writer](procedures/intent-writer.md) | The agent for the Plan stage: follows `capture-intent`, and does no other stage's work |
| 13 | [designer](procedures/designer.md) | The agent for the Design stage: follows `design-spec`, and does no other stage's work |
| 14 | [developer](procedures/developer.md) | The agent for the Build stage: follows `plan-build`, and does no other stage's work |
| 15 | [verifier](procedures/verifier.md) | The agent for the Test stage: follows `verify-change`, writes only `evidence.md` and its `RUN.md` row, and fixes nothing |
| 16 | [reviewer](procedures/reviewer.md) | The agent for the Deploy stage's review: follows `review-change`, writes only `review.md`, its `RUN.md` row and one pull-request comment, and fixes and approves nothing |
| 17 | [releaser](procedures/releaser.md) | The agent for the Deploy stage's release: follows `prepare-release`, merges only once both approvals are written, and deploys nothing |
| 18 | [close-loop](procedures/close-loop.md) | A scheduled band check judged a metric past 2σ and handed over its finding: diagnose the cause by reading only, write a new run's `verify.md` and `intent.md`, and past 3σ propose a fix or run a runbook the release manager approved in advance. Never started by a person |
| 19 | [monitor](procedures/monitor.md) | The agent for the Maintain stage: started by the scheduled check through `start_monitor.py`, follows `close-loop`, writes only inside the new run's folder, and commits nothing |
| 20 | [re-explain](procedures/re-explain.md) | The person asks, by name, for the last answer again in plainer words. Copied from foundry-sdlc unchanged |

The rules every procedure follows are in [RULES.md](RULES.md).
