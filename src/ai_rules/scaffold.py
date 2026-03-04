"""Project scaffolding with governance from day 1.

Generates a new project directory with CLAUDE.md, CI workflows,
ruff config, and governance templates pre-configured.
"""

from __future__ import annotations

import shutil
from pathlib import Path

STACKS = {
    "python": {
        "description": "Python project with src layout",
        "dirs": ["src", "tests", "docs", "docs/adr", "scripts"],
        "templates": ["CLAUDE.md", "governance/ARCHITECTURE.md", "governance/CHANGELOG.md",
                       "governance/PROJECT_PLAN.md"],
    },
    "python-data": {
        "description": "Data engineering project with medallion architecture",
        "dirs": ["src/bronze", "src/silver", "src/gold", "tests", "docs", "docs/adr", "scripts"],
        "templates": ["CLAUDE.md", "governance/ARCHITECTURE.md", "governance/CHANGELOG.md",
                       "governance/PROJECT_PLAN.md"],
    },
    "python-web": {
        "description": "Web application with FastAPI/Flask layout",
        "dirs": ["src/api", "src/models", "src/services", "tests", "docs", "docs/adr",
                 "static", "templates"],
        "templates": ["CLAUDE.md", "governance/ARCHITECTURE.md", "governance/CHANGELOG.md",
                       "governance/PROJECT_PLAN.md"],
    },
}


def scaffold_project(
    target: Path,
    stack: str = "python",
    enterprise: bool = False,
) -> dict:
    """Scaffold a new project with governance files.

    Args:
        target: Target directory for the new project.
        stack: Project stack template (python, python-data, python-web).
        enterprise: Use enterprise templates.

    Returns:
        Dict with success status and files created.
    """
    if stack not in STACKS:
        return {
            "success": False,
            "error": f"Unknown stack: {stack}. Available: {', '.join(STACKS.keys())}",
            "files_created": [],
        }

    stack_config = STACKS[stack]
    template_dir = Path(__file__).parent.parent.parent / "templates"
    files_created: list[str] = []

    # Create directories
    for dir_path in stack_config["dirs"]:
        full_path = target / dir_path
        full_path.mkdir(parents=True, exist_ok=True)

    # Copy governance templates
    for template_name in stack_config["templates"]:
        source = template_dir / template_name
        if template_name == "CLAUDE.md" and enterprise:
            # For enterprise, also copy org and team templates
            for extra in ["CLAUDE.org.enterprise.md", "CLAUDE.team.enterprise.md"]:
                extra_source = template_dir / extra
                if extra_source.exists():
                    dest = target / extra.replace(".enterprise", "")
                    shutil.copy2(extra_source, dest)
                    files_created.append(str(dest.relative_to(target)))

        if source.exists():
            # Map governance/ templates to root
            dest_name = template_name.replace("governance/", "")
            dest = target / dest_name
            shutil.copy2(source, dest)
            files_created.append(str(dest.relative_to(target)))

    # Copy configs
    config_dir = Path(__file__).parent.parent.parent / "configs"
    for config_file in ["ruff.toml", ".pre-commit-config.yaml"]:
        source = config_dir / config_file
        if source.exists():
            dest = target / config_file
            shutil.copy2(source, dest)
            files_created.append(str(dest.relative_to(target)))

    # Copy CI workflow
    ci_source = template_dir.parent / "ci-cd" / "github-actions" / "governance-check.yml"
    if ci_source.exists():
        ci_dest = target / ".github" / "workflows" / "governance-check.yml"
        ci_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ci_source, ci_dest)
        files_created.append(str(ci_dest.relative_to(target)))

    # Create __init__.py files
    for dir_path in stack_config["dirs"]:
        if dir_path.startswith("src"):
            init_file = target / dir_path / "__init__.py"
            if not init_file.exists():
                init_file.write_text("")
                files_created.append(str(init_file.relative_to(target)))

    # Create tests __init__.py
    tests_init = target / "tests" / "__init__.py"
    if not tests_init.exists():
        tests_init.write_text("")
        files_created.append(str(tests_init.relative_to(target)))

    return {
        "success": True,
        "error": None,
        "files_created": sorted(files_created),
    }
