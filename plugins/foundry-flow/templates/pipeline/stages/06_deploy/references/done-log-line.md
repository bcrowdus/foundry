# The Done-log line

One row per deleted drop, added to `drops/index.md` under this header:

| Drop | Title | Type | Done | Last commit with the folder | Where the content went |
| --- | --- | --- | --- | --- | --- |

- **Last commit:** `git log -1 --format=%h -- pipelines/flow/drops/drop-NNN-slug`, run before the
  Deploy commit deletes the folder.
- **Content:** decision record numbers, glossary terms, rules, knowledge notes, and the audit
  verdict or `audit: none`.
