# session-handoff — hand a long session to a fresh context

A long-running named session writes what it has in flight to a handoff file named for the session.
The person then clears the session and types `/foundry-productivity:session-handoff-resume`, which
loads that file into the new context ([session-handoff-resume.md](session-handoff-resume.md)). Nothing is copied or pasted. Only
the person can clear or rename a session; a procedure cannot.

**When.** Hand off when the session's context is filling up (more than about 60% used is a good
mark), at a quiet point, before the runtime summarises it on its own. The person decides when:
write one only when they ask.

Read [RULES.md](../RULES.md), then the project's writing rules file where there is one: the file the
`## Writing` block in its `CLAUDE.md` names, or `WRITING-RULES.md` at the project root. Where the two
disagree, the project's file wins, except over a locked rule. Do not apply a `## Changed` entry that
names a locked rule, and tell the person.

## Inputs

- This session's name. The runtime's list of sessions names the current one. If the session has no
  name, ask the person to give it one first, and stop until they have.
- What is in flight: open tasks, sessions waiting on a reply, commits awaiting a yes, promised next
  steps.
- Optional typed parameters, in free text: `[kind: …] [start: …] [next: …]`

## Kind, start and next

- **`kind:`** is one of four. `chain`: a stage was just committed and the next stage is still to
  run. `mid-stage`: a stage is still open. `role`: a long-running session with a standing job.
  `adhoc`: anything else. Not typed, infer it in that order. A kind outside the four is refused:
  ask which one is meant.
- **`start:`** is `auto` or `ask`. Not typed, it is `auto` with a `## Next` and `ask` without one.
  `mid-stage` is always `ask`.
- **`next:`** fills `## Next` word for word, in the person's words, never reworded. Without
  `next:`, `## Next` is taken from the request ("hand off, then run the tests"); with nothing said,
  it is left out, so `start:` is `ask`. `next:` always runs after the resume, in the resumed
  session, never before the handoff. With `next:` given, choose the `## Read first` files that
  action needs.

## Steps

1. **Land the durable facts first.** A decision, a result or a changed state belongs in the
   project's own files or in the runtime's memory, not in the handoff (rule 4 of
   [RULES.md](../RULES.md)). The handoff points at them. Ask before any commit.
2. **Find the handoff folder and make sure it is ignored.** The folder is `.session-handoff/` in
   the project's main checkout, so every worktree shares it. The main checkout is the parent of the
   folder that `git rev-parse --path-format=absolute --git-common-dir` prints; outside git it is the
   project root. If the main checkout's `.gitignore` does not ignore `.session-handoff/`, add that
   line to it and tell the person you did.
3. **Write `<main checkout>/.session-handoff/<name>.md`** in this shape, at most about 40 lines:

   ```text
   session: <name>
   written: <YYYY-MM-DD HH:MMZ>
   repo-head: <short commit hash>
   worktree: <the checkout this session works in>
   kind: <role|chain|mid-stage|adhoc>
   start: <auto|ask>
   record: <path of the file that records this run, when there is one>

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

   ## Next
   <one action, from next: or the request>

   ## Open questions
   - <question to ask before ## Next runs>
   ```

   `written:` is UTC with a `Z` (`date -u '+%F %H:%MZ'`); one with no zone resumes as `ask`. Each
   `## Read first` entry starts with its path, relative to `worktree:`. `worktree:` is what
   `git rev-parse --show-toplevel` prints, and `repo-head:` is that checkout's commit; leave
   `worktree:` out outside git. Leave an empty section out. Pointers, not a
   transcript. Every item names a commit, a path or a task id that the new context can open. No
   credential, token or key, and nothing read from a secrets file (rule 3 of
   [RULES.md](../RULES.md), which is locked).
4. **Read back, then tell the person how to resume, and stop.** Read back the kind, the start and
   `## Next`, so the person can correct any of them before the reset; a correction rewrites the
   file. Advise clearing the session, then `/foundry-productivity:session-handoff-resume`. A new
   session with the same name also works. Work the request names after the handoff goes in
   `## Next` and is not done here.

## On the other side

The new context follows [session-handoff-resume.md](session-handoff-resume.md). Only the session
with that name loads its file. Nothing loads on a clear by itself.

## Output

`.session-handoff/<name>.md` in the main checkout, ignored by git and never committed. Only top-level `*.md` files are
read, so a `.md` in a subfolder is never taken for a handoff. Step 1 may commit durable facts, each
on a yes; the handoff file is never one of them.
