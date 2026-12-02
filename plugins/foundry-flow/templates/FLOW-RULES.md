# Flow rules — added to foundry-flow's RULES.md

The project's own rules, on top of the framework's. Every foundry-flow stage reads the framework's
`RULES.md`, then this file; where the two disagree, this file wins, except on a locked rule. It
lives in the project's `feature-run/` folder unless the project's `CLAUDE.md` names another place.
Delete it if the project has no rules of its own.

## Added

- Local rule 1: [Any project-specific rule: who holds each approving role, and the service owner
  who triages what Maintain finds; what counts as production, a check every change must pass, a
  ruling the project has settled.]

<!-- Add a local rule as the next number: "Local rule 2: …". Local rules are numbered on their own,
so the framework can renumber its rules without breaking this file.

A settled ruling is a local rule quoted word for word, with who decided and when. The choice rubric
counts a partial match to one. -->

## Protected paths

<!-- Files no agent edits, one pattern in backticks per line. The protect-paths hook refuses an
agent's edit to any of them; a person may still change one. `*` matches any characters, `/`
included, and a pattern ending in `/` names a folder and everything in it. For example:

- `db/migrations/`
- `src/generated/*`
-->

## Production steps

<!-- The steps that reach production, one pattern in backticks per line. The production-gate hook
refuses each until every run with the technical lead's merge row also has the release manager's
production row (rule 5). A command matches when it is the pattern, or the pattern followed by more
arguments; `*` matches any characters, spaces included. A pattern starting `tool:` is matched against
the name of a tool the agent calls. With none listed, the gate refuses nothing. For example:

- `npm run deploy:prod*`
- `tool: mcp__deploy__release_production`
-->

## Runbooks

<!-- The commands Maintain's monitor may run past 3σ, each approved in advance by the release
manager. Her approval here is the approval before production (rule 5) for that command only, so the
production-gate lets it through. One line each, in exactly this shape, or it is not a runbook:

- `rollback-deploy`: `./scripts/rollback.sh` — approved by [name], release manager, YYYY-MM-DD

The command is matched as a production step is: itself, or followed by more arguments. Write a line
only with the release manager's own approval, their name, and the date they gave it. -->

## Changed

<!-- Each entry names the framework rule it replaces, by number, says what replaces it, and says why,
with who decided and when. A locked rule cannot be replaced; the framework's RULES.md lists them
under "Locked rules". For example:

- Replaces rule 4, the approvals tier S keeps: the technical lead also approves the plan.
  Why: our tier M work touches the billing module, which has no tests yet. ([who], [YYYY-MM-DD])
-->
