<!-- Adapted from mattpocock/skills wait-what 1.3.1 (skills/productivity/wait-what/SKILL.md), under
its MIT licence. Upstream's re-pitch sentence is kept in step 2; the glossary script, the condense
step and the out argument are additions.

MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE. -->

# in-laymans-terms — put a text in plain words

Re-pitch a text so a reader without its context can follow it. Keep every point unless the caller
asks for a summary. Do not add a point the text does not make. Content comes first: keep every
point (`summary`: every main point). Headings come second: each heading keeps its subject.

Adapted from `mattpocock/skills` `wait-what` 1.3.1, MIT licence, copyright (c) 2026 Matt Pocock.

## Arguments

- **The text**, or a path to it. Required.
- **`condense`**: `none`, `distill` or `summary`. `distill` is the default.
  - `none`: the full plain-words copy, every point of the text kept.
  - `distill`: the same copy with tighter wording, every point still kept.
  - `summary`: only the main points, in a few lines.
- **`out`**: a file path. Optional.

## Steps

Before step 1, read the project's writing rules file where there is one: the file the `## Writing`
block in its `CLAUDE.md` names, or `WRITING-RULES.md` at the project root. Keep to it, also where it
differs from the steps below. It never lets the result add a fact the text does not have, or drop a
claim the text makes. With no such file, or a block that says `none`, go on.

1. **Terms.** Find the project's glossaries, in this order:
   - the project's own: the file the `## Writing` block in its `CLAUDE.md` names, or `GLOSSARY.md`
     at the project root where the block names none;
   - then each file named by another `**Glossary:**` line in `CLAUDE.md`, such as one a plugin's
     setup added.

   Skip this step when none of them exists. Otherwise run, from the project root, with Python 3,
   naming each that exists in that order:

   ```text
   python3 <the framework>/tools/glossary_terms.py {path} [--glossary <file>]...
   ```

   `<the framework>` is this plugin's install location. Where a project holds its own copy of this
   file, it is the folder that holds this file. With no path, pipe the text to it on stdin.
   Read only what the script prints: the glossary entries whose term the text uses. Where two
   glossaries define a term, it prints the first one's meaning, so the project's own holds. Never
   read a glossary whole. Where the script cannot run, search the glossaries in the same order for
   the text's terms, read only those entries, and take the first meaning found.
2. **Plain copy.** Re-pitch the text: give a little bit of context, talk in ASD-STE100 Simplified
   Technical English, and use the ubiquitous language of the printed entries, in the meaning each
   entry gives. Keep every point of the text. This is the `none` copy.

   **Headings.** Each heading keeps its subject: the subject the heading names, and every name in
   it (any name, ID or code term, such as a ticket key, a file, a field or a command), spelled as in the text. Plain words may reword the rest of the heading. A general
   word (service, step, file) must not take the place of a name, and a word that describes the
   subject must not become the subject: the heading `billing-export: stage map` may become `The
   billing-export job, stage by stage`, never `The job, stage by stage`. Keep each heading's
   level and order. If the text has no headings, add none.
3. **Condense** (only when `condense` is `distill` or `summary`). In the same run, `distill` and
   `summary` work on the `none` copy from step 2, still in Simplified Technical English with the
   same terms. `distill` tightens the wording of every sentence and keeps every definition, rule,
   number, name and condition the `none` copy states, and each heading's subject. It drops
   nothing: each point of the `none` copy is in the `distill` copy. `summary` keeps only the main
   points, in a few lines; a heading the summary keeps still names its subject.
4. **Check against the text.** Fix each miss before the output step.
   - `none` and `distill`: pair each heading of the result with its heading in the text; the
     subject and its names must be in both (skip this when the text has no headings). Then, for
     each section, every point the text's section makes must be in the result's section, and the
     result's section makes no point the text does not make; context that explains a point is not
     a new point.
   - `summary`: the result has each main point of the text and no point the text does not make,
     and each heading it has names its subject.
5. **Output.** Return only the result asked for, in the reply. With `out`, also write that result
   to the path.

This procedure does not commit.
