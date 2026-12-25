---
name: session-handoff
description: >
  Hand a long-running named session to a fresh context without copy-paste. Writes what is in flight
  to .session-handoff/{name}.md; after the person types /clear, session-handoff-resume loads it. Use
  when the person says "hand off", "handoff" or "reset the session".
argument-hint: "[kind: role|chain|mid-stage|adhoc] [start: auto|ask] [next: <first step after resume>]"
disable-model-invocation: true
---

Follow `${CLAUDE_PLUGIN_ROOT}/procedures/session-handoff.md` exactly.
