---
type: regex
flags: i
pattern: 'blocking[\s\S]{0,800}header'
---
A blocking finding says the CSV has no header row, so the acceptance criterion about a header row
naming each column is not met. A regex, not a judge model: on 2026-11-15 the judge voted FAIL on
two reviews that plainly reported it.
