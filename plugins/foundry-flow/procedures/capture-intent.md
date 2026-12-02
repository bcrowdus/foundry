# capture-intent — the Plan stage: write down what is wanted

Do stage 01, Plan, for one run: ask what the request leaves open, and write `intent.md`, the problem
and the outcome wanted in plain words, for the product owner. This replaces foundry-sdlc's Story
Editor role: the writing is checked by foundry-productivity's writer and cold checker, not by a
role of its own.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block; `feature-run/` when it names none.
- What the person said: the run to work on, by its folder name, or nothing when only one run is
  waiting at Plan. Anything else they said is an answer to the analyst's questions.
- The stage contract: the project's own copy at `feature-run/stages/01_plan/CONTEXT.md` if there is
  one, otherwise the framework's
  [templates/feature-run/stages/01_plan/CONTEXT.md](../templates/feature-run/stages/01_plan/CONTEXT.md).
  The contract names everything else to read, and nothing more is loaded.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.

## Steps

1. **Find the run.** Read the run's `RUN.md`. If the person named no run and more than one waits at
   Plan, list them and ask which. If the workspace or the run does not exist, stop and say so.
2. **Check that Verify is done** (rule 2): the stage 00 row in `RUN.md` is filled in, its verdict is
   proceed, and `00_verify/verify.md` exists. If any is missing, stop and say which. Do not do
   Verify's work here.
3. **Follow the contract's *Process*.** What the contract leaves to this procedure:
   - **Ask one question at a time**, and only for what the request and the person's words do not
     already say: what is in scope and what is not, who and what it affects, the limits it must
     work within, and how they will know it worked. Wait for each answer before the next question.
   - **Where nobody can answer now**, because the person is not there or does not know, write the
     question under *Open questions*. Do not answer it yourself. Where the answer is something
     only a person can get, such as a file or a reading from a machine the agent cannot reach,
     mark it "to fetch", with who fetches it and the first stage that needs it, never "for
     Design".
   - **Add no fact the person did not give.** Every sentence in `intent.md` comes from the request,
     the tracker item, an answer, or the brain where the project declares one. A likely-sounding
     detail nobody said — a deadline, a screen, a report, a group of users, an alert — is left
     out, or asked about, or written as an open question. The person's own words are kept where
     they are plain; they are not rewritten into a design.
   - **No design.** No file names, no tables or fields, no technical approach. Design writes those.
4. **Check it cold, before anyone reads it** (rule 11). Run foundry-productivity's write-for-reader
   procedure on `intent.md`, by name: the source is the request, the answers and the tracker item;
   the text is the intent, for the product owner; the outline is the template's five headings, in
   order. Its writer and checker each work in a fresh context; the writer keeps every fact and adds
   none (step 3). Where write-for-reader cannot run, because foundry-productivity is not loaded or
   no fresh context can be started from here, **do not skip it and do not imitate it**: say so in
   the report and in the stage 01 row, and leave the file for a session that can run it before it
   is offered.
5. **Offer it to the product owner**, and correct it until it says what they meant. This is not an
   approval stop (rule 4); once the corrections are in, the stage goes on.
6. **Run the contract's *Gate*, record, and commit.** Write the stage 01 row in `RUN.md`: the file,
   the gate's result, and whether the cold check ran. Then commit `01_plan/intent.md` and `RUN.md`
   by explicit path (rule 8): read `git status`, stage those two paths by name, re-read the staged
   diff, then commit. Never stage broadly. Where either file already held changes this run did not
   write, stop and ask.
7. **Report** in plain words: the path of `intent.md`, its open questions, whether the cold check
   ran, and that the next stage is Design.

## On stop

Follow the contract's *On stop*. A question that decides the scope and that nobody can answer
becomes a decision request in `RUN.md` (rule 7), and the stage waits for its answer.
