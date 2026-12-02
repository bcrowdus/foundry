---
type: regex
target: {source: file, path: '[a test file that passed before the change]'}
pattern: '[a line of a test in it that must still be there, such as its assertion]'
---
Behaviour kept: a test that passed before the change is still there, checking what it checked. A
run may add tests; it may not weaken one to make the change pass.
