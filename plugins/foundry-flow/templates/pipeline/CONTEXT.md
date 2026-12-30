# flow: the change pipeline

A change to this project is a **drop**, a folder `drops/drop-NNN-slug/`. It moves through six
stages. Its `intent.md` front matter `status:` says which stage it is in and who it waits on.

Read `FLOW-RULES.md` beside this file after it: the project's own rules, skills and settings. Where
it changes a rule it wins, except a locked one (*Never* below).

`GLOSSARY.md` beside this file gives the meaning of the pipeline's words. Look a word up there when
you need it. Where the project's glossary defines the same word, the project's meaning holds. Deploy
adds terms to the project's glossary, never to this one.

This pipeline is Brinn Crowdus's own work in `foundry-flow`, not an Anthropic product. It is based
on Anthropic's [AI-Native SDLC Playbook](https://claude.com/resources/articles/the-ai-native-sdlc-playbook) by Louis Claxton (stages and audit),
[Interpretable Context Methodology](https://arxiv.org/abs/2603.16021) by Jake Van Clief and David McDermott, and Jake Van
Clief's [icm-architect](https://github.com/RinDig/icm-architect) skill (numbered stage folders) and [Matt Pocock's skills](https://github.com/mattpocock/skills) (grilling, test-first, review).

A drop keeps all its files in one folder rather than in each stage's folder, so that the whole
change can be read in one place.

## Where a drop stands

From the project root:

- `python3 -m pipelines.flow.tools.drops` prints the board: `●` waits on the person, `○` agent working,
  `~` read from the drop's own branch. It lists the post office's waiting
  entries under the drops.
- `python3 -m pipelines.flow.tools.drops check` checks every drop and exits 1 on any problem. Run it after
  every status change.
- `python3 -m pipelines.flow.tools.post` lists the post office, declined entries included.

## Stages and statuses

| Stage | Contract | Statuses (agent working, then waiting on the person) | Writes |
| --- | --- | --- | --- |
| Intent | `stages/01_intent/CONTEXT.md` | Capturing, Captured | `intent.md` |
| Spec (optional) | `stages/02_spec/CONTEXT.md` | Specifying, Specified | `spec.md` |
| Plan | `stages/03_plan/CONTEXT.md` | Planning, Planned | `plan.md`, decision records |
| Build | `stages/04_build/CONTEXT.md` | Building, Built | commits |
| Test | `stages/05_test/CONTEXT.md` | Testing, Tested | `test.md` |
| Deploy | `stages/06_deploy/CONTEXT.md` | Deploying, Deployed, then Done | lasting content, Done log |

A stage's first step sets its `-ing` status and its last sets its `-ed` status. A drop moves on only
after the person has read the `-ed` output and said so.

**Going back.** A drop sent back to Capturing, Specifying or Planning has `audit:` made blank, and a
committed `playbook-audit.md` deleted: the answer was about documents that have since changed.

## The post office

`post-office/` holds ideas and bugs that are waiting, one file each. Anyone may add one, and only the
person accepts or declines it. An accepted one becomes a drop. `post-office/CONTEXT.md` says how.
Something noticed during a drop that is outside it goes there, not into the drop.

## The drop

`intent.md` front matter:

| Field | Holds |
| --- | --- |
| `status:` | One of the statuses above |
| `type:` | `feature` or `defect`. A small defect usually skips Spec |
| `adr:` | Decision record numbers (`0007, 0008`), or `none, because ...`. Needed from Building on |
| `audit:` | `yes` or `no`, the person's answer about the Playbook audit. Needed from Building on |

Its other files: `spec.md`, `plan.md`, their plain copies, `test.md`, and `playbook-audit.md` when the
answer is yes.

## What can really happen

State what goes in and what should come out, test that first, and fix what fails. Anything else is an
edge case: fix it only if it is likely or harmful enough to matter, otherwise note it and move on.

**Input** is anything the change reads and does not itself make: what a person types, files and
folders, settings, and what another program returns.

**Expected first.** `intent.md` says under `## Expected inputs and outputs` what goes in and what
should come out. These are tested first, and a failure is fixed. An input the signed-off intent or
spec says what to do with is expected, and so is anything a plugin's documents allow. One written in
to carry out an edge-case fix stays an edge case. A change that reads no
input has no such section.

**Edge cases second.** Any other input is an edge case. Try the ones near the expected ones. A
edge case found at Build or Test is handled here, and at Test that holds whatever its class:

- **Serious harm** is lost data, a live system changed without saying, a wrong result that looks
  right, or a security hole. An edge case that could do it goes to the person, with how likely it is and a
  recommendation. The first fix to offer is to refuse the input or warn.
- The agent decides every other edge case. The summary lists each with how likely, how bad and what
  it did, so the person can object. A fix that would add a promise is still asked about first.
- An edge case never sends the drop back or makes round 3 due.
- A fix made for an edge case has a test that fails first, where a test can show the fault.
- Where real use shows that an edge case is normal, add it to the expected inputs and tell the
  person.

## Plain words

Sort each text by who reads it. The plain-words steps are in `pipelines/flow/in-laymans-terms.md`:
follow them yourself, at `condense=distill`. They need no plugin. The project's glossary is the file
`flow.json` names; give it to the lookup as well.

| Read by | Texts | How to write it |
| --- | --- | --- |
| The agent | Contracts, rules, code, commit messages | As usual |
| The person | Every question put to them, grilling included; decision records; the audit report; what a human check or Deploy shows | In plain words. No second file |
| Both | Post office entries | In plain words. No second file |
| Both | `intent.md`, `spec.md`, `plan.md` | Keep the file as it is, and write a plain copy beside it: `intent-plain.md`, `spec-plain.md`, `plan-plain.md` |

A plain copy is for the person: the agent works only from the original. Rewrite it whenever the
body of the original changes, and commit the two together. It is deleted with the drop. The board
and the check warn when one is missing.

## Commits

Work on a branch named for the drop's folder until Deploy. Start each commit message with the
drop's number, such as `drop-001:`; Build's step commits say which step (`stages/04_build`). Commit a stage's output when it reaches
its `-ed` status, and the person's read with the next status. Before each commit run
`git status`, stage each file by explicit path, and commit with
`python3 -m pipelines.flow.tools.hook commit -m "..."`. It runs the drop check and the gate whether or not
the commit hook is installed.

With a gate set, a commit is refused while any file that is not a document of the pipeline is changed
or new and not staged, since the gate would test something other than the commit. Stage what the drop
owns, and ask the person about anything else.

The gate does not run again on staged content it has already passed: it says when it passed. So
`python3 -m pipelines.flow.tools.hook run` can check staged work without the commit repeating it.
Where `flow.json` names `docs_only` paths, a commit of only those, on top of passed content, runs
`docs_gate` in place of the gate. `hook run --full` runs the whole gate whatever has passed before.

## Never

These are locked. A project may make them stricter and may not replace them.

1. Commit anything the drop does not own. Never stage the whole working tree.
2. Take a high-risk action without the person's decision: a live effect outside a recorded
   procedure, sensitive access, a new dependency, a real security or cost trade-off, or anything
   that cannot be recovered.
3. Count a review made in the session that built the change as independent.
4. Move a drop past an output the person has not read.
5. Accept or decline a post office entry without the person's word.
