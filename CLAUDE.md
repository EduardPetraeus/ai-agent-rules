# CLAUDE.md — ai-agent-rules

This file governs all AI agent sessions in this repository.

## project_context

project_name: "ai-agent-rules"
description: "Governance framework for AI-assisted development"
stack: "Python 3.10+, Typer, Rich, PyYAML"
repository: "https://github.com/EduardPetraeus/ai-agent-rules"
license: MIT

## conventions

naming:
  files: snake_case for Python, kebab-case for markdown and directories
  classes: PascalCase
  variables: snake_case
  constants: UPPER_SNAKE_CASE
  branches: "feature/ | fix/ | docs/ | refactor/ | test/"
  commits: "type(scope): description"

language: English for all code, comments, docstrings, and documentation.

file_structure:
  source_code: src/ai_rules/
  tests: tests/
  templates: templates/
  agents: agents/
  patterns: patterns/
  ci_cd: ci-cd/

## security_protocol

never_commit:
  - API keys, tokens, secrets
  - Passwords or credentials
  - PII of any kind
  - Real data samples

## mandatory_session_protocol

on_session_start:
  1. Read this CLAUDE.md
  2. Check open GitHub issues for in-progress work
  3. Confirm scope before writing code

during_session:
  - Run tests after changes: pytest
  - Run linter: ruff check src/ tests/
  - Format: ruff format src/ tests/

on_session_end:
  - All tests pass
  - Linter clean
  - Changes committed to feature branch

## verification

before_claiming_done:
  - pytest passes
  - ruff check passes
  - CLI commands work: ai-rules --help, ai-rules check, ai-rules init

## kill_switch

Stop immediately if:
  - About to commit secrets
  - Tests failing and cause unknown
  - Modifying files outside src/, tests/, templates/, agents/, patterns/, ci-cd/, configs/, compliance/
