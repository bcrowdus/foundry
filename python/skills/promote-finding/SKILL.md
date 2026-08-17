---
name: promote-finding
description: Turn a recurring audit finding into a Layer 2 rubric item in the consuming project. Use when an uncovered finding from rubric-audit has now appeared twice, or when the user asks to promote a finding, add it to the rubric, or make a recurring issue permanent.
---

# Promote a Finding

The flywheel. An uncovered finding that recurs becomes a rule, so the next audit catches it
automatically instead of relying on the auditor noticing again.

**Second occurrence, not first.** One finding is an incident; two is a pattern. A rubric that grows
on every incident becomes noise nobody reads, and a noisy rubric gets ignored on the items that
matter.

## Invocation

| Argument | Default when absent |
|---|---|
| `finding` — what to promote | Required |
| `target` — which L2 file | Inferred from the finding's integration; ask if ambiguous |
| `date` — promotion date | Today, from the environment — never invented |

## Steps

1. **Confirm this is the second occurrence.** Search the project's existing L2 files and any audit
   reports under `docs/` for the same failure class — by behavior, not by wording. If you can only
   find one occurrence, say so and **stop**: record it where the project keeps audit history and
   report that promotion is not yet warranted. Do not promote on the human's assertion alone; say
   what you found and let them override.

2. **Confirm no existing item already covers it,** across every layer in force. A finding covered by
   an existing item is not a promotion — it is an audit that missed the item, which is a different
   problem worth reporting.

3. **Choose the target layer honestly.**
   - **Layer 2** — integration- or domain-specific. This is the normal case and the only one this
     skill writes.
   - **Layer 0 or 1** — genuinely universal or stack-wide. **Stop and say so.** That is a pull
     request against the plugin, made deliberately, because it changes the rules for every project
     at once. Draft the item text for the human to carry over; do not edit plugin files.

4. **Write the item** into the project's L2 file, following
   [${CLAUDE_PLUGIN_ROOT}/python/templates/L2-integration-rubric.md](${CLAUDE_PLUGIN_ROOT}/python/templates/L2-integration-rubric.md).
   - Next free ID in that file's sequence. **Never reuse a withdrawn number.**
   - Requirement stated as an observable condition, Pass/Fail decidable. "Handle rate limits
     properly" is not an item; "429 responses read `Retry-After` and wait at least that long before a
     bounded retry" is.
   - `severity` set by what the failure actually cost, not by how annoying it was.
   - `verify: test` where a test can pin it — a promoted finding with a test is one that cannot
     silently return.
   - `source: promoted:YYYY-MM-DD` using today's real date.

5. **Reference inherited obligations rather than restating them.** If the item builds on L0-05 or
   L1-07, put them in `applies:`.

6. **Update that file's change log and version.** Add a row naming the finding and the audit it came
   from. A promoted item with no provenance is one nobody can later judge.

7. **Do not commit.** Leave the change unstaged.

8. **Report:** the item written, both occurrences that justified it, the severity and verify mode
   chosen with reasons, and — where the finding was universal — the drafted L0/L1 item for the human
   to take upstream.

## Rules

- **Never promote into L0 or L1 from here.** Those are the framework's, and a project promoting into
  them silently changes every other project's rules.
- **Never promote a finding you cannot state as an observable condition.** If it needs a judgment
  call, it belongs in the guides, not the rubric — see the membership test in
  [${CLAUDE_PLUGIN_ROOT}/python/rubrics/README.md](${CLAUDE_PLUGIN_ROOT}/python/rubrics/README.md).
- **Never invent the date.** Use today's actual date; a wrong promotion date destroys the record of
  when the rule started binding.
