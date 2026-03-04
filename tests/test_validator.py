"""Tests for CLAUDE.md validator."""

from __future__ import annotations

from ai_rules.validator import extract_sections, validate_claude_md


class TestExtractSections:
    def test_extracts_h2_sections(self):
        content = "## project_context\nstuff\n## conventions\nmore"
        sections = extract_sections(content)
        assert "project_context" in sections
        assert "conventions" in sections

    def test_ignores_h1_and_h3(self):
        content = "# Title\n## real_section\n### subsection"
        sections = extract_sections(content)
        assert "real_section" in sections
        assert len(sections) == 1

    def test_empty_content(self):
        assert extract_sections("") == []


class TestValidateClaudeMd:
    def test_valid_file(self, valid_claude_md):
        result = validate_claude_md(valid_claude_md)
        assert result.is_valid
        assert not result.missing_sections
        assert not result.security_issues

    def test_minimal_valid(self, minimal_claude_md):
        result = validate_claude_md(minimal_claude_md)
        assert result.is_valid
        assert not result.missing_sections
        # Should have warnings for recommended sections
        assert len(result.warnings) > 0

    def test_invalid_missing_sections(self, invalid_claude_md):
        result = validate_claude_md(invalid_claude_md)
        assert not result.is_valid
        assert len(result.missing_sections) > 0

    def test_nonexistent_file(self, tmp_path):
        result = validate_claude_md(tmp_path / "nonexistent.md")
        assert not result.is_valid
        assert result.missing_sections == ["project_context", "conventions", "security_protocol"]

    def test_detects_hardcoded_secret(self, tmp_path):
        content = (
            "## project_context\n## conventions\n"
            '## security_protocol\napi_key: "sk-1234567890abcdef1234567890"'
        )
        f = tmp_path / "CLAUDE.md"
        f.write_text(content)
        result = validate_claude_md(f)
        assert len(result.security_issues) > 0

    def test_line_count_warning(self, tmp_path):
        content = "## project_context\n## conventions\n## security_protocol\nnever_commit:\n"
        content += "\n".join(f"- line {i}" for i in range(250))
        f = tmp_path / "CLAUDE.md"
        f.write_text(content)
        result = validate_claude_md(f)
        assert any("lines" in w for w in result.warnings)
