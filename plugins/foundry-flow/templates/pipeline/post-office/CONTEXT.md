# post-office: what is waiting

Ideas and bugs that are not being worked on yet, one file each in this folder. Nothing here is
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
5. Commit the entry by itself, with a message such as `post office: add NAME`. Where other files are
   staged or changed, leave it and include it in the next commit. An entry is never part of a drop.

## Read what is waiting

`python3 -m pipelines.flow.tools.post` lists the waiting and declined entries, and the drop board
lists the waiting ones. `~` marks one that is only on another branch.

## Accept or decline

**Only the person does either.** The agent may recommend one, and waits for the answer.

**Accept** starts a drop from the entry. Choose a slug, then follow
`../stages/01_intent/CONTEXT.md`, starting the drop with
`python3 -m pipelines.flow.tools.drops new SLUG --from NAME`. That fills the intent with what the
entry says and deletes the entry. Commit the deletion with the drop's intent. The intent stage still
checks every part with the person.

**Decline** keeps the entry, with the reason:
`python3 -m pipelines.flow.tools.post decline NAME "the reason"`. Commit it as an added one is.

For an entry marked `~`, the command says how to bring it to this branch first.
