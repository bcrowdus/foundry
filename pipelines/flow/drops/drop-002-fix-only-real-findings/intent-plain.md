# foundry-flow: fix only what can really happen, and ask before the change grows

## What is wrong

Most of the work in drop-001 went into small cases. Test ran four times and the drop went back to Spec three
times. Three rules caused this: anything that could be made to happen was a bug, a small repeat sent the drop
back, and a fix could add a new promise that you heard about only afterwards.

## What will be true

**Say what goes in and what should come out, test that first, and fix what fails. Anything else is an edge case:
fix it only if it is likely or harmful enough to matter, otherwise note it and move on.**

- You are asked about an edge case only if it could lose data, change a live system without saying, or give a
  wrong result that looks right, or open a security hole.
- Claude decides the other edge cases and the small findings, and lists them for you.
- You are asked before a fix adds a promise.

## How we know it is done

You read the new instructions and see each point above. You see how the three small cases from drop-001 would
be handled as edge cases. The repository's checks and tests pass.
