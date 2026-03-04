"""Shared test fixtures for ai-agent-rules."""

from __future__ import annotations

import pytest


@pytest.fixture
def tmp_repo(tmp_path):
    """Create a temporary repo-like directory."""
    return tmp_path


@pytest.fixture
def valid_claude_md(tmp_path):
    """Create a valid CLAUDE.md with required sections."""
    content = """# CLAUDE.md

## project_context
project_name: "Test Project"
description: "A test project"
stack: "Python"

## conventions
naming:
  files: snake_case
  classes: PascalCase

## security_protocol
never_commit:
  - API keys
  - passwords
  - PII

## mandatory_session_protocol
on_session_start:
  1. Read PROJECT_PLAN.md

## mandatory_task_reporting
after_every_completed_task:
  present: task status

## verification
before_claiming_done:
  - Run tests

## model_routing
routing_table:
  security_review: opus

## governance_sync
on_session_start drift_detection:
  - Compare work against plan

## kill_switch
You MUST immediately stop if:
  - Confidence below 30%
"""
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text(content)
    return claude_md


@pytest.fixture
def minimal_claude_md(tmp_path):
    """Create a minimal CLAUDE.md with only required sections."""
    content = """# CLAUDE.md

## project_context
project_name: "Minimal"

## conventions
naming:
  files: snake_case

## security_protocol
never_commit:
  - API keys
"""
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text(content)
    return claude_md


@pytest.fixture
def invalid_claude_md(tmp_path):
    """Create an invalid CLAUDE.md missing required sections."""
    content = """# CLAUDE.md

## some_random_section
This has no required sections.
"""
    claude_md = tmp_path / "CLAUDE.md"
    claude_md.write_text(content)
    return claude_md


@pytest.fixture
def parent_claude_md(tmp_path):
    """Create a parent CLAUDE.org.md for inheritance testing."""
    content = """# CLAUDE.org.md

## org_security
# INHERITANCE: safety — higher-wins
never_commit:
  - API keys
  - passwords

## org_naming
# INHERITANCE: safety — higher-wins
identifiers: snake_case

## org_kill_switch
# INHERITANCE: safety — higher-wins
mandatory_stop_conditions:
  - Confidence below 30%
  - max_files_per_session: 15
"""
    parent = tmp_path / "CLAUDE.org.md"
    parent.write_text(content)
    return parent


@pytest.fixture
def child_with_inheritance(tmp_path, parent_claude_md):
    """Create a child CLAUDE.md that inherits from parent."""
    content = f"""# CLAUDE.md

## inherits_from
- org: {parent_claude_md}

## project_context
project_name: "Child Project"

## conventions
naming:
  files: snake_case

## security_protocol
never_commit:
  - API keys
  - passwords
  - PII

## org_security
# INHERITANCE: safety — higher-wins
never_commit:
  - API keys
  - passwords

## org_naming
# INHERITANCE: safety — higher-wins
identifiers: snake_case

## org_kill_switch
# INHERITANCE: safety — higher-wins
mandatory_stop_conditions:
  - Confidence below 30%
  - max_files_per_session: 15
"""
    child = tmp_path / "CLAUDE.md"
    child.write_text(content)
    return child
