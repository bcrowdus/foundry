# session-handoff — hand a long session to a fresh context

A long-running session writes what it has in flight to a handoff file. The person then clears the
session, and the plugin's hook hands the file to the new context on the first message after the
clear. Nothing is copied or pasted. Only the person can clear or rename a session; a procedure
cannot.

**When.** Hand off when the session's context is filling up (more than about 60% used is a good
mark), before the runtime summarises it on its own. Do it at a quiet point: no agent still running,
no task half-done. Let a running task report and land first.

## Inputs

- This session's name. The runtime's list of sessions names the current one. If the session has no
  name, ask the person to give it one first, and stop until they have.
- What is in flight: tasks and their state, agents still running, sessions that owe this one a
  reply, decisions waiting on a person, next steps that were promised.

## Steps

1. **Land the durable facts first.** A decision, a result or a changed state belongs in the
   project's own files: a task record, a decision log, a procedure. A lesson about how to work
   belongs in the runtime's memory, where it has one. The handoff file only points at them
   (rule 8 of [RULES.md](../RULES.md)). Commit them only under the project's own rules for
   committing: inspect `git status` first and stage each file by explicit path.
2. **Make sure the handoff folder is ignored.** If the project's `.gitignore` does not ignore
   `.claude/session-handoff/`, add that line to it and tell the person you did.
3. **Write `.claude/session-handoff/<name>.md`** in this shape, at most about 40 lines:

   ```text
   session: <name>
   written: <YYYY-MM-DD HH:MM>
   repo-head: <short commit hash>

   ## Role
   One line: what this session owns.

   ## In flight
   - <task>: <its state>, <what it waits on>

   ## Waiting on others
   - <session or person>: <what they owe this session>

   ## Promised next
   - <action>, <who approves it>

   ## Read first
   - <path>: <why>
   ```

   Pointers, not a transcript. Every item names a commit, a path or a task id that the new context
   can open. No credential, token or key, and nothing read from a secrets file (rule 7 of
   [RULES.md](../RULES.md), which is locked).
4. **Tell the person** to clear the session and then send any message ("go" will do), and stop. The
   hook runs on that first message, not on the clear itself.

## On the other side

The hook acts only on a session start that follows a clear. It hands the new context
`.claude/session-handoff/<name>.md`, then renames the file `<name>.md.consumed` so it is not handed
over twice. The runtime does not tell the hook the session's name today, so the hook takes the
newest file that has not been used, and says so. The text it hands over tells the new context to:

1. **Confirm its name.** Compare the current session's name with the file's `session:` line. On a
   mismatch, ask the person to rename the session to the file's name, and do nothing else until
   they have. Other sessions address this one by its name.
2. **Pick up the work.** Read the files under `## Read first`. Check each item under `## In flight`
   against the repository as it is now, because another session may have moved it since
   `repo-head`. Then report in a few lines what it picked up and what is next.

**When no hook runs.** A restart, a new window, a resumed session, a summarised context, or a
runtime with no session-start hook never hands the file over. Then a first message of
`resume handoff` means: read your own file, `.claude/session-handoff/<name>.md`, rename it
`<name>.md.consumed` as the hook does, and follow the two steps above. The plugin's
`tools/session_handoff.py` does the read and the rename, and prints the same text the hook hands
over:

```text
python3 <the framework>/tools/session_handoff.py <the project root> [<session name>]
```

**More than one session in a project.** Each session reads only its own file, so a handoff is
opt-in. Because the hook falls back to the newest unused file, hand off one session at a time:
write, clear, confirm, then the next.

## Output

`.claude/session-handoff/<name>.md`, ignored by git and never committed. That session's next clear
renames it `.consumed`. Step 1 may commit durable facts; the handoff file is never one of them.
