# Stage 04 review, round 2 — range c2ab06a..2206741

Verdict: PASS — 0 blocking, 0 notes

Checked only round 1's blocking finding, and the lines the fix commit `4f83e48` changed in
`plugins/foundry-flow/tools/guardrails.py:32-66`. The other two commits in the range add the round 1
review file and its record in `RUN.md`. Nothing under `plugins/foundry-sdlc/` or `shared/` changed.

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
```

The eval was not re-run: the fix changes no skill, procedure, template or eval file, only
`tools/guardrails.py`, which no eval case runs. Round 1's run of it stands (rc=0, five cases 1.00).

**The git `pre-commit` entry point**, with the fixed `guardrails.py` re-copied into the round 1
scratch repository (`install_guardrails.py . status` shows it "current"). Each case stages one file
holding `api_key = "abcdefghijklmnop"` and commits:

```
[src/my file.py]   no-secrets: the change to `src/my file.py` adds a password or secret …   rc=1
[src/a"b.py]       no-secrets: the change to `src/a"b.py` adds …                            rc=1
[src/a\b.py]       no-secrets: the change to `src/a\b.py` adds …                            rc=1
[src/a*b.py]       no-secrets: the change to `src/a*b.py` adds …                            rc=1
[src/ü.py]         no-secrets: the change to `src/ü.py` adds …                              rc=1
[src/plain.py]     no-secrets: the change to `src/plain.py` adds …                          rc=1
$ git commit  (src/ok.py, no credential)                                                     rc=0
$ git commit  (src/old.py: x=1 → x=2 beside a key already committed)                        rc=0
$ git commit  (04_test/evidence.md staged before the plan approval)   stage-gate: … refused   rc=1
$ python3 feature-run/tools/guardrails.py ci HEAD~2   (range holds the seeded key in src/old.py)
no-secrets: the change to `src/old.py` adds an AWS access key (`AKIAIO…`). …                rc=1
$ python3 feature-run/tools/guardrails.py ci HEAD~1   (one commit adding `src/ci leak.py` with a ghp_ token)
no-secrets: the change to `src/ci leak.py` adds a GitHub token (`ghp_ab…`). …               rc=1
```

## Findings

None. Round 1's blocking finding is fixed and shown: the space-named file is refused at the commit
and in the CI form, and the names round 1's second note reasoned about (a quote, a backslash) are
refused too. The `--literal-pathspecs` flag keeps a `*` in a name from being read as a pattern
(`src/a*b.py` above). What the fix still allows is unchanged: a clean file, an edit beside a key
already committed, and the earlier `stage-gate` refusal.
