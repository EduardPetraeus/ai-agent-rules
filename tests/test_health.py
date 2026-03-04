"""Tests for health score calculator."""

from __future__ import annotations

from ai_rules.health import calculate_health_score


class TestHealthScore:
    def test_empty_repo(self, tmp_path):
        score = calculate_health_score(tmp_path)
        assert score.total == 0
        assert score.grade == "Ad-hoc"
        assert len(score.recommendations) > 0

    def test_repo_with_claude_md(self, valid_claude_md):
        repo = valid_claude_md.parent
        score = calculate_health_score(repo)
        assert score.total > 0
        assert score.breakdown["Constitution"]["score"] > 0

    def test_repo_with_full_governance(self, tmp_path):
        # Create a repo with many governance files
        claude_content = (
            "## project_context\n## conventions\n"
            "## security_protocol\nnever_commit:\nsecurity_review: opus"
        )
        (tmp_path / "CLAUDE.md").write_text(claude_content)
        (tmp_path / "PROJECT_PLAN.md").write_text("# Plan")
        changelog = tmp_path / "CHANGELOG.md"
        changelog.write_text(
            "## Session 1\n## Session 2\n## Session 3\n## Session 4"
        )
        (tmp_path / "ARCHITECTURE.md").write_text("# Architecture")
        (tmp_path / ".pre-commit-config.yaml").write_text("repos: []")
        workflows = tmp_path / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (workflows / "ci.yml").write_text("name: CI\non: push\njobs: {}")
        agents = tmp_path / "agents"
        agents.mkdir()
        for name in ["a.md", "b.md", "c.md"]:
            (agents / name).write_text(f"# Agent {name}")

        score = calculate_health_score(tmp_path)
        assert score.total >= 60
        assert score.grade in ("Enforced", "Measured", "Self-optimizing")

    def test_score_never_exceeds_100(self, tmp_path):
        score = calculate_health_score(tmp_path)
        assert score.total <= 100

    def test_breakdown_has_all_categories(self, tmp_path):
        score = calculate_health_score(tmp_path)
        expected = {
            "Constitution", "Session Protocol", "Security",
            "Architecture", "CI/CD", "Agents",
        }
        assert set(score.breakdown.keys()) == expected
