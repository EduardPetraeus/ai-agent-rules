"""Governance health score calculator.

Calculates a 0-100 governance maturity score for a repository by checking
for required files, sections, CI configuration, and governance artifacts.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ai_rules.validator import extract_sections

MATURITY_LEVELS = [
    (0, 19, "Ad-hoc", "No governance structure"),
    (20, 39, "Foundation", "Basic governance files present"),
    (40, 59, "Structured", "Session protocol and security active"),
    (60, 79, "Enforced", "CI gates and automated checks"),
    (80, 94, "Measured", "Dashboards, cost tracking, full coverage"),
    (95, 100, "Self-optimizing", "Continuous improvement loop"),
]


@dataclass
class HealthScore:
    """Governance health score result."""

    total: int = 0
    grade: str = "Ad-hoc"
    breakdown: dict[str, dict[str, int]] = field(default_factory=dict)
    recommendations: list[str] = field(default_factory=list)


def calculate_health_score(repo_path: Path) -> HealthScore:
    """Calculate governance health score for a repository.

    Scoring categories (100 points total):
    - Constitution (25): CLAUDE.md exists with required sections
    - Session Protocol (15): PROJECT_PLAN.md, CHANGELOG.md
    - Security (20): Security sections, pre-commit config
    - Architecture (15): ARCHITECTURE.md, ADRs
    - CI/CD (15): GitHub Actions workflows, governance gates
    - Agents (10): Agent definitions
    """
    score = HealthScore()

    constitution = _score_constitution(repo_path)
    session = _score_session_protocol(repo_path)
    security = _score_security(repo_path)
    architecture = _score_architecture(repo_path)
    ci_cd = _score_ci_cd(repo_path)
    agents = _score_agents(repo_path)

    score.breakdown = {
        "Constitution": constitution,
        "Session Protocol": session,
        "Security": security,
        "Architecture": architecture,
        "CI/CD": ci_cd,
        "Agents": agents,
    }

    score.total = sum(cat["score"] for cat in score.breakdown.values())
    score.total = min(score.total, 100)

    # Determine grade
    for low, high, grade, _ in MATURITY_LEVELS:
        if low <= score.total <= high:
            score.grade = grade
            break

    # Generate recommendations
    score.recommendations = _generate_recommendations(score.breakdown, repo_path)

    return score


def _score_constitution(repo_path: Path) -> dict[str, int]:
    """Score constitution (CLAUDE.md) — max 25 points."""
    max_points = 25
    points = 0

    claude_md = repo_path / "CLAUDE.md"
    if claude_md.exists():
        points += 10  # File exists
        content = claude_md.read_text()
        sections = extract_sections(content)

        required = ["project_context", "conventions", "security_protocol"]
        for section in required:
            if any(section in s or s in section for s in sections):
                points += 5

    return {"score": min(points, max_points), "max": max_points}


def _score_session_protocol(repo_path: Path) -> dict[str, int]:
    """Score session protocol — max 15 points."""
    max_points = 15
    points = 0

    if (repo_path / "PROJECT_PLAN.md").exists():
        points += 5

    changelog = repo_path / "CHANGELOG.md"
    if changelog.exists():
        points += 5
        content = changelog.read_text()
        entries = content.count("## Session")
        if entries >= 3:
            points += 5

    return {"score": min(points, max_points), "max": max_points}


def _score_security(repo_path: Path) -> dict[str, int]:
    """Score security — max 20 points."""
    max_points = 20
    points = 0

    claude_md = repo_path / "CLAUDE.md"
    if claude_md.exists():
        content = claude_md.read_text().lower()
        if "never_commit" in content:
            points += 10
        if "security_review" in content or "security_protocol" in content:
            points += 5

    # Pre-commit config
    pre_commit_paths = [
        repo_path / ".pre-commit-config.yaml",
        repo_path / ".pre-commit-config.yml",
    ]
    if any(p.exists() for p in pre_commit_paths):
        points += 5

    return {"score": min(points, max_points), "max": max_points}


def _score_architecture(repo_path: Path) -> dict[str, int]:
    """Score architecture — max 15 points."""
    max_points = 15
    points = 0

    if (repo_path / "ARCHITECTURE.md").exists():
        points += 10

    # Check for ADRs
    adr_dirs = [repo_path / "docs" / "adr", repo_path / "adr", repo_path / "docs" / "adrs"]
    for adr_dir in adr_dirs:
        if adr_dir.exists():
            adr_count = len(list(adr_dir.glob("*.md")))
            if adr_count > 0:
                points += 5
            break

    return {"score": min(points, max_points), "max": max_points}


def _score_ci_cd(repo_path: Path) -> dict[str, int]:
    """Score CI/CD — max 15 points."""
    max_points = 15
    points = 0

    workflows_dir = repo_path / ".github" / "workflows"
    if workflows_dir.exists():
        points += 5
        workflows = list(workflows_dir.glob("*.yml")) + list(workflows_dir.glob("*.yaml"))
        if workflows:
            points += 5
            # Check for governance-specific workflow
            for wf in workflows:
                content = wf.read_text().lower()
                if "governance" in content or "claude" in content or "ai-rules" in content:
                    points += 5
                    break

    return {"score": min(points, max_points), "max": max_points}


def _score_agents(repo_path: Path) -> dict[str, int]:
    """Score agent definitions — max 10 points."""
    max_points = 10
    points = 0

    agents_dir = repo_path / "agents"
    if agents_dir.exists():
        agent_files = list(agents_dir.glob("*.md"))
        if agent_files:
            points += 5
            if len(agent_files) >= 3:
                points += 5

    return {"score": min(points, max_points), "max": max_points}


def _generate_recommendations(
    breakdown: dict[str, dict[str, int]], repo_path: Path
) -> list[str]:
    """Generate actionable recommendations based on scores."""
    recs: list[str] = []

    for category, scores in breakdown.items():
        if scores["score"] < scores["max"] * 0.5:
            if category == "Constitution":
                recs.append("Run 'ai-rules init' to create a CLAUDE.md with required sections")
            elif category == "Session Protocol":
                recs.append("Add PROJECT_PLAN.md and CHANGELOG.md for session tracking")
            elif category == "Security":
                recs.append("Add never_commit rules and pre-commit hooks for secret scanning")
            elif category == "Architecture":
                recs.append("Create ARCHITECTURE.md to document technology decisions")
            elif category == "CI/CD":
                recs.append("Add GitHub Actions governance gate workflow")
            elif category == "Agents":
                recs.append("Add agent definitions in agents/ directory")

    return recs
