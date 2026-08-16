# Mount contract

**Optional extension.** Use this when a project mounts this SDLC alongside other shared repositories.

- A shared repository keeps its references inside its own tree.
- The consuming project records where each shared repository is mounted in one instruction file.
- The consuming project states deliberate overrides and why they exist.
- Use a submodule when the version must be pinned; copy only when the project intends to maintain a fork.
- Copy Claude Code and Codex runtime assets (`.claude/agents/`, `.claude/skills/`, `.agents/skills/`) into the consuming project's own tree regardless of fork intent. These tools discover agents and skills only in directories between the working directory and the repository root; a submodule's separate `.git` boundary makes its runtime assets invisible otherwise.

The consuming project's rules take precedence over this template. A shared document should never assume a fixed path inside that project.
