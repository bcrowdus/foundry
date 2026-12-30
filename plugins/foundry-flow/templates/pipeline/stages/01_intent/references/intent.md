---
status: Capturing
type: feature
adr:
audit:
---

# {title}

## Problem

{What is wrong or missing, and who it affects.}

## Outcome

{What is true when this change is done.}

## Expected inputs and outputs

{Only where the change reads input: for each one, what goes in and what should come out. Otherwise
delete this section.}

## Affected

{Files, folders, commands, other systems.}

## Constraints

{Decision records and rules this change must respect.}

## Terms and decisions

{New terms and decisions, noted as they come up. Plan and Deploy write them down properly.}

## Open questions

- {question}

## Done when

Each box's command is its last backticked span and passes only on exit 0. For a check that expects
no match, write `! grep ...`, and name a path that exists: `!` also passes a grep that could not
read it. A box starting `manual:` is a check a person does.

- [ ] {one result that can be checked}: `{command}`
- [ ] manual: {a check a person does, and who reads it}
