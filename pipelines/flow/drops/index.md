# Done log

To read a deleted drop, `git ls-tree -r --name-only <last commit> pipelines/flow/drops/` lists its files and `git show <last commit>:<path>` opens one.

| Drop | Title | Type | Done | Last commit with the folder | Where the content went |
| --- | --- | --- | --- | --- | --- |
| drop-001 | The repository check requires a new version for a changed plugin | feature | 2026-12-28 | `88192a1` | Decision record 0015; `docs/releasing.md`, `AGENTS.md`, `README.md`; the post office; `audit: no` |
| drop-002 | foundry-flow: fix only what can really happen, and ask before growing a change | feature | 2026-12-30 | `e20fc8a` | Decision record 0016; `plugins/foundry-flow/` 1.10.0; the post office; `audit: no` at the end, after two Playbook audits of an earlier design each sent it back |
