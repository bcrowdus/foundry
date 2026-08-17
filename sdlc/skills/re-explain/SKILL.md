---
name: re-explain
description: Re-explain the previous response in plain language only when the user explicitly invokes /re-explain.
disable-model-invocation: true
---

Read the user's arguments. `low`, `medium`, or `high` sets the requested detail level; default to `medium`. Everything else identifies what did not land.

Use `plain-language.md` from ${CLAUDE_PLUGIN_ROOT}/sdlc/docs/sdlc/, or the project's own configured SDLC location where it has one: one idea per sentence, named actors, defined terms, no stacked internal names, and consistent wording. If the project has `CONTEXT.md`, use its vocabulary.

Actually rephrase the explanation. Do not apologize, announce that you are simplifying, or repeat the same technical wording more slowly.

- **low:** one to three sentences with the core point.
- **medium:** a short paragraph or a few bullets with the context needed to follow it.
- **high:** a fuller walkthrough with an example or ordered sequence where it helps.
