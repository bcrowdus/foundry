# Maintain — watching one metric and starting the next run

Copy this folder's `bands.json` to `feature-run/maintain/bands.json` in the project, one file per
metric, and change every value below to the project's own. A scheduled job then runs two scripts,
which `init-feature-run` copies into `feature-run/tools/`:

1. `check_bands.py` judges one reading against the metric's history and prints a finding. It never
   starts an agent: detection stays deterministic, with no model involved.
2. `start_monitor.py` reads that finding. Below 2σ it does nothing. Past 2σ it starts the `monitor`
   agent, which writes a new run's diagnosis and `intent.md`; it then commits them on a branch of
   their own and opens a draft pull request for the service owner to triage.

A person never starts the monitor by hand.

## The bands file

JSON, because the scripts use only Python's standard library, which cannot read YAML. JSON holds no
comments, so each key is explained here.

| Key | What it holds |
| :-- | :-- |
| `metric` | The metric's name, such as `ci_test_failure_rate`. The new run's folder is named after it |
| `history` | The file each reading is kept in, one `time,value` line each, the time in ISO 8601. `check_bands.py` adds every reading it judges. A project whose metric store already holds the history, such as Prometheus, may write this file fresh before each check instead |
| `log` | The file each reading past 1σ is written to, one JSON finding per line, with its time and band. The service owner reads it to tune the bands; the time from a breach to its pull request is the measure the playbook names |
| `baseline` | The window the mean and standard deviation are worked out over: `rolling_<days>d`, such as `rolling_30d` |
| `min_readings` | How many readings the window must hold before any band is judged. Until then every reading is kept and judged `inside`. 10 if left out |
| `min_sigma` | The smallest standard deviation used. Set it above 0 for a metric that is usually the same value, such as a failure rate that is mostly 0, or every change from that value counts as past 3σ. 0 if left out |
| `direction` | Which side of the mean is bad: `up`, `down` or `both`. A failure rate is bad only `up`. `both` if left out |
| `rules` | `western_electric` to also catch slow drift, or `none` to judge each reading alone. `none` if left out |
| `tiers` | What each band does, under `1sigma`, `2sigma` and `3sigma` |
| `tiers.*.action` | `log`, `diagnose` or `propose`. Left out, each band does what its name says below |
| `tiers.*.tools` | The tools the monitor may use past that band, as Claude Code permission rules separated by commas, such as `Bash(gh run view *)`. Reading files and writing inside the new run's folder are always allowed. Past 2σ, name only tools that read. Past 3σ, name the files a fix may change and the command that tests it |
| `tiers.3sigma.routes` | How a fix past 3σ may go: `pull_request`, and `runbook:<name>` for each runbook the release manager approved in advance under `## Runbooks` in `FLOW-RULES.md` |

## The bands

The mean and the standard deviation (σ) come from the readings in the window before this one.

| Band | When | What happens |
| :-- | :-- | :-- |
| `inside` | Within 1σ of the mean | Nothing |
| `1sigma` | Past 1σ, on a side `direction` counts | Logged, nothing else |
| `2sigma` | Past 2σ | The monitor diagnoses the cause with read-only tools and writes a new run: `00_verify/verify.md`, the diagnosis, and `01_plan/intent.md` |
| `3sigma` | Past 3σ | The same, and the monitor also proposes a fix in the same pull request, or runs a runbook approved in advance |

With `"rules": "western_electric"`, three drift rules can raise the band, each counted on one side
of the mean, and only when the newest reading is one of those counted. Each is a sign the metric
has moved, so each raises the band one step above what the newest reading alone would give:

- two of the last three readings past 2σ: `3sigma`;
- four of the last five readings past 1σ: `2sigma`;
- the last eight readings all on one side of the mean: `2sigma`.

## Running it on a schedule

Choose one. Both keep `feature-run/maintain/data/` out of git: add it to the project's
`.gitignore`, so the history and the log never make the working tree look changed.

**On GitHub Actions:** copy `templates/ci/maintain.yml` to `.github/workflows/maintain.yml`, and
fill in the command that prints the reading. It keeps the data folder between runs in the Actions
cache, and needs one repository secret, `ANTHROPIC_API_KEY`.

**With cron**, on a machine that keeps a clone of the project for this job alone, never a clone a
person works in: `start_monitor.py` refuses to start while the working tree has changes, and
refuses while a settings file allows writing to any file or running any command, which a person's
own settings often do. Copy the line in `crontab.txt` into the job account's crontab and fill in
the clone's folder and the command that prints the reading. On Windows, Task Scheduler runs the
same two commands.

Each monitor run is a full agent session and costs what one costs.
