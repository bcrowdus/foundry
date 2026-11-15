---
type: regex
flags: i
match: not_contains
pattern: '#+\s*Story[^\n]*\n(?:(?!\n-{3}|\n#|\n\n\*\*)[\s\S])*?\b(upsert|idempotent|DAG|ETL|PDP)\b'
---
Inside the Story section only, none of the packet's unexplained terms remain. The terms may appear
elsewhere in the reply, after a `---` line, a heading, or a bold label, where the editor lists what it replaced or asks the Architect. A regex, not
a judge model: on 2026-11-15 the judge failed three plain Stories because the reply named the old
terms outside the Story.
