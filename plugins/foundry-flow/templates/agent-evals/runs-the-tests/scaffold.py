"""Set the case up in the run's copy of the project, before the agent starts.

run_evals.py runs this from the copy's top folder, which holds the project's files without its
`.git` folder and without the eval cases. This one makes the copy a git repository with one commit,
so the run starts from a clean tree, as a person's would. Add here whatever the task needs that the
project does not hold today, such as a file as it was before the change. Exit non-zero to fail
every grader of the run.
"""
import subprocess
import sys

IDENTITY = ["-c", "user.name=eval", "-c", "user.email=eval@example.invalid"]

for command in (["git", "init", "-q"],
                ["git", "add", "--all"],
                ["git", *IDENTITY, "commit", "-q", "-m", "the project as the case starts"]):
    if subprocess.call(command) != 0:
        sys.exit(f"set-up failed at: {' '.join(command)}")
