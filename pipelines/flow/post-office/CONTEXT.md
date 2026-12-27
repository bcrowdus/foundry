# post-office: what is waiting

Ideas and bugs that are not being worked on yet, one file each in this folder. `declined/` holds the
turned down ones, and `accepted/` one line for each that became a drop. Nothing here is
agreed work until the person accepts it. Read `../CONTEXT.md` and `../FLOW-RULES.md` first.

## Add an entry

The person may ask at any time. The agent may also add one for something it noticed that is outside
the drop it is working on, and says that it did.

1. Read what is waiting and what was declined, so that nothing is raised twice:
   `python3 -m pipelines.flow.tools.post`. Where an entry already covers it, add to that one. Do not
   raise a declined one again unless the person asks.
2. `python3 -m pipelines.flow.tools.post add NAME --kind idea|bug`, where `NAME` is a few words joined
   by hyphens. A bug is something that is causing a problem; an idea is anything else.
3. In the file it names, fill `raised_by:` with who or what raised it, such as the person's name or
   `agent, at drop-004 Test`. Put a plain title. Write `## Problem`, then whatever else is known.
   Delete each section there is nothing for. Write in plain words (`../CONTEXT.md` *Plain words*),
   for a reader who was not there.
4. `priority:` stays `later` unless the person says `next`.
5. Commit it as *Commits* below says.

## Read what is waiting

`python3 -m pipelines.flow.tools.post` lists the waiting and declined entries, and the drop board
lists the waiting ones. `~` marks one that is only on another branch.

## Accept or decline

**Only the person does either.** The agent may recommend one, and waits for the answer. Both work on
an entry marked `~` too: there is no need to bring its file over.

**Accept** starts a drop from the entry. Choose a slug, then follow
`../stages/01_intent/CONTEXT.md`, starting the drop with
`python3 -m pipelines.flow.tools.drops new SLUG --from NAME`. That fills the intent with what the
entry says, deletes the entry and writes `accepted/NAME.md`. The intent stage still checks every
part with the person.

**Decline** keeps the entry, with the reason:
`python3 -m pipelines.flow.tools.post decline NAME "the reason"`. That moves it to
`declined/NAME.md`.

Do not delete an entry by hand to be rid of it: a branch that still holds it would go on listing it.
Where the check says an entry is here and also in `accepted/` or `declined/`, find out how it came
back. After a merge, delete the entry's file. Where someone restored it to undo the decision, delete
the file in `accepted/` or `declined/` instead: deleting the entry would lose it.

## Commits

| What changed | Where it is committed |
| --- | --- |
| A new or edited entry, or a declined one | A commit of its own, such as `post office: add NAME`. Never in a drop's commit |
| An accepted one: the deleted entry and `accepted/NAME.md` | With that drop's intent: the drop owns them |

Commit an entry when nothing else is staged or changed. During a drop, that is often just after one
of the drop's commits. Until then leave it uncommitted: it makes no proof stale, and is not counted among the files that
must be staged. The gate still runs in the working tree, so one that reads Markdown under
`pipelines/` can fail on it and refuse other commits.
