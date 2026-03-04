"""Tests for project scaffolding."""

from __future__ import annotations

from ai_rules.scaffold import STACKS, scaffold_project


class TestScaffoldProject:
    def test_python_stack(self, tmp_path):
        target = tmp_path / "new-project"
        target.mkdir()
        result = scaffold_project(target, stack="python")
        assert result["success"]
        assert len(result["files_created"]) > 0
        assert (target / "src").is_dir()
        assert (target / "tests").is_dir()

    def test_unknown_stack(self, tmp_path):
        result = scaffold_project(tmp_path, stack="unknown-stack")
        assert not result["success"]
        assert "Unknown stack" in result["error"]

    def test_all_stacks_valid(self, tmp_path):
        for stack_name in STACKS:
            target = tmp_path / f"project-{stack_name}"
            target.mkdir()
            result = scaffold_project(target, stack=stack_name)
            assert result["success"], f"Stack {stack_name} failed: {result.get('error')}"

    def test_creates_init_files(self, tmp_path):
        target = tmp_path / "project"
        target.mkdir()
        scaffold_project(target, stack="python")
        assert (target / "tests" / "__init__.py").exists()
