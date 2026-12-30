# Plan: fix only what can really happen, and ask before the change grows

## What changes

Only the next version of the `foundry-flow` plugin, 1.10.0: its instructions, its glossary and its README. The
pipeline that runs today does not change.

## Order

1. Write the new rule in the main instructions, and raise the version.
2. Change Intent, Spec, the plan audit and Build.
3. Change Test, including the older lines that would otherwise give a second answer. This is the riskiest step: if the labels and the old rules disagree, a finding has two answers.
4. Change the glossary and the README.
5. New, after the second review round: put your accepted table in the instructions, and make every other
   mention match it or point to it.
6. New: let Claude decide the harmless and small findings, count a new input as seen, and tell you what it
   decided. The README's text on the third round and the glossary are brought into line too.

## How it is checked

No test can show how an agent follows instructions. The repository's checks run at each step. Each file is read
against the spec. The three small findings from drop-001, and made-up cases for every row of the table, are walked through the new rules.

## Risks

- An agent calls a real fault "outside". You see each one with its reason, and any harm from it comes to you.
- The main instructions get longer. The rule is written only there.
- A project updated in the middle of a drop gets the new column at its next review round, and writes any missing
  range with you first.
