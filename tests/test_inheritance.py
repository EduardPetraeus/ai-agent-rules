"""Tests for constitutional inheritance validator."""

from __future__ import annotations

from ai_rules.inheritance import (
    parse_inherits_from,
    validate_inheritance,
)


class TestParseInheritsFrom:
    def test_parses_org_reference(self):
        content = "## inherits_from\n- org: /path/to/CLAUDE.org.md\n"
        parents = parse_inherits_from(content)
        assert len(parents) == 1
        assert parents[0]["level"] == "org"
        assert parents[0]["path"] == "/path/to/CLAUDE.org.md"

    def test_parses_multiple_parents(self):
        content = "## inherits_from\n- org: /org.md\n- team: /team.md\n"
        parents = parse_inherits_from(content)
        assert len(parents) == 2

    def test_no_inherits_from(self):
        content = "## project_context\nstuff"
        parents = parse_inherits_from(content)
        assert len(parents) == 0


class TestValidateInheritance:
    def test_standalone_file_is_valid(self, valid_claude_md):
        result = validate_inheritance(valid_claude_md)
        assert result.is_valid
        assert len(result.chain) == 1

    def test_nonexistent_file(self, tmp_path):
        result = validate_inheritance(tmp_path / "nope.md")
        assert not result.is_valid

    def test_valid_child_with_parent(self, child_with_inheritance):
        result = validate_inheritance(child_with_inheritance)
        assert result.is_valid
        assert len(result.chain) >= 2

    def test_missing_parent_reference(self, tmp_path):
        content = "## inherits_from\n- org: /nonexistent/CLAUDE.org.md\n## project_context\ntest"
        child = tmp_path / "CLAUDE.md"
        child.write_text(content)
        result = validate_inheritance(child)
        assert not result.is_valid
        assert any("not found" in e for e in result.errors)

    def test_url_parent_not_validated_locally(self, tmp_path):
        content = (
            "## inherits_from\n"
            "- org: https://github.com/org/repo/CLAUDE.org.md\n"
            "## project_context\ntest"
        )
        child = tmp_path / "CLAUDE.md"
        child.write_text(content)
        result = validate_inheritance(child)
        # URL references produce a warning but don't fail validation
        assert any("URL" in e for e in result.errors)
