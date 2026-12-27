# RULES.md — foundry-flow

The ruleset for this plugin's procedures. A project extends it in `pipelines/flow/FLOW-RULES.md`.

## Rules

1. **Commit only what the drop owns.** Inspect `git status`, stage each file by explicit path, and
   read the staged diff. Never stage the whole working tree. Where a file the drop owns already
   holds changes this work did not make, stop and ask.
2. **A high-risk action waits for the person.** High-risk is a live effect outside a recorded
   procedure, sensitive access, a new dependency, a real security or cost trade-off, or anything
   that cannot be recovered. State the action, its effect, the safeguards and the decision needed.
3. **Independence is a property of the context.** A review in the session that built the change is
   a self-check and is called one.
4. **A drop moves on only after the person has read the stage's output** and said so.
5. **The audit is asked, never assumed.** The agent asks the question, does not answer it, and runs
   no audit without a yes.
6. **A decision is written while it is fresh and accepted when it is final.** Records are drafted at
   Plan as `proposed` and marked `accepted` at Deploy. An accepted record is replaced by a new one,
   never rewritten.
7. **The project's files stay where they are.** Decision records, the glossary and knowledge live
   where `flow.json` says. No procedure moves them.
8. **The repository holds what it needs.** The contracts and scripts are copied into the project, so
   the pipeline can be followed and its commits checked without this plugin.
9. **The person accepts or declines.** Anyone may add to the post office. Only the person says
   which entries become drops and which are turned down.

## Locked rules

A project's `FLOW-RULES.md`, and its `CLAUDE.md`, may add to these rules with a stricter local rule,
but may never replace them. A `## Changed` entry that names one is refused: the procedure does not
apply it, and says so.

| # | Rule | Why it is locked |
|---|---|---|
| 1 | 1 | Without it, a commit can sweep up a person's unfinished work |
| 2 | 2 | Without it, an agent can take an irreversible step with nobody deciding |
| 3 | 3 | Without it, the builder clears its own work |
| 4 | 4 | Without it, work goes on past output nobody has read |
| 5 | 9 | Without it, an agent starts or drops work nobody asked for |
