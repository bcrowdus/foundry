# Pipeline glossary

The change pipeline's own words, one plain meaning each. An update rewrites this file, so put the
project's words in the project's glossary. Where both define a word, the project's meaning holds.

A term in backticks is a fixed name. Write it exactly as shown, capitals included.

## Drops

**Change pipeline**:
The six stages a change goes through: Intent, Spec, Plan, Build, Test and Deploy. Its folder is
`pipelines/flow/`, so it is also called "flow".

**Drop**:
One change to the project, and the folder that holds its documents. The folder's name is `drop-`, a
three-digit number and a slug, such as `drop-001-add-export`.

**Card**:
The older name for a drop. It stays in the `card: drop-NNN` line that release notes hold for each
deployed drop.

**Slug**:
The short name at the end of a drop's folder: lower-case words joined by hyphens.

**Drop type**:
Whether a drop is a `feature` or a `defect`. A small defect usually skips the Spec stage.

**Drop status**:
The word in a drop's `intent.md` that says which stage it is in. One ending in "-ing" means the
agent is working. One ending in "-ed" means the drop waits for the person. `Done` means finished.

**Board**:
The printed table of drops, one column for each stage. `●` means a drop waits for the person, `○`
means the agent is working, and `~` means the drop was read from its own branch.

**Stage contract**:
The `CONTEXT.md` file in a stage's folder. It gives the stage's one job, what to read, the steps
and what the person checks at the end.

**Human check**:
The point at the end of a stage where the person reads the output. No drop moves on until they say
yes.

**High-risk action**:
A step that waits for the person's decision: a live effect outside a recorded procedure, sensitive
access, a new dependency, a real security or cost trade-off, or anything that cannot be recovered.

## Post office

**Post office**:
The folder `pipelines/flow/post-office/`, where ideas and bugs wait until the person accepts or
declines them. Also called the backlog.

**Entry**:
One file in the post office, about one idea or bug.

**`idea`** and **`bug`**:
The two kinds of entry. A bug is something that is causing a problem; it becomes a `defect` drop. An
idea is anything else; it becomes a `feature` drop.

**`next`** and **`later`**:
An entry's priority.

**Accept**:
The person's choice to work on an entry. A drop is started from it, the entry is deleted and a line
in `accepted/` records it.

**Decline**:
The person's choice not to work on an entry. It moves to `declined/`, with the reason.

## Scripts and settings

**Drop check**:
The script that confirms each drop has what its status needs, such as a plan or a proof.

**Commit hook**:
The script git runs before each commit. It runs the drop check, then the gate, and either one can
stop the commit.

**Gate**:
The project's own command that must succeed before a commit. A project may have none.

**`flow.json`**:
The pipeline's settings file. It holds the gate command and says where the glossary, decision
records, release notes and lasting knowledge go.

**`factory.json`**:
The list of the files copied into the project from the pipeline's plugin, with the plugin version
and a fingerprint (a hash) of each file.

## Stages and their documents

**Intent stage**:
The first stage. The agent and the person settle what is wanted and how it will be checked, before
any design.

**`Capturing`** and **`Captured`**:
The two Intent stage statuses. Capturing means the intent is being written. Captured means it waits
for the person to read it.

**Spec stage**:
The optional second stage, which designs the change. It is skipped when the intent already says how
the change is made.

**`Specifying`** and **`Specified`**:
The two Spec stage statuses. Specifying means the spec is being written. Specified means it waits
for the person to sign it off.

**Plan stage**:
The third stage. It writes the steps Build will follow and drafts the decision records.

**`Planning`** and **`Planned`**:
The two Plan stage statuses. Planning means the plan is being written. Planned means it waits for
the person to accept it.

**Build stage**:
The fourth stage. The agent makes one commit for each step of the plan, writing the tests first.

**`Building`** and **`Built`**:
The two Build stage statuses. Building means the commits are being made. Built means they wait for
the person to read them.

**Test stage**:
The fifth stage. The finished build is reviewed, observed bugs are fixed, and then the proof is
written.

**`Testing`** and **`Tested`**:
The two Test stage statuses. Testing means reviews, fixes or the proof are under way. Tested means
the proof holds and the drop waits for Deploy.

**Deploy stage**:
The last stage. It brings each tested drop into the main branch, moves out what must last, and
deletes the drop's folder.

**`Deploying`**, **`Deployed`** and **`Done`**:
The three Deploy stage statuses. Deploying means the work is under way. Deployed means the person is
being shown what will move. Done means they said yes. Of the three, only Done is committed.

**`intent.md`**:
The drop's first document. It says what is wrong, what is wanted, the limits and how the result
will be checked.

**`spec.md`**:
The drop's design: what changes, file by file, and what is out of scope.

**`plan.md`**:
The steps Build follows: the files, the order of commits, the tests, the riskiest step and the
options turned down.

**`test.md`**:
The drop's record of its reviews, their findings and the proof.

**Plain copy**:
The plain-words file beside `intent.md`, `spec.md` or `plan.md`, ending in `-plain.md`, written for
the person. The agent works from the original.

**Docs-only commit**:
A commit that changes only the paths in `docs_only`, on top of content the gate passed. It runs
`docs_gate` in the gate's place.

**Pass record**:
The list, kept inside the git folder, of staged content the gate has passed, so that the gate does
not run on it again.

**Definition of done**:
What a drop meets before Deploy sets it to `Done`.

**Done when**:
The list in `intent.md` of results that must hold before the drop is finished.

**Done-when box**:
One line of the Done when list. It ends in a command that must succeed, or it is a manual box.

**Manual box**:
A Done-when box that a person checks instead of a command. It starts with `manual:`.

**Departure**:
A place where the build differs from the plan. The plan is updated in the same commit. A departure
the plan did not foresee stops Build until the person has read it.

**Done log**:
The table of finished drops, `pipelines/flow/drops/index.md`. Each row says when a drop finished and
where its lasting content went.

**Lasting content**:
What must be kept when a drop's folder is deleted: decisions, glossary terms, rules and knowledge.

**Release notes**:
The project's file that tells readers what each finished change did. A project may have none.

## Decisions

**Decision record (ADR)**:
A short file that says what was decided, why, and what was turned down. One is written when a choice
is hard to reverse, would surprise a reader or had real alternatives.

**Proposed record**:
A decision record drafted at the Plan stage. It is not final until Deploy.

**Accepted record**:
A decision record made final at Deploy, corrected to match what was built. It is never rewritten.

**Superseded record**:
An accepted decision record that a later one has replaced. Its status names the newer record.

## Playbook audit

**Playbook audit**:
An optional check of a drop's documents before Build. It asks whether the intent, spec and plan agree
and are complete, and say what input is valid. It runs only when the person says yes.

**Playbook**:
Anthropic's AI-Native SDLC Playbook, a published way of building software with AI agents. The Playbook
audit's questions come from it.

**Handoff**:
In a Playbook audit, a point where one document feeds the next step, such as spec to plan. The audit
scores each one.

**Rework**:
Commits that changed the intent after the spec began, or the spec after the plan began. The Playbook
audit counts them but does not pass or fail them.

**`Ready for Build`**:
The Playbook audit's best verdict: it found nothing, or only style fixes.

**`Fix first`**:
The Playbook audit's verdict when a document is wrong or unclear, but no decision has to change.

**`Back to grilling`**:
The Playbook audit's verdict when fixing a problem would change a decision the person made.

**Grilling**:
A round of hard questions put to the person to settle what is still open in a drop.

## Reviews, findings and proof

**Fresh-context review**:
A review by an agent that did not build the change and has not seen the work being done. One always
runs at the Test stage.

**Review round**:
One pass of every review. Round 1 covers the whole change. Round 2 covers only the fixes, and runs
only when they changed code or contracts. Round 3 is run only on the person's yes, over the code
round 2's fixes changed. There is no round 4. A rubric audit run again after a Fail is not a
round.

**Finding**:
One problem or remark that a review or audit reports.

**Triage**:
Sorting each review finding into one of six classes: Observed, Plausible, Choice, Untested,
Theoretical or Note. The class decides what happens to it, unless its input label or its level leaves it to
the person or the agent.

**Input**:
Anything a change reads and does not itself make: what a person types, files and folders, settings,
and what another program returns.

**Range**:
What is allowed for an input, written under `## Valid input` in `intent.md`.

**Input label**:
Where a finding's input stands: `No input` (no input value is involved), `Seen` (a value in real
use, or any allowed value of a new input), `Edge` (just outside an end of the range, or refused by a rule with no ends), `Not seen` (any
other allowed value) or `Outside` (further out than that, or the wrong kind of value). *What can really happen* in the
pipeline's `CONTEXT.md` says what each does. The label comes before the class.

**`Observed`**:
The finding class for a shown bug that breaks a promise of the intent, the spec or a rule. A crash,
lost data or a write to a live system under correct use counts even where nothing is written, and so
does a silent write or lost data under misuse, unless its input is labelled `Outside`. Unless its label or level
leaves it to the person or the agent, it is fixed, with a test that fails first where a test
can show it.

**`Plausible`**:
The finding class for a bug that could happen under correct use but has not been reproduced yet. The
next step is to try to reproduce it with a test.

**`Choice`**:
The finding class for behaviour that could be better, where no promise is broken. The person decides
whether to change it, except a minor one, which the agent decides.

**`Untested`**:
The finding class for a missing or unreliable test where the code is right. It is not a bug, and is
fixed when cheap, or in any case where a rubric rule fails for want of the test.

**`Theoretical`**:
The finding class for a problem that needs misuse, that a control already stops, that needs a
setting the code does not run in, or whose input is labelled `Outside`. It is not treated as a bug, though where it does harm the
person decides whether it is fixed. A silent write to a live system or
lost data is never Theoretical for needing misuse.

**`Note`**:
The finding class for advice on style or naming, where nothing is wrong.

**Control**:
Something that already stops a mistake, such as a type check, a test, the gate or the commit hook.

**Misuse**:
Use that the documentation does not allow, such as editing the proof by hand.

**Finding level**:
How bad a finding is. A blocker is a wrong result, lost data or a broken safety rail under correct
use. A major is a wrong result in a less common case, or a check that misses what it should catch. A
minor is wording or looks.

**Proof**:
The recorded result of every Done-when box, tied to the exact commit that was checked. It is the
`## Proof` part of `test.md`.

**Proof runner**:
The script that runs each Done-when command and writes the proof. It refuses to run while work
outside the drop folders is uncommitted.

**Stale proof**:
A proof that no longer counts, because something it covers changed after it was written. It must be
run again.
