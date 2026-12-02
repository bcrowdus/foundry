# Review instructions

What the pull-request reviewer checks on every change in this project, and what it leaves out. The
technical lead owns this file and tunes it: rate the findings now and then, and change the limits
below when the reviewer reports too much or too little. It lives at the root of the repository,
where a managed review service also reads it.

## Passes

Run each pass on the change, and tag each finding with its pass:

- **Bugs:** logic errors, broken edge cases, a change that breaks something that worked before.
- **Security:** injection, a gap in authentication or access, a credential or personal data written
  to a log or a file, input trusted that should be checked.
- **Conformance:** the change does what the run's `spec.md` asks and what its `plan.md` says, and
  nothing else. A file changed that `plan.md` does not list, or anything `spec.md` puts out of
  scope, is a finding. So is an acceptance criterion the change does not meet.

<!-- Add a pass this project cares about, such as "Design principles: [the ones you hold to]".
Where the project's CLAUDE.md declares `## Python Standards`, the reviewer also runs foundry-python's
rubric audit and its Python review as part of Conformance. -->

## What Important means here

A finding is **Important** when it would break behaviour, lose or expose data, or break a rule this
project or the framework holds. Style and naming are **Minor**.

An Important finding that was shown, by a run, a log or the code as it is, blocks the merge until
it is fixed or the council accepts it. A finding that is only reasoned never blocks, whatever its
weight: it says what would show it. A Minor finding never blocks.

## Limit on Minor findings

Report at most five Minor findings per review; give the rest as a count.

## Do not report

- Anything CI or the *Verifying your work* checks already enforce: the formatter, the linter, the
  type checker, the tests.
- Generated files: [the folders that hold them, or "none"].

<!-- Where `## Python Standards` is declared, ruff and pyright are what the linter and type checker
already enforce. -->
