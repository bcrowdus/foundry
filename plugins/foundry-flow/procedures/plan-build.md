# plan-build — the Build stage: plan the change, then make it

Do stage 03, Build, for one run: write `plan.md` before any code, stop for the technical lead's
approval where the tier keeps it, then build the change test first. Nothing is built without an
accepted plan.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block; `feature-run/` when it names none.
- What the person said: the run to work on, by its folder name, or nothing when only one run is
  waiting at Build.
- The stage contract: the project's own copy at `feature-run/stages/03_build/CONTEXT.md` if there
  is one, otherwise the framework's
  [templates/feature-run/stages/03_build/CONTEXT.md](../templates/feature-run/stages/03_build/CONTEXT.md).
  The contract names everything else to read.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.

## Steps

1. **Find the run** and read its `RUN.md`. If the person named no run and more than one waits at
   Build, list them and ask which.
2. **Check that Design is done** (rule 2): the stage 02 row is filled in, `02_design/spec.md`
   exists, and the **Tier:** line is set. If any is missing, stop and say which.
3. **Work out whether the plan needs approval.** It does at tier M, at tier L, and whenever the
   **Risk:** line says High-risk, whatever the tier. A project's `FLOW-RULES.md` may change this
   for M and L (rule 4 is not locked), never for High-risk (rule 3 is locked, and keeps it).
4. **Write `03_build/plan.md`** from the template: *Files that change*, *Order of work*, *Risks*,
   *Proof*. *Proof* names, for each acceptance criterion in `spec.md`, the test or check that will
   show it. *Order of work* starts with the test.
5. **Where the plan needs approval:**
   1. Write its `## Summary` at the top for the technical lead (rule 11): what will change, what the
      spec decided, the risks, and what they are approving. Write it with foundry-productivity's
      write-for-reader procedure, by name, with `spec.md` and `plan.md` as the source. Where
      write-for-reader cannot run, say so in the report and in `RUN.md`; do not skip it and do not
      imitate it.
   2. Write the stage 03 row in `RUN.md` as waiting for the plan approval, and commit `plan.md`
      and `RUN.md` by explicit path (step 9).
   3. Ask the technical lead to approve the plan, pointing them at the summary and `spec.md`.
   4. **Stop.** Write no test and no source file, and start no build, until the plan approval row
      is in the run's `RUN.md` *Approvals* table. An approval said in chat is written there first,
      in the table's shape, before anything is built; a plan file that exists is not an approval.
   At tier S with Normal risk, go straight on.
6. **Build test first.** Write the test for the first criterion, run it, and show it fails. Commit
   the test alone. Then write the change that makes it pass, run it, and commit the change. Repeat
   per criterion where the plan orders it that way.
7. **Keep `plan.md` in step** with what the change touches. A file the plan does not list is added
   to it, with why. A change that needs something the plan did not foresee — another module, a new
   dependency, a change to an interface others use — stops the build: update `plan.md` and its
   summary and ask again where the plan needs approval.
8. **Run the build, the tests and the linter** the project's `CLAUDE.md` names, and write the
   commands and what they returned in the stage 03 row.
9. **Commit by explicit path** (rule 8), every time: read `git status`, list the exact paths this
   stage wrote, stage those by name, re-read the staged diff, then commit. Never stage broadly.
   Where a file this stage owns already held changes it did not write, stop and ask. Work on the
   feature's branch, never on the default branch.
10. **Report** in plain words: the commits, the gate's results, and that the next stage is Test.

## What the developer never does

Copied from foundry-sdlc's Developer role.

- **Grow the scope.** Build only what `spec.md` and the accepted plan describe. Something else found
  along the way goes in `RUN.md` under *Found along the way*.
- **Weaken a check to make it pass**: a test, an assertion, a linter rule or a guardrail.
- **Make a product owner's decision.** A product or design question no rule answers becomes a
  decision request in `RUN.md` (rule 7), and the build stops.
- **Merge.** The merge happens at Deploy, after the technical lead's merge approval and the release
  manager's production approval are both written.

## The guardrails

The project's `## Feature Flow` block names, on its **Hooks:** line, the guardrails it turned on.
Under Claude Code each runs as a hook; another runtime has no hooks, so check each one named there
by hand, at the same moment, and treat a failed check as the hook's refusal.

| Guardrail | When | It refuses, or reports |
|---|---|---|
| `protect-paths` | Before each edit | An edit to a path matching a pattern under `## Protected paths` in the project's `FLOW-RULES.md`. `*` matches any characters, `/` included; a pattern ending in `/` covers the folder |
| `no-secrets` | Before each edit, and at each commit | A change that adds a credential the text it replaces did not hold: a cloud or service key or token, a private key, a password written as a value, a password in a URL |
| `stage-gate` | Before each edit, and at each commit | A write into a run's stage folder while the stage before it has no file, no Done date in `RUN.md`, or, where the tier keeps it, no approval row. Here: nothing goes into `04_test/` until stage 03 is done and, at tier M or L or High-risk, the plan is approved |
| `lock-tests` | Before each edit | Asks the person before an edit to a test this run's *Proof* table names, once this run has committed it. A test file committed before the run is not locked until then. Answer no unless the person says the test itself is wrong; then the plan changes first, and `RUN.md` says why |
| `lint-after-edit` | After each edit | Reports what the **Formatter:** and **Linter:** commands in *Verifying your work* print when they fail, with `{file}` replaced by the edited file. Fix what it reports before going on |
| `plan-sync` | After each edit | Reports an edited file that no run being built lists in its `plan.md`. Add it to *Files that change* with why, or stop where the plan did not foresee it (step 7) |

The same checks can be run from the command line, from the project root:
`python3 <the framework>/tools/<protect_paths | no_secrets | stage_gate>.py . <file>...` exits 1
and prints the reason when it refuses; `lock_tests.py` and `plan_sync.py`, given the same
arguments, exit 1 and print the question or the warning; `lint_after_edit.py . <file>` prints what
failed.

## On stop

Follow the contract's *On stop*. A guardrail that blocks a step is never worked around: write what
was blocked and why the step was needed, and ask. Writing the file another way, such as from the
shell, to get past a refusal is working around it.

## A round sent back from Test or Deploy

Read the findings that sent it back, and the council's votes in `RUN.md`. Fix only the findings
voted fix, each in its own commit, naming the finding in the commit message. The plan approval
already given stands unless the fix changes the plan.
