# Stage 09 review, round 1 — range 9b1435c..6587026

Verdict: FAIL — 2 blocking, 6 notes

## Gate, as run here

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0

$ claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
15 cases, every one below its baseline (0.17 to 0.83), the run files missing
rc=1
```

The plugin as shipped loads no skill in an eval run, because its `dependencies` line keeps it
disabled (`evals/BASELINE.md`, *How it was run*). Run again the way the baseline was recorded, on a
scratch copy with only that line removed (`diff -r` showed that line alone):

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
capture-intent-keeps-facts         1.00    close-loop-writes-only-run         1.00
capture-intent-marks-fetch         1.00    design-spec-classifies-high-risk   1.00
design-spec-summary-at-m           1.00    feature-status-not-approved        1.00
init-feature-run-writes-workspace  1.00    plan-build-waits-for-approval      1.00
prepare-release-deploys-nothing    1.00    review-change-flags-scope          1.00
start-feature-asks-on-epic         1.00    start-feature-writes-run           1.00
verify-change-writes-evidence      1.00    verify-request-closes-existing     1.00
verify-request-commits-setup       1.00
15 case(s) · 737s · $15.55
rc=0
```

No case below its baseline.

`check_bands.py` on four planted readings, a history of 30 readings alternating 0.04 and 0.06,
`direction` up, `rules` `western_electric`:

```
0.055 -> z 0.5, inside, "within 1σ", action none      rc=0
0.065 -> z 1.5, 1sigma, "one reading past 1σ", log    rc=0
0.075 -> z 2.5, 2sigma, "one reading past 2σ", diagnose rc=0
0.09  -> z 4.0, 3sigma, "one reading past 3σ", propose  rc=0
reading abc                -> "the reading must be a number, not 'abc'" rc=2
0.09 --no-record           -> rc=0, history still 30 lines
```

`production-gate` pipe tests, hook input piped into `hooks/flow_hook.py production-gate`, with
`./rollback.sh` and `tool: mcp__deploy__rollback` listed as runbooks and `./other-rollback.sh`
listed with no date:

```
./deploy.sh prod                    -> deny,   rc=0
./rollback.sh                       -> silent, rc=0
./rollback.sh && ./deploy.sh prod   -> deny,   rc=0
./other-rollback.sh                 -> deny,   rc=0
tool mcp__deploy__rollback          -> silent, rc=0
not json                            -> silent, rc=0
empty input                         -> silent, rc=0
```

`start_monitor.py`: a 1σ finding prints "nothing to start", rc=0; a working tree with changes
refuses, rc=2; a finding file that is not JSON refuses, rc=2.

## Findings

- blocking — The Mac's own Python cannot read a history time ending in `Z`, and the whole check
  then stops. `/usr/bin/python3` (3.9.6, the version this stage's own bands-file question names)
  with the line `2026-12-01T00:00:00Z,0.05` in the history:
  `check_bands: h.csv:31: '2026-12-01T00:00:00Z' is not an ISO 8601 time`, rc=2. Python 3.13 reads
  the same file, rc=0. `datetime.fromisoformat` accepts `Z` only from Python 3.11. The README invites
  a project to write the history from its metric store, such as Prometheus, where `Z` is the usual
  form, and the plan requires Mac support. Replacing a trailing `Z` with `+00:00` before parsing
  fixes it — `plugins/foundry-flow/tools/check_bands.py:142`,
  `plugins/foundry-flow/templates/maintain/README.md:23`
- blocking — The settings check lets through rules that allow writing anywhere. The docstring says
  it refuses any settings file that allows a writing tool "for any file or command"
  (`start_monitor.py:11-13`). `open_rules` on a settings file holding
  `Edit(**)`, `Edit(//**)`, `Edit(~/**)`, `Write(/**)` returned only `['Edit(**)', 'Write(/**)']`.
  `//**` is Claude Code's form for any absolute path and `~/**` the home folder, so either one lets
  the monitor write outside its run folder past 2σ — the stage's *On stop* condition — while the
  check passes. `Bash(:*)`, the older any-command form, also passes, if Claude Code still reads it.
  Add these forms to `OPEN_PATTERNS` — `plugins/foundry-flow/tools/start_monitor.py:59`
- note — The new eval case starts the `close-loop` skill in the main session with Write, Edit and
  Bash allowed (`evals/close-loop-writes-only-run/prompt.md:7`), not the `monitor` agent. It proves
  the procedure writes only in the run folder. It does not test the agent's settings, which hold
  `Write, Edit, Bash` (`agents/monitor.md:4`). The plan's "Read-only tools at 2σ"
  (`docs/ai-native-sdlc.md:186`) is enforced only by `start_monitor.py`, as the builder's decision
  in `RUN.md` says. Containment then depends on the blocking finding above. An agent started any
  other way is not contained. — `plugins/foundry-flow/agents/monitor.md:4`
- note — The GitHub Actions template checks out with `actions/checkout@v4` and no `fetch-depth`,
  which by default fetches one commit, so the monitor's `git log` over the window has almost nothing
  to read (`close-loop.md:36-37`). Reasoned from the action's default, not run. `fetch-depth: 0`
  fixes it — `plugins/foundry-flow/templates/ci/maintain.yml:21`
- note — `docs/stages/06-maintain.md` still says the diagnosis is written "as an `intent.md`"
  (lines 13-14, 19, 29). The stage moved the diagnosis to `00_verify/verify.md` in the router
  (`templates/feature-run/CLAUDE.md:37`) and `close-loop.md:50`. The correction note at the foot of
  the page covers the bands file and the 1σ line only — `plugins/foundry-flow/docs/stages/06-maintain.md:19`
- note — `monitor.md` says "where close-loop says to stop, write why in the run's `RUN.md`
  *Decisions*" (`procedures/monitor.md:5-6`). But close-loop's first stop is "the job named no run
  folder", and there the folder "is the only place this procedure may write" (`close-loop.md:30-31`).
  So there is no `RUN.md` to write in. Say to report only, in that case —
  `plugins/foundry-flow/procedures/monitor.md:5`
- note — New text calls the release manager "her": `RULES.md:95`, `templates/FLOW-RULES.md:51`,
  `procedures/init-feature-run.md:150`, and the `production_gate.py` docstring. These are
  framework files for any project, and the role is not one person. "Their", or "the release
  manager's", fits the rest of `RULES.md` — `plugins/foundry-flow/RULES.md:95`
- note — This was already the case before this stage and is not caused by it. `production-gate`
  lets a production step through inside command substitution. Piped in,
  `./rollback.sh $(./deploy.sh prod)` and `echo $(./deploy.sh prod)` were both silent, rc=0. For
  *Found along the way*, not this stage — `plugins/foundry-flow/tools/production_gate.py` `commands()`

## Not checked

- The playbook pages p.47–52 in the PDF; the stage was judged against `docs/ai-native-sdlc.md` and
  the contract.
- `start_monitor.py` running the monitor end to end. Here, the `foundry-flow:monitor` agent was not
  installed in the scratch project, so the run stopped at "agent not found". The builder's run is in
  `RUN.md`.
