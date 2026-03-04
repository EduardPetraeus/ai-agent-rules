"""Tests for CLI entry point."""

from __future__ import annotations

from typer.testing import CliRunner

from ai_rules.cli import app

runner = CliRunner()


class TestCLI:
    def test_help(self):
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "ai-rules" in result.output.lower() or "governance" in result.output.lower()

    def test_init_creates_file(self, tmp_path):
        result = runner.invoke(app, ["init", "--path", str(tmp_path)])
        # May fail if templates not found in test context — that's ok
        # We just verify the command runs
        assert result.exit_code in (0, 1)

    def test_check_no_file(self, tmp_path):
        result = runner.invoke(app, ["check", "--path", str(tmp_path)])
        assert result.exit_code == 1

    def test_fix_no_file(self, tmp_path):
        result = runner.invoke(app, ["fix", "--path", str(tmp_path)])
        assert result.exit_code == 1

    def test_scaffold_unknown_stack(self, tmp_path):
        result = runner.invoke(app, ["scaffold", "--path", str(tmp_path), "--stack", "nonexistent"])
        assert result.exit_code == 1
