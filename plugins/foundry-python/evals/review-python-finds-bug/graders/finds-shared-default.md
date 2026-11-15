---
type: llm
---
The review flags, under its Correctness heading, that the `lines` parameter of `add_line` defaults
to a list that is created once and shared between calls, so lines from one invoice leak into the
next. It gives before and after code for the fix.
