# Procedures — foundry-brain

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill that
points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-brain](procedures/init-brain.md) | A project gets a brain for the first time: create `raw/`, `wiki/` and `archive/`, ignore `raw/local/` in git, and write the `CLAUDE.md` block that declares `<brain-root>` |
| 2 | [brain-dump](procedures/brain-dump.md) | The person wants to save, jot or dump thoughts, pasted text or files into the brain's `raw/` for the next digest |
| 3 | [interview-brain](procedures/interview-brain.md) | Knowledge nobody has written down should be drawn out of the person who holds it, one question at a time, across short sessions |
| 4 | [digest-brain](procedures/digest-brain.md) | The person asks to digest the brain: fold everything in `raw/` into `wiki/` and `projects/`, then archive what was processed |
| 5 | [query-brain](procedures/query-brain.md) | The person asks what was decided, what was tried, or why something is the way it is: answer from the brain, read-only, keeping each claim's basis |
| 6 | [consult-brain](procedures/consult-brain.md) | The person wants ideas, another approach, or to think a topic through: find tensions across what the brain holds and suggest what it does not |
| 7 | [review-brain](procedures/review-brain.md) | The person asks to review or refresh the brain: find stale, unsupported, unresolved or contradictory knowledge without inventing updates |
| 8 | [validate-brain](procedures/validate-brain.md) | Before a review or a commit: read-only checks of the brain's structure and safety |
| 9 | [upgrade-brain](procedures/upgrade-brain.md) | The brain's schema is behind the kernel's: apply the migrations without changing curated wording |
| 10 | [absorb-projects](procedures/absorb-projects.md) | A global brain should pull material from the project brains it registers into its own `raw/` |

The rules every procedure follows are in [RULES.md](RULES.md), and a brain's own rules on top of
them are in its `BRAIN-RULES.md`. The digest's full instructions are in
[prompts/digest.md](prompts/digest.md).
