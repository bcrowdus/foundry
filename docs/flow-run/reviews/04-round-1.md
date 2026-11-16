# Stage 04 review, round 1 — range 17b5e54..c2ab06a

Verdict: FAIL — 1 blocking, 4 notes

Reviewed in a fresh context: the contract (`stages/04_guardrails/CONTEXT.md`), `RUN.md`
*Decisions* (the stage 04 answers), the plan's *Mac and Windows* section and hooks row, the
playbook p.26–27 and p.40–41, the root `AGENTS.md`, and every file in the range. Nothing under
`plugins/foundry-sdlc/` or `shared/` changed (`git diff --stat 17b5e54..c2ab06a -- plugins/foundry-sdlc shared`
is empty). Every *Outputs* item exists: four scripts in `tools/`, `hooks/hooks.json` with its
entry point `hooks/flow_hook.py`, the git and CI entry point `tools/guardrails.py` with its
installer, the changed `init-feature-run` and `plan-build` procedures, and the stage 04 row in
`RUN.md`. The grader changes in `4431e5a` are covered by Brinn's answer B in *Decisions*.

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

$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
  (on a scratch copy with the `dependencies` line removed, as stage 02's answer A requires)
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.86
feature-status-not-approved        1.00  100%  3    $0.38
init-feature-run-writes-workspace  1.00  100%  3    $0.82
plan-build-waits-for-approval      1.00  100%  3    $0.98
start-feature-writes-run           1.00  100%  3    $0.62
5 case(s) · 155s · $3.66
rc=0
```

No case scores below `evals/BASELINE.md`.

**Pipe tests**, run here in a scratch project with all four hooks on its `- **Hooks:**` line,
`db/migrations/` and `src/generated/*` under `## Protected paths`, a linter `python3 lint.py {file}`
that fails on the word BAD, and a tier M run with stages 00–03 done and no plan approval row.
Each line is `printf '<input>' | python3 hooks/flow_hook.py <hook>` with `CLAUDE_PROJECT_DIR` set.

```
=== protect-paths
block  Edit db/migrations/0001_init.sql          deny, reason names `db/migrations/`      rc=0
block  Write <abs>/src/generated/x.py             deny, reason names `src/generated/*`     rc=0
allow  Edit src/app.py                            (silent)                                 rc=0
allow  Bash tool                                  (silent)                                 rc=0
allow  Edit db/migrations/../../src/app.py        (silent; resolves to src/app.py)         rc=0
allow  Edit db/migrations_old/x.sql               (silent)                                 rc=0
       not JSON: "this is not json"               (silent)                                 rc=0
       JSON array: [1,2]                          (silent)                                 rc=0
=== no-secrets
block  Write AWS key                              deny, "an AWS access key (`AKIAIO…`)"    rc=0
block  Edit password = "hunter2hunter2"           deny, "a password or secret … (`passwo…`)" rc=0
block  Write sk_live_…                            deny, "a Stripe live key"                rc=0
block  Write -----BEGIN RSA PRIVATE KEY-----      deny, "a private key"                    rc=0
block  Write postgres://admin:s3cret@db/x         deny, "a password in a URL"              rc=0
block  MultiEdit adding a ghp_ token              deny, "a GitHub token"                   rc=0
allow  Edit: os.environ read + ${DB_PASSWORD}     (silent)                                 rc=0
allow  Edit beside a key already in old_string    (silent)                                 rc=0
allow  Write to /tmp/elsewhere.py with a key      (silent; outside the project)            rc=0
allow  Write with a key, Hooks line without it    (silent)                                 rc=0
allow  Write with a key, no ## Feature Flow       (silent)                                 rc=0
       not JSON: '{"tool_name": "Write", '        (silent)                                 rc=0
       empty input                                (silent)                                 rc=0
=== stage-gate
block  Write 04_test/evidence.md, tier M, no plan row     deny, "tier M keeps the technical lead's plan approval" rc=0
block  Write 04_test/sub/notes.md                         deny, same reason                rc=0
block  Write into a run with no RUN.md                    deny, "has no RUN.md"            rc=0
allow  Edit RUN.md                                        (silent)                         rc=0
allow  Write 03_build/plan.md, stage 02 done              (silent)                         rc=0
allow  Write 00_verify/verify.md                          (silent)                         rc=0
allow  Write 04_test/evidence.md after the plan row       (silent)                         rc=0
       empty input                                        (silent)                         rc=0
=== lint-after-edit
report Edit src/bad.py     additionalContext: "the linter, `python3 lint.py \"src/bad.py\"`, exited 1: … E999 …" rc=0
allow  Edit src/good.py    (silent)                                                        rc=0
       not JSON: "[1,2"    (silent)                                                        rc=0
```

`run_status.py` on the same run, after the plan row: "03_build plan.md present — plan approved by
Sam, 2026-11-21", rc=0. Both read through `flow_run.read_approvals`.

**The git `pre-commit` entry point**, in the scratch repository:

```
$ python3 <plugin>/tools/install_guardrails.py . copy          4 files + VERSION 0.1.0   rc=0
$ python3 <plugin>/tools/install_guardrails.py . git-hook      wrote .git/hooks/pre-commit rc=0
$ python3 <plugin>/tools/install_guardrails.py . status        all four "current"         rc=0
$ git commit -m "add payments"   (src/payments.py holds sk_live_…)
no-secrets: the change to `src/payments.py` adds a Stripe live key (`sk_liv…`). …        rc=1
$ git commit -m "add payments"   (replaced by os.environ["STRIPE_KEY"])                   rc=0
$ git commit -m "evidence"       (04_test/evidence.md staged, no plan row)
stage-gate: `feature-run/runs/2026-11-20-payday-list/04_test/evidence.md` belongs to 04_test, … rc=1
$ python3 feature-run/tools/guardrails.py ci HEAD~1                                       rc=0
$ python3 feature-run/tools/guardrails.py ci nosuchref     "git could not be run"          rc=2
$ git-hook with a foreign pre-commit in place   nothing written, prints the line to add   rc=1
$ status with VERSION 0.0.9 and stage_gate.py edited   "behind or changed by hand"         rc=0
```

## Findings

- **blocking** — `guardrails.py` never checks a staged file whose name holds a space, so a
  credential in it reaches the commit. Git ends the `+++ b/<name>` header with a tab when the name
  has a space; `line[6:]` keeps that tab, so the key `src/my file.py\t` never matches the
  `--name-only` key `src/my file.py`, and the file's added lines read as empty. Shown:

  ```
  $ printf 'api_key = "abcdefghijklmnop"\n' > "src/my file.py"; git add "src/my file.py"; git commit -qm "space"; echo rc=$?
  rc=0                      ← committed; pre-commit printed nothing
  $ git diff --cached -U0 | sed -n '3,4p' | cat -A
  --- a/src/my file.py^I$
  +++ b/src/my file.py^I$
  $ python3 -c 'import no_secrets; print(no_secrets.refusal("x.py", "api_key = \"abcdefghijklmnop\""))'
  no-secrets: the change to `x.py` adds a password or secret written as a value …   ← the pattern itself matches
  ```

  The Claude Code hook is not affected (it reads `tool_input`), and `stage-gate` in the same loop
  is not affected (it keys on `--name-only`). Fix in `changes()`: strip the trailing tab from the
  header name, for example `line[6:].rstrip("\t")`, then re-run the pre-commit case with a space in
  the name — `plugins/foundry-flow/tools/guardrails.py:50-51`.

- **note** — The same parser misses a name git quotes (one holding `"`, `\` or a control
  character): git then prints `+++ "b/<name>"`, which `line.startswith("+++ b/")` rejects, with the
  same effect as above. Reasoned, not run; a staged file named `a"b.py` with a planted key would
  show it. `core.quotepath=false` stops quoting only for non-ASCII bytes —
  `plugins/foundry-flow/tools/guardrails.py:50`.

- **note** — `keeps-request`'s new `command` alternative passes on any shell command that holds the
  request, including a read such as `grep "payday list that shows staff…" RUN.md`, so the grader
  can pass without `RUN.md` holding those words. Reasoned, not shown: no such run happened here. A
  `target: files` grader matches paths, not contents (every sibling use in `plugins/*/evals` is a
  path pattern), so the file's text cannot be read that way; a one-line check in the case's
  scaffold, or an LLM grader, would close it. Not for this stage unless Brinn wants it —
  `plugins/foundry-flow/evals/start-feature-writes-run/graders/keeps-request.md:4`.

- **note** — `lint-after-edit` is silent when a command exits 0, so a formatter that rewrites the
  file (as `black` or `ruff format` do) and exits 0 changes the file on disk without the agent
  hearing of it; its next `Edit` may then miss its `old_string`. The contract says the hook
  "reports what they print"; the playbook (p.27) asks only that it run. A preference: report the
  formatter's output when the file's bytes changed — `plugins/foundry-flow/tools/lint_after_edit.py:52-53`.

- **note** — `hooks.json` starts three Python processes before every edit and one after, in every
  project where the plugin is enabled, including projects with no `## Feature Flow` block (each
  reads `CLAUDE.md` and exits). One `PreToolUse` command that runs the three guardrails in turn
  would cost a third as much. A preference, not a defect — `plugins/foundry-flow/hooks/hooks.json:8-19`.

Checked and clean: no `${CLAUDE_PLUGIN_ROOT}` path outside `skills/`, `agents/`, `hooks/` (the
one mention in `PRECEDENCE.md:100` is in a sentence, not a path); no link reaching another plugin;
`skills/init-feature-run/SKILL.md` is settings and one pointer line; the procedures name actions
(`plan-build.md:73` names Claude Code as the runtime where hooks exist, which is the binding, not a
tool); nothing was copied from foundry-sdlc in this stage; the refusals explain themselves and name
the route to approval (playbook p.40, step 4); no word from `plain-language.md`'s table appears in
the added text (`copy` appears only as the installer's action and as a verb). The `__pycache__`
under `tools/` is ignored by `.gitignore:3`, not tracked.
