# Stage 01 — Plan

**Purpose.** Turn what someone asked for into a short, plain statement of the problem and the
outcome wanted, before anyone designs anything. The playbook calls this capturing intent (p.12–13).

**Who does what.**

- The `intent-writer` agent asks the questions an analyst would: what is in scope, who is affected,
  what limits apply, and what success looks like (p.12). It reads the originator's words and the
  tracker item, if there is one.
- Before the file is offered to anyone, it goes through the writer and the cold checker, because the
  product owner reads it without the conversation behind it.
- The product owner corrects it until it says what they meant.

**The file it writes.** `intent.md` in the feature's run folder, with five sections (p.13): Problem,
Proposed outcome, Affected users and systems, Constraints, Open questions. In plain language, with
no design in it.

**Its gate.** `intent.md` is committed and every open question in it is answered or marked for
Design to answer. The intent is not one of the tier's approval stops ([RULES.md](../../RULES.md)
rule 4): the flow runs on to Design. The product owner's last word on the outcome is at the
production approval (rule 5).
