# session-handoff-resume — load this session's handoff after a clear

A fresh context loads only the handoff file named for its own session, through
`tools/session_handoff_resume.py`, which prints it and renames it `.consumed`. It never takes a
file by any other route (rule 5 of [RULES.md](../RULES.md)). A session with no file of its own gets
the table of unused handoffs and reads none of them; it takes one only when the person runs that
row's `/rename` on purpose. The write half is [session-handoff.md](session-handoff.md).

Read [RULES.md](../RULES.md), then the project's writing rules file where there is one: the file the
`## Writing` block in its `CLAUDE.md` names, or `WRITING-RULES.md` at the project root. Where the two
disagree, the project's file wins, except over a locked rule. Do not apply a `## Changed` entry that
names a locked rule, and tell the person.

## Inputs

- This session's name. The runtime's list of sessions names the current one.
- `.session-handoff/` in the main checkout (ignored by git); the script finds it, also from a
  worktree.

## Steps

1. **Take the name** of this session from the runtime.
2. **Run the script** from the project root with that name in double quotes, since real names hold
   spaces and brackets:

   ```text
   python3 <the framework>/tools/session_handoff_resume.py "<name>"
   ```

   `<the framework>` is this plugin's install location. The script loads the file and renames it
   `<name>.md.consumed`. Never rename a handoff file by hand. Where the script cannot run, read only
   `.session-handoff/<name>.md`, treat the verdict as `ask`, then rename it `.consumed`.
3. **On a load, obey the verdict** the script prints before the file. Read the files under
   `## Read first` either way, from the checkout the `worktree:` line names.
   - `verdict: auto`: ask the `## Open questions` first, if any, then run `## Next` with no further
     go.
   - `verdict: ask — {reasons}`: report in a few lines what you picked up, the reasons and what is
     next, and wait.

   An automatic start never skips the person's yes for anything that needs one: a write to a live
   system, a message sent outside the project, or an approval the project keeps for a person.
4. **On no file,** the script prints `no handoff named <name>` and a table
   (`# | Session Handoff File | Session Rename`), or `no unused handoffs`. Tell the person no
   handoff carries this session's name, show the table as printed, read no file, and stop. To take
   one, they run that row's `/rename` command and then type
   `/foundry-productivity:session-handoff-resume` again.

## Output

The loaded handoff in this context, and its file renamed `.consumed`; or the table and nothing
changed. This procedure does not commit.
