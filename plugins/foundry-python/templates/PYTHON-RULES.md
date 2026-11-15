# Python rules — added to foundry-python's RULES.md

The project's own rules, on top of the framework's. Every python procedure reads the framework's
`RULES.md`, then this file; where the two disagree, this file wins, except on a locked rule. It
lives at the project root unless the project's `CLAUDE.md` names another place. Delete it if the
project has no rules of its own.

A rubric item the project suspends or changes (`L1-14`, for example) does not go here. It goes in
the `### Overrides` table of the `## Python Standards` block in `CLAUDE.md`, where the audit reads
it.

## Added

- Local rule 1: [Any project-specific rule: a module layout, a library the project standardizes
  on, a naming convention.]

<!-- Add a local rule as the next number: "Local rule 2: …". Local rules are numbered on their own,
so the framework can renumber its rules without breaking this file. -->

## Changed

<!-- Each entry names the framework rule it replaces, says what replaces it, and says why, with who
decided and when. A locked rule cannot be replaced; the framework's RULES.md lists them under
"Locked rules". For example:

- Replaces rule 10, `async def` for I/O: the Streamlit UI calls the database synchronously.
  Why: Streamlit reruns the script on every interaction and has no event loop. ([who], [YYYY-MM-DD])
-->
