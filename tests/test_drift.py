"""Tests for drift detection."""

from __future__ import annotations

from ai_rules.drift import detect_drift, extract_section_content


class TestExtractSectionContent:
    def test_extracts_sections(self):
        content = "## section_one\ncontent one\n## section_two\ncontent two"
        sections = extract_section_content(content)
        assert "section_one" in sections
        assert "section_two" in sections
        assert "content one" in sections["section_one"]

    def test_empty_content(self):
        assert extract_section_content("") == {}


class TestDetectDrift:
    def test_no_drift_identical(self, valid_claude_md):
        # Use same file as both target and template
        drifts = detect_drift(valid_claude_md, template_path=valid_claude_md)
        # Should have no missing or content_drift items
        missing = [d for d in drifts if d.drift_type == "missing"]
        assert len(missing) == 0

    def test_missing_file(self, tmp_path):
        drifts = detect_drift(tmp_path / "nonexistent.md")
        assert len(drifts) > 0
        assert drifts[0].drift_type == "missing"

    def test_missing_template(self, valid_claude_md, tmp_path):
        drifts = detect_drift(valid_claude_md, template_path=tmp_path / "no-template.md")
        assert len(drifts) > 0
        assert drifts[0].severity == "high"

    def test_detects_missing_sections(self, tmp_path):
        template = tmp_path / "template.md"
        template.write_text("## required_section\nContent here\n## another\nMore content")

        target = tmp_path / "CLAUDE.md"
        target.write_text("## another\nMore content")

        drifts = detect_drift(target, template_path=template)
        missing = [d for d in drifts if d.drift_type == "missing"]
        assert len(missing) == 1
        assert "required_section" in missing[0].section

    def test_detects_content_drift(self, tmp_path):
        template = tmp_path / "template.md"
        template.write_text("## section\n" + "x" * 200)

        target = tmp_path / "CLAUDE.md"
        target.write_text("## section\nshort")

        drifts = detect_drift(target, template_path=template, threshold=0.3)
        content_drifts = [d for d in drifts if d.drift_type == "content_drift"]
        assert len(content_drifts) == 1
