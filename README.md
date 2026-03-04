# ai-agent-rules

Governance framework for AI-assisted development. Constitutional CLAUDE.md inheritance, drift detection, health scoring, and CI gates for teams using Claude Code, Cursor, Copilot, or Windsurf.

## The Problem

Your AI agent writes code 10x faster. Without governance, you ship technical debt 10x faster too.

**Without rules:** 5 developers produce 5 different naming conventions, 5 different commit styles, and 5 different ideas about what "secure" means — in the same codebase.

**With rules:** One CLAUDE.md defines conventions. One CLI validates them. CI blocks violations before they merge.

## Quick Start

```bash
pip install ai-agent-rules

# Initialize CLAUDE.md in your project
ai-rules init

# Validate governance rules
ai-rules check

# Auto-fix common issues
ai-rules fix

# Calculate governance health score
ai-rules check --health
```

**Time to value: under 5 minutes.**

## What It Does

### 1. CLAUDE.md Templates

Ready-to-use templates for governing AI agents:

| Template | Use Case |
|---|---|
| `CLAUDE.md` | Per-repo rules: conventions, security, session protocol |
| `CLAUDE.org.md` | Organization-wide rules (security, compliance, kill-switch) |
| `CLAUDE.team.md` | Team-level rules (model routing, agents, workflow) |
| `AGENTS.md` | Portable rules for Cursor, Copilot, Windsurf |

Enterprise templates with extended controls (data classification, cost governance, incident response, compliance mapping) are also included.

### 2. CLI Validation

```bash
ai-rules check              # Validate required sections + security
ai-rules check --drift      # Compare against template for drift
ai-rules check --health     # Governance maturity score 0-100
ai-rules check --inheritance  # Validate constitutional cascade
ai-rules fix                # Auto-add missing sections
ai-rules scaffold --stack python  # New project with governance from day 1
```

### 3. Constitutional Inheritance

For teams and organizations, CLAUDE.md files form a cascade:

```
CLAUDE.org.md          <- Org: security, compliance (never negotiable)
  └─ CLAUDE.team.md    <- Team: model routing, agents, workflow
      └─ CLAUDE.md     <- Repo: project-specific conventions
```

**Safety rules cascade down.** No team can weaken org security. No repo can bypass team policies. Enforced via CI, not culture.

### 4. Specialized Agents

Pre-built agent definitions for common governance tasks:

| Agent | Purpose |
|---|---|
| `security-reviewer` | Catches vulnerabilities, secrets, PII before merge |
| `code-reviewer` | Reviews PRs against CLAUDE.md conventions |
| `drift-detector` | Detects governance decay at session start |
| `quality-gate` | Output scoring 0-100 before human review |
| `master-agent` | Orchestrates multi-step tasks across agents |

### 5. Governance Patterns

Documented patterns for AI-assisted development at scale:

- **Constitutional Inheritance** — hierarchical governance
- **Progressive Trust** — earned autonomy per domain
- **Blast Radius Control** — limit damage from bad sessions
- **Human-in-the-Loop** — when human judgment is irreplaceable
- **Kill Switch** — emergency halt conditions
- **Break Glass** — controlled governance bypass for emergencies
- **MCP Governance** — least-privilege for agents with real-world access

### 6. CI/CD Integration

Pre-built workflows for governance gates:

- **GitHub Actions** — governance-check.yml
- **Azure DevOps** — governance-check.yml
- **Pre-commit hooks** — gitleaks + ruff + standard hooks

## Project Structure

```
ai-agent-rules/
├── src/ai_rules/          # Python package (pip installable)
│   ├── cli.py             # Typer CLI: init, check, fix, scaffold
│   ├── validator.py       # CLAUDE.md section + security validation
│   ├── drift.py           # Drift detection against templates
│   ├── health.py          # Governance health score 0-100
│   ├── inheritance.py     # Constitutional cascade validation
│   └── scaffold.py        # Project scaffolding with governance
├── templates/             # CLAUDE.md templates (org, team, repo, enterprise)
├── agents/                # Specialized agent definitions
├── patterns/              # Governance patterns documentation
├── ci-cd/                 # CI/CD workflows (GitHub Actions, Azure DevOps)
├── configs/               # Ruff, pre-commit configs
├── compliance/            # Regulatory mapping (NIST, ISO 42001, GDPR, SOC2)
└── tests/                 # Test suite
```

## Enterprise Scale

For organizations with 50-500+ developers, use the enterprise templates:

```bash
ai-rules init --org --enterprise    # Organization constitution
ai-rules init --team --enterprise   # Team constitution
```

Enterprise templates add:
- Data classification (RESTRICTED / CONFIDENTIAL / INTERNAL / PUBLIC)
- Cost governance with budget controls and alerts
- Incident response procedures (P1-P4)
- Champion model (1 champion per 4-8 developers)
- Break-glass procedures for emergency governance bypass
- Compliance mapping (NIST AI RMF, ISO 42001, EU AI Act, GDPR, SOC2)

## Development

```bash
git clone https://github.com/EduardPetraeus/ai-agent-rules.git
cd ai-agent-rules
pip install -e ".[dev]"
pytest
ruff check .
```

## License

MIT
