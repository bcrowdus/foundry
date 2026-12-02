# init-feature-run — set a project up to use the feature flow

Give a project its `feature-run/` folder, declare it in the project's `CLAUDE.md`, and offer the
other pieces of the flow one at a time, in the order the playbook adopts them. Nothing past the
folder and its declaration is installed without the person's yes.

## Inputs

- The project root: the current working directory.
- What the person said when asking: which pieces they want, who holds each approving role, and the
  project's build, test and lint commands, if they gave them.
- From the framework: [templates/feature-run/CLAUDE.md](../templates/feature-run/CLAUDE.md) (the
  router), [templates/FLOW-RULES.md](../templates/FLOW-RULES.md),
  [templates/verifying-your-work.md](../templates/verifying-your-work.md),
  [templates/REVIEW.md](../templates/REVIEW.md),
  [templates/agent-evals/](../templates/agent-evals/README.md),
  [templates/ci/evals.yml](../templates/ci/evals.yml),
  [templates/maintain/](../templates/maintain/README.md),
  [templates/ci/maintain.yml](../templates/ci/maintain.yml), and
  [tools/install_guardrails.py](../tools/install_guardrails.py), which copies the git and CI
  guardrails, the eval runner and Maintain's two scripts into the project.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`, if it has one.

## Steps

1. **Read the project's `CLAUDE.md`.** If it already has a `## Feature Flow` block, the project is
   set up: report what it declares, bring the copied guardrails up to date (step 5), and change
   only what the person asks for. If it says the project uses foundry-sdlc,
   stop: a project uses one of the two, never both. If there is no `CLAUDE.md`, this procedure
   creates one.
2. **Make the folder.** Create `feature-run/` with:
   - `CLAUDE.md`, copied from the router template unchanged;
   - `runs/`, empty but for a `.gitkeep` file, so git keeps the folder.

   Do not copy the stage contracts. They are read from the framework, so a framework update fixes
   them. If `feature-run/` already exists, write only what is missing, and list what was there.
3. **Write the `## Feature Flow` block** at the end of the project's `CLAUDE.md`, keeping every line
   already there:

   ```markdown
   ## Feature Flow

   - **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
   - **Project rules:** `feature-run/FLOW-RULES.md`
   - **Hooks:** none
   ```

   Where the person wants no `FLOW-RULES.md`, the second line reads
   `- **Project rules:** none; foundry-flow's RULES.md applies as shipped`. The **Hooks:** line lists
   each guardrail the project turns on, by name, separated by commas; step 4 fills it. foundry-flow's
   hooks are installed with the plugin, and each does nothing in a project whose **Hooks:** line
   does not name it.
4. **Offer each other piece, in this order, asking one at a time.** Take each answer the person
   already gave; ask only for the rest.
   1. **`FLOW-RULES.md`**, the project's own rules: copy the template into `feature-run/` and fill
      local rule 1 with who holds each role (product owner, release manager, technical lead), in
      the person's words. Leave `## Changed` empty: a project replaces a framework rule only by its
      own decision.
   2. **The *Verifying your work* section** in the project's `CLAUDE.md`: copy the template's
      section to the end of the file, and fill in the build, test and lint commands. Take each from
      what the person said, or from the project's own files (a `package.json` script, a
      `pyproject.toml` or `Makefile` target), and write "none" where the project has no such
      check. Fill the **Formatter:** line the same way. Where the person wants a check kept to the
      edited file, write `{file}` where the file's path goes. Write the section with the commands
      you have, even when one is still missing: leave a missing one as the template's `[...]`,
      which no hook runs, and ask for it in the report.
   3. **`REVIEW.md`**, the pull-request reviewer's instructions: which passes it runs, what counts
      as Important, how many Minor findings it reports, and what it leaves out. Copy the template to
      the repository root, unless a `REVIEW.md` is already there: then report it and change
      nothing. Fill the *Do not report* list's generated folders from the person's answer, or leave
      the `[...]` and ask for it in the report. The technical lead owns the file and tunes it.
   4. **The guardrails**, one at a time, each by adding its name to the **Hooks:** line. Say what
      each does before asking:
      - `protect-paths` refuses an agent's edit to a path listed under `## Protected paths` in
        `FLOW-RULES.md`. Ask which paths to list: generated files, a frozen package, migrations.
        Write the list only with the person's answer; with no answer, turn the hook on with the
        list empty.
      - `lint-after-edit` runs the **Formatter:** and **Linter:** commands after each edit and shows
        the agent what they print when they fail. It never installs either one.
      - `no-secrets` refuses an edit that adds a credential: a key, a token, a private key, a
        password written as a value or in a URL.
      - `stage-gate` refuses a write into a run's stage folder before the stage before it is done
        and, where the tier keeps one, approved (rule 2).
      - `lock-tests` asks the person before an agent edits a run's test once the run has committed it, so a
        build cannot change its own test to pass. The test is the one `plan.md`'s *Proof* table
        names. It asks; it never refuses.
      - `plan-sync` warns the agent after it edits a file that no run being built lists in its
        `plan.md`, so the plan stays in step with the change. It warns; it never refuses.
      - `production-gate` refuses a step that reaches production, a shell command or a tool the
        agent calls, until every run with the technical lead's merge row also has the release
        manager's production row (rule 5). It refuses nothing until the project names its
        production steps, so ask for them: the command or tool that releases to production, in the
        person's words. Write each as a pattern under `## Production steps` in `FLOW-RULES.md`, a
        tool as `tool: <its name>`. With no answer, turn the hook on with the list empty, and say
        in the report that it refuses nothing yet.
   5. **The git `pre-commit` hook, the CI step and the deploy job's check**, once `no-secrets`,
      `stage-gate` or `production-gate` is on. The other four guardrails run only under Claude
      Code: they guard an agent's edit as it happens, and a git hook can neither ask nor warn an
      agent (Brinn, 2026-11-15 and 2026-12-01). These run the three outside Claude Code: at each
      commit, on each change CI builds, and as the first step of the deploy job. Git, CI and the
      deploy job cannot reach the framework's install folder, so the scripts are copied into the
      project. On the person's yes, from the project root:

      ```bash
      python3 <the framework>/tools/install_guardrails.py . copy
      python3 <the framework>/tools/install_guardrails.py . git-hook
      ```

      The first copies the scripts and a `VERSION` file into `feature-run/tools/`; the second writes
      the hook into git's hooks folder. Where another `pre-commit` hook is already there, it writes
      nothing and prints the one line to add to that hook: report it, and do not edit that hook.
      For CI, give the person the command their CI runs on each change, with the branch it merges
      into: `python3 feature-run/tools/guardrails.py ci origin/main`. Where `production-gate` is on,
      give them the command their production deploy job runs first, which fails the job until the
      release is authorized: `python3 feature-run/tools/guardrails.py production`. There is no git
      hook for it: a deploy is not a commit. Do not write the CI or deploy file: the project's
      pipeline is its own.
   6. **Evals for the project's own agent set-up**, last, because they test everything above: real
      tasks from the project's work, re-run whenever `CLAUDE.md`, `.claude/` or the flow's own files
      change, with a pass rate CI enforces. Say before asking that each case run is a full agent
      session and costs what one costs, and that CI needs an `ANTHROPIC_API_KEY` secret the
      project adds itself. On the person's yes:
      - copy the template's `README.md` and its example case folder into an `evals/` folder at the
        project root, unless `evals/` is already there: then report it and change nothing;
      - add `evals/results/` to the project's `.gitignore`;
      - run `install_guardrails.py . copy` if the guardrails item above did not, so
        `feature-run/tools/run_evals.py` is there;
      - copy the CI template to `.github/workflows/evals.yml` where the project uses GitHub
        Actions and has no file of that name. It is a workflow of its own and changes none already
        there, unlike the guardrails item's lines, which go into the project's existing pipeline.
        Otherwise give the person its run line,
        `python3 feature-run/tools/run_evals.py . --pass-rate 0.9`, for their own pipeline.

      Leave the example's `[...]` for the person: its task and checks come from their own work.
      Say in the report that the example cannot run until they fill it, and that the README says
      how to write twenty to fifty cases.
   7. **Maintain**, last of all, and only to a project that has deployed: at least one run under
      `feature-run/runs/` has the release manager's `production` row in its *Approvals* table and
      a date under Done in its stage 05 row. Where none has, do not offer it; say in the report
      that Maintain is offered once the first release has gone out, since it watches production
      and there is nothing yet to watch. Say before asking that a scheduled check watches one
      metric, starts the `monitor` agent past 2σ, and that each monitor run is a full agent session
      and costs what one costs. On the person's yes, ask one at a time for what they did not give:
      - **the service owner**, who triages each finding: add them to local rule 1 of
        `FLOW-RULES.md`, in the person's words. With no answer, say the technical lead triages;
      - **the metric**, one with a stable history, such as the CI test failure rate or the
        post-deploy error rate, **which side of it is bad**, and **the command that prints one
        reading**;
      - **any runbook** the monitor may run past 3σ, such as a rollback. Write one under
        `## Runbooks` in `FLOW-RULES.md` only with the release manager's own approval, their name
        and the date they gave it; with none, the monitor only proposes a fix.

      Then:
      - copy the template's `bands.json` and `README.md` into `feature-run/maintain/`, and fill in
        the metric's name, its history file's name and its `direction`;
      - add `feature-run/maintain/data/` to the project's `.gitignore`: the history and the log
        live there, never in git;
      - run `install_guardrails.py . copy` if no item above did, so `check_bands.py` and
        `start_monitor.py` are in `feature-run/tools/`;
      - for the schedule, ask which of the two the project uses. Where it uses GitHub Actions and
        has no `.github/workflows/maintain.yml`, copy the CI template there and fill in the
        reading's command. Otherwise give the person the cron line from the template's
        `crontab.txt`, filled in, and say it runs in a clone kept for the job alone. Do not edit a
        crontab or a scheduler.

      Say in the report that the first readings build the baseline, so no band is judged until
      the history holds `min_readings` readings.
5. **Bring the copied guardrails up to date**, when `feature-run/tools/` already exists. Run
   `install_guardrails.py . status` and report what it prints. Where a copy is missing, or differs
   from the framework's, ask, then run `copy`. A copy that differs may have been changed by hand on
   purpose: say so when asking. A framework update never changes the copies; this step does.
6. **Report** each file written or changed, the block as written, the hooks turned on, the
   production steps named, whether evals and Maintain were set up, and each piece the person
   declined. Commit
   nothing: say that the first run's Verify stage commits the set-up, unless the person commits it
   first.

**Where Python cannot run**, copy `flow_run.py`, `no_secrets.py`, `stage_gate.py`,
`production_gate.py` and `guardrails.py` from the framework's `tools/` into `feature-run/tools/` by
hand, write the framework's version from its `plugin.json` into `feature-run/tools/VERSION`, and
give the person the hook's one line, `python3 feature-run/tools/guardrails.py pre-commit`, to put in
their `pre-commit` hook.

Do not run `git init`, and do not commit. The person commits the files when they choose.
