# Brain rules — added to foundry-brain's RULES.md

The brain's own rules, on top of the kernel. Every brain procedure reads the kernel's `RULES.md`,
then this file; where the two disagree, this file wins, except on a locked rule. It lives at
`<brain-root>/BRAIN-RULES.md`. Delete it if the brain has no local rules.

## Added

- Local rule 1: [Any project-specific rule: a domain boundary, an extra sensitivity rule, a naming
  convention.]

<!-- Add a local rule as the next number: "Local rule 2: …". Local rules are numbered on their own,
so the kernel can renumber its rules without breaking this file. -->

## Changed

<!-- Each entry names the kernel rule it replaces, says what replaces it, and says why, with who
decided and when. A locked rule cannot be replaced; the kernel's RULES.md lists them under
"Locked rules". For example:

- Replaces rule 11, kebab-case filenames only: filenames use snake_case.
  Why: the tools that read this brain expect it. ([who], [YYYY-MM-DD])
-->
