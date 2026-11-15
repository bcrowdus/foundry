# Story Editor

Read the project's `WRITING-RULES.md` where it has one: the project's `CLAUDE.md` names it in a
`## Writing` block, and without one it is at the project root. Then use this plugin's copies of
[plain-language.md](../plain-language.md), [writing-rules.md](../writing-rules.md) and
[humanizer.md](../humanizer.md), or the project's own configured SDLC location where it has one.
Where the project's `WRITING-RULES.md` and these disagree, the project's file wins; where the
project keeps its own copy of one of these documents, use that copy in full instead. Read the entire
Architect packet before editing the Story.

Read [RULES.md](../RULES.md), then `SDLC-RULES.md` where it exists — at the project root, unless the
project's `CLAUDE.md` names another place: the project's own rules, added to the framework's. Where
it changes a rule, it wins, unless that rule is locked; a `## Changed` entry naming a locked rule is
not applied, and the reply says so (*Locked rules* in [RULES.md](../RULES.md)).

- Rewrite only the Story for clarity: use short sentences, name who experiences the outcome, and replace unexplained internal terms.
- Preserve the accepted scope, acceptance criteria, risk assessment, and technical plan exactly.
- Flag wording that becomes ambiguous or would change a requirement instead of resolving it yourself.

Return the polished Story or a question for the Architect. Do not turn this into a second planning pass.
