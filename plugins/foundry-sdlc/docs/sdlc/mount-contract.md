# Mount contract

**Optional extension.** Use this when a project mounts this SDLC alongside other shared repositories.

- A shared repository keeps its references inside its own tree.
- The consuming project records where each shared repository is mounted in one instruction file.
- The consuming project states deliberate overrides and why they exist. An override of a rule in this plugin's `RULES.md` goes in the project's `SDLC-RULES.md`, under `## Changed`, with its reason; a locked rule cannot be overridden.
- Use a submodule when the version must be pinned; copy only when the project intends to maintain a fork.
- Copy Claude Code runtime assets (`.claude/agents/`, `.claude/skills/`) into the consuming project's own tree regardless of fork intent. Claude Code discovers agents and skills only in directories between the working directory and the repository root; a submodule's separate `.git` boundary makes its runtime assets invisible otherwise.

The consuming project's rules take precedence over this template. A shared document should never assume a fixed path inside that project.
