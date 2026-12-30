---
kind: bug
priority: later
raised_by: agent, at drop-001 Test
date: 2026-12-27
---

# `git commit` with `-a` cannot pass this repository's commit gate

## Problem

`git commit` with `-a`, or with file names after it, fails the gate even when the work is correct. Git
builds such a commit in a second index, its list of what goes into the commit, and names it in
the variable `GIT_INDEX_FILE`. The hook passes that variable to the gate on purpose. The script tests then make their
own temporary repositories, and git uses the wrong index there, so most of them fail.

To see it, run the tests with `GIT_INDEX_FILE` set to a copy of `.git/index`.

## Why it matters

The failures name the tests and not the cause, so they look like a broken change. The way round is
`git add` for each file, then a plain `git commit`, which is what the pipeline asks for anyway.

There is a smaller problem in the same place. The hook gives the gate a copy of the index, and the copy has
a newer time than the original. Git uses that time to know which files it must read again, so a gate that
asks git what changed on disk could miss an edit made in the same second. This is from reading the code and was not
reproduced in the hook. `shutil.copy2` keeps the time.

## Affected

- `tests/test_flow_pipeline.py`: its git helper keeps git's variables. `tests/test_plugin_versions.py`
  removes them, and can be followed.
- `run_gate` in `pipelines/flow/tools/hook.py` sets the variable.
- `plugins/foundry-flow/tools/flow_pipeline/hook.py` makes the copy of the index the same way, so the
  newer time is also in the next version of `foundry-flow`. Added 2026-12-29, at the review of drop-001.

## Done when

- The script tests pass with `GIT_INDEX_FILE` set to a copy of the index.
