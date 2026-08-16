# Getting Started with Foundry

Complete walkthrough for setting up Foundry in a new project.

## Prerequisites

- Claude Code installed and configured
- An active project (or a directory where you want to start one)
- Git repository initialized (Foundry works best with version control)

## Step 1: Install Foundry

Install the Foundry plugin at your Claude Code user scope (once per user, applies to all projects):

```bash
/plugin marketplace add https://github.com/bcrowdus/foundry.git
/plugin install foundry
```

Verify installation:
```bash
/plugin list
```

You should see `foundry` in the list.

## Step 2: Run init-foundry

In your project directory, invoke the initialization skill:

```bash
/skill init-foundry
```

This is an **interactive skill**. It will ask you questions about your project setup:

### Question 1: Which SDLC Roles Do You Want?

Select all that apply (checkboxes):
- ☑ **architect** — analyze backlog, propose architecture, create work-item contract
- ☑ **developer** — implement to spec, write tests, commit
- ☑ **code-reviewer** — merge gate, rubric audit, advisory feedback
- ☑ **qa-lead** — testing strategy, test execution, quality gate
- ☑ **story-editor** — backlog curation, story refinement
- ☐ **high-risk-reviewer** — security, compliance, architecture escalation (optional)

**Recommendation:** Start with architect, developer, code-reviewer, qa-lead. You can add story-editor and high-risk-reviewer later.

### Question 2: What's Your Primary Stack?

- ○ **generic** — use SDLC flow without language-specific standards
- ○ **python** — include Python/FastAPI standards (L0 + L1 rubrics)
- ○ **other** — other language (pick generic, or specify details)

### Question 3: Integrate Brain Kernel?

- ○ **yes** — capture architectural decisions, test insights, team knowledge
- ○ **no** — SDLC flow only, no knowledge management

**Recommendation:** Yes, if this is a team project or you want to track decisions.

### Question 4: Project Context

Free-text description of your project's domain, constraints, and testing approach:

Example:
```
Microservice backend for user authentication. Stack: FastAPI + PostgreSQL + Redis.
Requirements: async/await, 95th percentile latency <200ms, 99.9% uptime SLA.
Tests: unit (pytest), integration (PostgreSQL real DB), end-to-end (API tests).
```

This context is embedded in your generated agents so they understand your project.

## Step 3: Review Generated Agents

`init-foundry` creates agents in `.claude/agents/`:

```
.claude/
├── agents/
│   ├── architect.md         ← Generated for your project
│   ├── developer.md
│   ├── code-reviewer.md
│   ├── qa-lead.md
│   └── story-editor.md
├── CLAUDE.md                ← Merged with Foundry config block
└── sdlc/                    ← SDLC documentation copied here
```

Optionally, review and customize:
- `.claude/agents/{role}.md` — agent responsibilities and workflow
- `.claude/CLAUDE.md` — Foundry configuration block

## Step 4: Start the SDLC Flow

You're ready to start delivering with agents. Two entry points:

### Entry Point 1: Story Editor (Backlog Curation)

If you have a backlog in your tracker (Linear, Jira, GitHub Issues):

```bash
/skill story-editor --backlog "my-linear-workspace"
```

This agent will:
1. Review your backlog
2. Identify incomplete or unclear stories
3. Refine them with acceptance criteria and test names
4. Prioritize by value and dependencies

### Entry Point 2: Architect (Specific Issue)

If you have a specific backlog item ready:

```bash
/skill architect --issue-id ITEM-123
```

The architect will:
1. Analyze the issue
2. Inspect your codebase and product
3. Propose architecture
4. Create a work-item contract (specification, test names, implementation notes)
5. Escalate if high-risk

## The SDLC Flow

Once you have a refined issue, the flow is:

```
Story Editor (refine)
        ↓
Architect (design)
        ↓
Developer (implement)
        ↓
Code Reviewer (gate)
        ↓
QA Lead (test)
        ↓
High-Risk Reviewer (if escalated)
        ↓
Deploy
```

Each agent is a skill you invoke:

```bash
/skill architect --issue-id ITEM-123
/skill developer --work-item-id ITEM-123 --branch-name feature/item-123
/skill code-reviewer --branch-name feature/item-123 --against main
/skill qa-lead --work-item-id ITEM-123 --test-mode full
```

## Tips for Success

### 1. Keep Issues Refined

Before passing to architect, ensure stories have:
- Clear user value
- Acceptance criteria
- Test names (exact function names like `test_user_login_succeeds_with_valid_credentials`)

### 2. Customize Project Context

Edit `.claude/CLAUDE.md` and update the project context if you discover new constraints:

```markdown
## Foundry Configuration

**Context:** Microservice backend, PostgreSQL, Redis, async/await, latency SLA <200ms, 99.9% uptime
```

Updated context flows to all future agent invocations.

### 3. Capture Decisions

If brain-kernel is enabled, capture important decisions as you work:

```bash
/skill brain-dump --decision "Why we chose architecture X over Y"
/skill brain-dump --decision "Test pattern: how to mock external API calls"
```

These go into brain/raw/ and can be reviewed, digested into wiki, and queried later.

### 4. Query Context Before Big Decisions

Before proposing major changes, query what was decided before:

```bash
/skill brain-query --query "architecture decisions related to user authentication"
```

### 5. Run Rubric Audit (Python Projects Only)

If you're on Python, verify your code passes standards before code review:

```bash
/skill rubric-audit --path src/ --layers L0 L1
```

Fix any failures, then submit for code review.

## Troubleshooting

### Agent Not Found

If a role's agent is missing (e.g., `architect.md` doesn't exist):

```bash
/skill create-agent --role architect --stack python --include-brain true
```

This regenerates the agent in `.claude/agents/architect.md`.

### Python Standards Not Showing in Agent

If Python standards aren't included in your agent but you want them:

1. Check your `.claude/CLAUDE.md` — is stack set to `python`?
2. Regenerate the agent:
   ```bash
   /skill create-agent --role architect --stack python --include-brain true
   ```

### Brain Not Working

If brain skills fail:

```bash
/skill init-brain
```

This sets up `brain/raw/`, `brain/wiki/`, `brain/archive/` directories.

### Plugin Not Found

If skills can't find Foundry:

```bash
/plugin list
```

Verify Foundry is installed. If not, reinstall:

```bash
/plugin install foundry
```

## Next Steps

1. **Refine your first story** with story-editor
2. **Have architect design** the solution
3. **Run rubric audit** (if Python) to catch standards issues early
4. **Implement and test** with developer and QA skills
5. **Gate on code review** with code-reviewer
6. **Escalate if risky** to high-risk-reviewer
7. **Deploy and ship**

## Questions?

- [FOUNDRY.md](../FOUNDRY.md) — philosophy and how it all works
- [README.md](../README.md) — overview and use cases
- [brain/README.md](../brain/README.md) — knowledge management
- [python/README.md](../python/README.md) — Python standards
- [sdlc/README.md](../sdlc/README.md) — delivery flow

---

**Ready?** Run `/skill init-foundry` in your project now.
