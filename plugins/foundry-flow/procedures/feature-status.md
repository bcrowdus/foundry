# feature-status — report where each run stands

Report each run in the project's `feature-run/runs/`: each stage's file, and each approval the
run's tier keeps. **A file that exists is never reported as approved.** An approval is a row in the
run's `RUN.md` *Approvals* table, and nothing else (rule 2 of [RULES.md](../RULES.md)).

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block; `feature-run/` when it names none.
- From the framework: [tools/run_status.py](../tools/run_status.py).
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`, if it has one: a
  project rule may change which approvals a tier keeps (rule 4 is not locked). Where it does, say
  so beside the script's report, since the script reads the framework's tiers only.

## Steps

1. **Run the script**, from the project root:

   ```bash
   python3 <the framework>/tools/run_status.py <the workspace folder>
   ```

   It exits 0 when it read every run, 1 when an approval row is malformed, and 2 when the workspace
   has no `runs/` folder. Report its output as it printed it.
2. **Where Python cannot run, read the same files by hand, by the same rules.** For each folder in
   `runs/`, read its `RUN.md`:
   - **The tier** is the **Tier:** line; High-risk on the **Risk:** line counts as tier L. "Not
     set" means it is not yet known which approvals are needed.
   - **The approvals each tier keeps:** S — merge and production; M and L — plan, merge and
     production.
   - **Each stage's file**: `00_verify/verify.md`, `01_plan/intent.md`, `02_design/spec.md`,
     `03_build/plan.md`, `04_test/evidence.md`, `05_deploy/review.md`. Report each present or
     missing.
   - **An approval is recorded** only by a row in the *Approvals* table with seven cells: number;
     stage; what it approves (`plan` at `03_build`, `merge` or `production` at `05_deploy`); who;
     their role (`technical lead` for plan and merge, `release manager` for production); a
     `YYYY-MM-DD` date; and how it was recorded, starting `merge:`, `review closed:` or `message:`.
     A row of any other shape is malformed: report it as malformed, not as approved. Ignore rows
     inside `<!-- -->` comments.
   - For each approval the tier keeps with no row, report **not approved**, even when the stage's
     file exists.
3. **Report** each run with its tier, each stage's file, and each approval as approved (by whom and
   when), not approved, or malformed. Change no file.
