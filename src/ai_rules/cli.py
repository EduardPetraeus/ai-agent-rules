"""CLI entry point for ai-rules."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ai_rules.drift import detect_drift
from ai_rules.health import calculate_health_score
from ai_rules.inheritance import validate_inheritance
from ai_rules.scaffold import scaffold_project
from ai_rules.validator import ValidationResult, validate_claude_md

app = typer.Typer(
    name="ai-rules",
    help="Governance framework for AI-assisted development.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def init(
    org: bool = typer.Option(False, "--org", help="Initialize CLAUDE.org.md (organization level)"),
    team: bool = typer.Option(False, "--team", help="Initialize CLAUDE.team.md (team level)"),
    enterprise: bool = typer.Option(
        False, "--enterprise", help="Use enterprise templates with extended controls"
    ),
    path: Path = typer.Option(".", "--path", "-p", help="Target directory"),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing files"),
) -> None:
    """Initialize governance files in current directory."""
    target = path.resolve()

    if org:
        template_name = "CLAUDE.org.enterprise.md" if enterprise else "CLAUDE.org.md"
        target_file = target / "CLAUDE.org.md"
    elif team:
        template_name = "CLAUDE.team.enterprise.md" if enterprise else "CLAUDE.team.md"
        target_file = target / "CLAUDE.team.md"
    else:
        template_name = "CLAUDE.md"
        target_file = target / "CLAUDE.md"

    if target_file.exists() and not force:
        console.print(f"[yellow]{target_file.name} already exists. Use --force to overwrite.[/]")
        raise typer.Exit(1)

    template_dir = Path(__file__).parent.parent.parent / "templates"
    template_path = template_dir / template_name

    if not template_path.exists():
        console.print(f"[red]Template not found: {template_name}[/]")
        raise typer.Exit(1)

    target_file.write_text(template_path.read_text())
    console.print(f"[green]Created {target_file.name}[/] from template [cyan]{template_name}[/]")


@app.command()
def check(
    path: Path = typer.Option(".", "--path", "-p", help="Directory to check"),
    drift: bool = typer.Option(False, "--drift", help="Check for drift from template"),
    health: bool = typer.Option(False, "--health", help="Calculate governance health score"),
    inheritance: bool = typer.Option(
        False, "--inheritance", help="Validate constitutional inheritance cascade"
    ),
) -> None:
    """Validate CLAUDE.md against governance rules."""
    target = path.resolve()

    if health:
        _run_health_check(target)
    elif drift:
        _run_drift_check(target)
    elif inheritance:
        _run_inheritance_check(target)
    else:
        _run_validation(target)


@app.command()
def fix(
    path: Path = typer.Option(".", "--path", "-p", help="Directory to fix"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be fixed"),
) -> None:
    """Auto-fix common CLAUDE.md issues."""
    target = path.resolve()
    claude_md = target / "CLAUDE.md"

    if not claude_md.exists():
        console.print("[red]No CLAUDE.md found. Run 'ai-rules init' first.[/]")
        raise typer.Exit(1)

    result = validate_claude_md(claude_md)
    if not result.missing_sections:
        console.print("[green]No fixable issues found.[/]")
        return

    if dry_run:
        console.print("[yellow]Would add missing sections:[/]")
        for section in result.missing_sections:
            console.print(f"  - {section}")
        return

    content = claude_md.read_text()
    template_dir = Path(__file__).parent.parent.parent / "templates"
    template = template_dir / "CLAUDE.md"

    if not template.exists():
        console.print("[red]Template not found for auto-fix.[/]")
        raise typer.Exit(1)

    template_content = template.read_text()
    added = []

    for section in result.missing_sections:
        marker = f"## {section}"
        if marker in template_content:
            start = template_content.index(marker)
            next_section = template_content.find("\n## ", start + 1)
            if next_section == -1:
                snippet = template_content[start:]
            else:
                snippet = template_content[start:next_section]
            content += f"\n\n{snippet.strip()}\n"
            added.append(section)

    if added:
        claude_md.write_text(content)
        console.print(f"[green]Added {len(added)} missing sections:[/]")
        for section in added:
            console.print(f"  + {section}")
    else:
        console.print("[yellow]No sections could be auto-fixed from template.[/]")


@app.command(name="scaffold")
def scaffold_cmd(
    path: Path = typer.Option(".", "--path", "-p", help="Target directory"),
    stack: str = typer.Option("python", "--stack", "-s", help="Project stack template"),
    enterprise: bool = typer.Option(False, "--enterprise", help="Use enterprise templates"),
) -> None:
    """Scaffold a new project with governance from day 1."""
    target = path.resolve()
    result = scaffold_project(target, stack=stack, enterprise=enterprise)

    if result["success"]:
        console.print(f"[green]Scaffolded project at {target}[/]")
        console.print(f"[cyan]Stack: {stack}[/]")
        console.print(f"[cyan]Files created: {len(result['files_created'])}[/]")
        for f in result["files_created"]:
            console.print(f"  + {f}")
    else:
        console.print(f"[red]Scaffold failed: {result['error']}[/]")
        raise typer.Exit(1)


def _run_validation(target: Path) -> None:
    """Run CLAUDE.md validation."""
    claude_md = target / "CLAUDE.md"
    if not claude_md.exists():
        console.print("[red]No CLAUDE.md found. Run 'ai-rules init' first.[/]")
        raise typer.Exit(1)

    result = validate_claude_md(claude_md)
    _display_validation_result(result)

    if not result.is_valid:
        raise typer.Exit(1)


def _run_health_check(target: Path) -> None:
    """Run health score calculation."""
    score = calculate_health_score(target)

    color = "green" if score.total >= 70 else "yellow" if score.total >= 40 else "red"
    console.print(
        Panel(
            f"[{color}]{score.total}/100[/]",
            title="Governance Health Score",
            subtitle=score.grade,
        )
    )

    table = Table(title="Score Breakdown")
    table.add_column("Category", style="cyan")
    table.add_column("Score", justify="right")
    table.add_column("Max", justify="right")

    for category, value in score.breakdown.items():
        table.add_row(category, str(value["score"]), str(value["max"]))

    console.print(table)

    if score.recommendations:
        console.print("\n[yellow]Recommendations:[/]")
        for rec in score.recommendations:
            console.print(f"  - {rec}")

    if score.total < 40:
        raise typer.Exit(1)


def _run_drift_check(target: Path) -> None:
    """Run drift detection."""
    claude_md = target / "CLAUDE.md"
    if not claude_md.exists():
        console.print("[red]No CLAUDE.md found.[/]")
        raise typer.Exit(1)

    drifts = detect_drift(claude_md)

    if not drifts:
        console.print("[green]No drift detected. CLAUDE.md is aligned with template.[/]")
        return

    console.print(f"[yellow]Found {len(drifts)} drift(s):[/]")
    for d in drifts:
        severity_color = {"high": "red", "medium": "yellow", "low": "cyan"}.get(
            d.severity, "white"
        )
        console.print(f"  [{severity_color}][{d.severity.upper()}][/] {d.message}")

    high_count = sum(1 for d in drifts if d.severity == "high")
    if high_count > 0:
        raise typer.Exit(1)


def _run_inheritance_check(target: Path) -> None:
    """Run constitutional inheritance validation."""
    claude_md = target / "CLAUDE.md"
    if not claude_md.exists():
        console.print("[red]No CLAUDE.md found.[/]")
        raise typer.Exit(1)

    result = validate_inheritance(claude_md)

    if result.is_valid:
        console.print("[green]Constitutional inheritance is valid.[/]")
        if result.chain:
            console.print("[cyan]Inheritance chain:[/]")
            for level in result.chain:
                console.print(f"  {level}")
    else:
        console.print("[red]Inheritance validation failed:[/]")
        for error in result.errors:
            console.print(f"  - {error}")
        raise typer.Exit(1)


def _display_validation_result(result: ValidationResult) -> None:
    """Display validation result with rich formatting."""
    if result.is_valid:
        console.print("[green]CLAUDE.md is valid.[/]")
    else:
        console.print("[red]CLAUDE.md validation failed.[/]")

    if result.missing_sections:
        console.print(f"\n[red]Missing required sections ({len(result.missing_sections)}):[/]")
        for section in result.missing_sections:
            console.print(f"  - {section}")

    if result.warnings:
        console.print(f"\n[yellow]Warnings ({len(result.warnings)}):[/]")
        for warning in result.warnings:
            console.print(f"  - {warning}")

    if result.security_issues:
        console.print(f"\n[red]Security issues ({len(result.security_issues)}):[/]")
        for issue in result.security_issues:
            console.print(f"  ! {issue}")


if __name__ == "__main__":
    app()
