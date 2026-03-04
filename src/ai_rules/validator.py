"""CLAUDE.md validation engine.

Validates that a CLAUDE.md file contains required sections, security rules,
and follows governance conventions.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_SECTIONS = [
    "project_context",
    "conventions",
    "security_protocol",
]

RECOMMENDED_SECTIONS = [
    "mandatory_session_protocol",
    "mandatory_task_reporting",
    "verification",
    "model_routing",
    "governance_sync",
    "kill_switch",
]

SECURITY_KEYWORDS = [
    "never_commit",
    "api key",
    "token",
    "secret",
    "credential",
    "password",
    "pii",
]

DANGEROUS_PATTERNS = [
    r"(?i)(api[_-]?key|token|secret|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
    r"(?i)bearer\s+[a-zA-Z0-9\-_.~+/]{20,}",
    r"(?i)(sk-|pk-|ghp_|gho_|github_pat_)[a-zA-Z0-9]{20,}",
    r"(?i)-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----",
]


@dataclass
class ValidationResult:
    """Result of CLAUDE.md validation."""

    is_valid: bool = True
    missing_sections: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    security_issues: list[str] = field(default_factory=list)
    found_sections: list[str] = field(default_factory=list)
    line_count: int = 0


def extract_sections(content: str) -> list[str]:
    """Extract h2 section names from markdown content."""
    sections = []
    for match in re.finditer(r"^##\s+(\w[\w_]*)", content, re.MULTILINE):
        sections.append(match.group(1).strip().lower())
    return sections


def validate_claude_md(path: Path) -> ValidationResult:
    """Validate a CLAUDE.md file against governance rules.

    Checks:
    - Required sections present
    - Security protocol has never_commit list
    - No hardcoded secrets
    - Line count within bounds
    - Recommended sections noted as warnings
    """
    result = ValidationResult()

    if not path.exists():
        result.is_valid = False
        result.missing_sections = list(REQUIRED_SECTIONS)
        return result

    content = path.read_text()
    result.line_count = len(content.splitlines())

    sections = extract_sections(content)
    result.found_sections = sections

    # Check required sections
    for section in REQUIRED_SECTIONS:
        # Allow flexible matching: mandatory_session_protocol matches session_protocol
        found = any(
            section in s or s in section
            for s in sections
        )
        if not found:
            result.missing_sections.append(section)
            result.is_valid = False

    # Check recommended sections
    for section in RECOMMENDED_SECTIONS:
        found = any(
            section in s or s in section
            for s in sections
        )
        if not found:
            result.warnings.append(f"Recommended section missing: {section}")

    # Check security content
    content_lower = content.lower()
    has_security = any(kw in content_lower for kw in SECURITY_KEYWORDS)
    if not has_security:
        result.warnings.append("No security keywords found. Consider adding never_commit rules.")

    # Scan for hardcoded secrets
    for pattern in DANGEROUS_PATTERNS:
        matches = re.findall(pattern, content)
        if matches:
            result.security_issues.append(
                f"Potential secret detected matching pattern: {pattern[:40]}..."
            )
            result.is_valid = False

    # Line count warnings
    if result.line_count > 500:
        result.warnings.append(
            f"CLAUDE.md is {result.line_count} lines. Target <200 for agent reliability."
        )
    elif result.line_count > 200:
        result.warnings.append(
            f"CLAUDE.md is {result.line_count} lines. Consider splitting into inherited levels."
        )

    return result
