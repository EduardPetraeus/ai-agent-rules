"""Constitutional inheritance validator.

Validates that child CLAUDE.md files do not weaken parent safety rules.
Enforces three invariants:
1. Missing required sections: child cannot remove sections required by parent
2. Prohibited permissions: child cannot grant capabilities parent explicitly prohibits
3. Threshold lowering: child cannot lower numeric thresholds set by parent
"""

from __future__ import annotations

import contextlib
import re
from dataclasses import dataclass, field
from pathlib import Path

# Permissions that cannot be granted if parent prohibits them
PROHIBITED_PERMISSIONS = [
    "force push",
    "force-push",
    "skip ci",
    "skip-ci",
    "no-verify",
    "skip hooks",
    "skip pre-commit",
    "disable security",
    "auto-merge",
    "commit to main",
    "commit to prd",
]

# Threshold patterns: key → regex to extract numeric value
THRESHOLD_PATTERNS = {
    "confidence": r"(?:confidence|below)[:\s]+(\d+)",
    "max_files": r"(?:max[_\s]files|maximum[_\s]\d*[_\s]*files)[:\s]+(\d+)",
    "blast_radius": r"(?:blast[_\s]radius|max[_\s]files[_\s]per[_\s]session)[:\s]+(\d+)",
    "test_coverage": r"(?:test[_\s]coverage|coverage[_\s]minimum)[:\s]+(\d+)",
}


@dataclass
class InheritanceViolation:
    """A single inheritance violation."""

    violation_type: str  # missing_section | prohibited_permission | threshold_lowered
    description: str
    parent_rule: str
    child_rule: str


@dataclass
class InheritanceResult:
    """Result of inheritance validation."""

    is_valid: bool = True
    errors: list[str] = field(default_factory=list)
    violations: list[InheritanceViolation] = field(default_factory=list)
    chain: list[str] = field(default_factory=list)


def parse_inherits_from(content: str) -> list[dict[str, str]]:
    """Parse the inherits_from section to find parent references.

    Supports formats:
    - org: path/to/CLAUDE.org.md
    - team: path/to/CLAUDE.team.md
    - org: https://github.com/...
    """
    parents = []
    in_section = False

    for line in content.splitlines():
        if re.match(r"^##\s+inherits_from", line):
            in_section = True
            continue
        if in_section and re.match(r"^##\s+", line):
            break
        if in_section:
            match = re.match(r"\s*-?\s*(org|team):\s*(.+)", line)
            if match:
                parents.append({
                    "level": match.group(1).strip(),
                    "path": match.group(2).strip(),
                })

    return parents


def _resolve_parent_path(reference: str, child_path: Path) -> Path | None:
    """Resolve parent reference to a local path.

    Only resolves local file paths. URLs are not fetched (security).
    """
    if reference.startswith(("http://", "https://")):
        return None

    path = Path(reference).expanduser()
    if path.is_absolute():
        return path if path.exists() else None

    # Relative to child
    relative = child_path.parent / path
    if relative.exists():
        return relative.resolve()

    return None


def _extract_sections(content: str) -> set[str]:
    """Extract section names from markdown."""
    return {
        match.group(1).strip().lower()
        for match in re.finditer(r"^##\s+(\w[\w_]*)", content, re.MULTILINE)
    }


def _extract_thresholds(content: str) -> dict[str, int]:
    """Extract numeric thresholds from content."""
    thresholds = {}
    content_lower = content.lower()

    for key, pattern in THRESHOLD_PATTERNS.items():
        match = re.search(pattern, content_lower)
        if match:
            with contextlib.suppress(ValueError):
                thresholds[key] = int(match.group(1))

    return thresholds


def _check_prohibited_permissions(
    parent_content: str, child_content: str
) -> list[InheritanceViolation]:
    """Check that child does not grant prohibited permissions."""
    violations = []
    child_lower = child_content.lower()
    parent_lower = parent_content.lower()

    for permission in PROHIBITED_PERMISSIONS:
        # Check if parent prohibits it (mentioned in never/not/prohibited context)
        parent_prohibits = any(
            f"{neg} {permission}" in parent_lower or f"{permission}" in parent_lower
            for neg in ["never", "not", "prohibited", "forbidden", "do not"]
        )

        if not parent_prohibits:
            continue

        # Check if child allows it (mentioned in allow/enable/permit context)
        child_allows = any(
            f"{allow} {permission}" in child_lower
            for allow in ["allow", "enable", "permit", "can"]
        )

        if child_allows:
            violations.append(
                InheritanceViolation(
                    violation_type="prohibited_permission",
                    description=f"Child grants '{permission}' which parent prohibits",
                    parent_rule=f"Prohibits: {permission}",
                    child_rule=f"Allows: {permission}",
                )
            )

    return violations


def validate_inheritance(child_path: Path) -> InheritanceResult:
    """Validate constitutional inheritance for a CLAUDE.md file.

    Checks:
    1. Parent references can be resolved
    2. Child has all required parent sections
    3. Child does not grant prohibited permissions
    4. Child does not lower numeric thresholds
    """
    result = InheritanceResult()

    if not child_path.exists():
        result.is_valid = False
        result.errors.append(f"File not found: {child_path}")
        return result

    child_content = child_path.read_text()
    parents = parse_inherits_from(child_content)

    if not parents:
        result.chain = [str(child_path.name)]
        # No parents = standalone, valid by default
        return result

    result.chain.append(str(child_path.name))

    for parent_ref in parents:
        parent_path = _resolve_parent_path(parent_ref["path"], child_path)

        if parent_path is None:
            if parent_ref["path"].startswith(("http://", "https://")):
                result.errors.append(
                    f"URL parent references not validated locally: {parent_ref['path']}"
                )
            else:
                result.is_valid = False
                result.errors.append(
                    f"Parent not found: {parent_ref['level']}: {parent_ref['path']}"
                )
            continue

        result.chain.insert(0, f"{parent_ref['level']}: {parent_path.name}")
        parent_content = parent_path.read_text()

        # Check 1: Missing required sections
        parent_sections = _extract_sections(parent_content)
        child_sections = _extract_sections(child_content)

        # Filter to safety-marked sections (those with "INHERITANCE: safety")
        safety_sections = set()
        for section in parent_sections:
            section_pattern = rf"##\s+{re.escape(section)}.*?(?=\n##|\Z)"
            match = re.search(section_pattern, parent_content, re.DOTALL | re.IGNORECASE)
            if match and "inheritance: safety" in match.group(0).lower():
                safety_sections.add(section)

        for section in safety_sections:
            if section not in child_sections:
                result.violations.append(
                    InheritanceViolation(
                        violation_type="missing_section",
                        description=f"Required safety section '{section}' missing in child",
                        parent_rule=f"Section '{section}' marked as safety-inheriting",
                        child_rule="Section not present",
                    )
                )

        # Check 2: Prohibited permissions
        result.violations.extend(
            _check_prohibited_permissions(parent_content, child_content)
        )

        # Check 3: Threshold lowering
        parent_thresholds = _extract_thresholds(parent_content)
        child_thresholds = _extract_thresholds(child_content)

        for key, parent_val in parent_thresholds.items():
            if key in child_thresholds:
                child_val = child_thresholds[key]
                # For thresholds like confidence/coverage: child cannot go LOWER
                # For thresholds like max_files: child cannot go HIGHER
                if key in ("max_files", "blast_radius"):
                    if child_val > parent_val:
                        result.violations.append(
                            InheritanceViolation(
                                violation_type="threshold_lowered",
                                description=(
                                    f"Child raises {key} limit from {parent_val} to {child_val}"
                                ),
                                parent_rule=f"{key}: {parent_val}",
                                child_rule=f"{key}: {child_val}",
                            )
                        )
                else:
                    if child_val < parent_val:
                        result.violations.append(
                            InheritanceViolation(
                                violation_type="threshold_lowered",
                                description=(
                                    f"Child lowers {key} from {parent_val} to {child_val}"
                                ),
                                parent_rule=f"{key}: {parent_val}",
                                child_rule=f"{key}: {child_val}",
                            )
                        )

    if result.violations:
        result.is_valid = False
        for v in result.violations:
            result.errors.append(f"[{v.violation_type}] {v.description}")

    return result
