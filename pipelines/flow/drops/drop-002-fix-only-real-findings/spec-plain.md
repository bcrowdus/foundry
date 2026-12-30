# Spec: expected inputs first, edge cases second

## The rule

**Say what goes in and what should come out, test that first, and fix what fails. Anything else is an edge case:
fix it only if it is likely or harmful enough to matter, otherwise note it and move on.**

Example: the expected input is an age from 0 to 120, and the output is an age group.

| Case | What happens |
| --- | --- |
| Age 40 gives the wrong group | Fixed. It is expected input |
| Age "abc" shows an error nobody asked for | Claude decides and tells you how likely, how bad and what it did |
| Age 500 wipes saved records | You decide, with how likely it is and a recommendation |

- "Serious harm" means lost data, a live system changed without saying, a wrong result that looks right, or a security hole.
- An edge case never sends the work back to an earlier stage.
- Anything a plugin's documents allow counts as expected, and so does anything the signed-off intent or spec
  says what to do with. An input written in only to fix an edge case stays an edge case.
- These edge-case rules apply while building and testing, not at the plan audit.

## What stays from before

- Small findings are Claude's, and are listed for you.
- A serious repeat on expected input, or on wording and documents, still sends the work back to Spec.
- You are asked before a fix adds a promise.

## What changes from your earlier answers

- The five labels, the table and the `not seen yet` mark are gone.
- Accepting 121 is no longer a bug by itself. It is an edge case like any other.
- An error or crash that loses nothing, on unexpected input, no longer comes to you.

## What changes

The plugin's next version, 1.10.0. The pipeline that runs today does not change.
