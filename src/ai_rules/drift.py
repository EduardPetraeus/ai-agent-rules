"""Drift detection between CLAUDE.md and governance template.

Compares a project's CLAUDE.md against the standard template to find
sections that have drifted, been removed, or significantly changed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Section aliases for flexible matching
SECTION_ALIASES = {
    "session_protocol": "mandatory_session_protocol",
    "task_reporting": "mandatory_task_reporting",
    "security": "security_protocol",
    "context": "project_context",
}


@dataclass
class DriftItem:
    """A single drift finding."""

    section: str
    drift_type: str  # missing | content_drift | added
    severity: str  # high | medium | low
    message: str


def extract_section_content(content: str) -> dict[str, str]:
    """Extract sections and their content from markdown."""
    sections: dict[str, str] = {}
    current_section = None
    current_lines: list[str] = []

    for line in content.splitlines():
        match = re.match(r"^##\s+(\w[\w_]*)", line)
        if match:
            if current_section:
                sections[current_section] = "\n".join(current_lines).strip()
            current_section = match.group(1).strip().lower()
            current_lines = []
        elif current_section:
            current_lines.append(line)

    if current_section:
        sections[current_section] = "\n".join(current_lines).strip()

    return sections


def normalize_section_name(name: str) -> str:
    """Normalize section name, resolving aliases."""
    name = name.lower().strip()
    return SECTION_ALIASES.get(name, name)


def detect_drift(
    claude_md_path: Path,
    template_path: Path | None = None,
    threshold: float = 0.5,
) -> list[DriftItem]:
    """Detect drift between a CLAUDE.md and the governance template.

    Args:
        claude_md_path: Path to the CLAUDE.md to check.
        template_path: Path to template. Defaults to bundled template.
        threshold: Content length difference ratio to flag as drift (0.0-1.0).

    Returns:
        List of drift items found.
    """
    if template_path is None:
        template_path = Path(__file__).parent.parent.parent / "templates" / "CLAUDE.md"

    if not template_path.exists():
        return [
            DriftItem(
                section="template",
                drift_type="missing",
                severity="high",
                message=f"Template not found at {template_path}",
            )
        ]

    if not claude_md_path.exists():
        return [
            DriftItem(
                section="CLAUDE.md",
                drift_type="missing",
                severity="high",
                message="CLAUDE.md not found",
            )
        ]

    template_content = template_path.read_text()
    target_content = claude_md_path.read_text()

    template_sections = extract_section_content(template_content)
    target_sections = extract_section_content(target_content)

    # Normalize all section names
    template_normalized = {
        normalize_section_name(k): v for k, v in template_sections.items()
    }
    target_normalized = {
        normalize_section_name(k): v for k, v in target_sections.items()
    }

    drifts: list[DriftItem] = []

    # Required sections from template
    required_in_template = {
        "project_context",
        "conventions",
        "mandatory_session_protocol",
        "security_protocol",
        "mandatory_task_reporting",
        "verification",
    }

    # Check for missing sections
    for section in template_normalized:
        if section not in target_normalized:
            severity = "high" if section in required_in_template else "medium"
            drifts.append(
                DriftItem(
                    section=section,
                    drift_type="missing",
                    severity=severity,
                    message=f"Section '{section}' exists in template but missing in CLAUDE.md",
                )
            )

    # Check for content drift in shared sections
    for section in template_normalized:
        if section in target_normalized:
            template_len = len(template_normalized[section])
            target_len = len(target_normalized[section])

            if template_len == 0:
                continue

            ratio = abs(template_len - target_len) / max(template_len, 1)
            if ratio > threshold:
                direction = "shorter" if target_len < template_len else "longer"
                drifts.append(
                    DriftItem(
                        section=section,
                        drift_type="content_drift",
                        severity="medium",
                        message=(
                            f"Section '{section}' is {ratio:.0%} {direction} than template "
                            f"({target_len} vs {template_len} chars)"
                        ),
                    )
                )

    # Check for sections not in template (additions — informational)
    for section in target_normalized:
        if section not in template_normalized:
            drifts.append(
                DriftItem(
                    section=section,
                    drift_type="added",
                    severity="low",
                    message=(
                        f"Section '{section}' exists in CLAUDE.md "
                        f"but not in template (custom addition)"
                    ),
                )
            )

    return drifts
