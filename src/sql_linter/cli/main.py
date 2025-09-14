"""Main CLI entry point."""

import sys
from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.table import Table
from rich.syntax import Syntax
from rich.panel import Panel
from sql_linter import SQLLinter, __version__
from sql_linter.core.config import Config
from sql_linter.core.models import Severity

console = Console()


@click.group()
@click.version_option(version=__version__)
def cli():
    """SQL-Linter: AI-powered SQL linting and optimization tool."""
    pass


@cli.command()
@click.argument("query", required=False)
@click.option("-f", "--file", type=click.Path(exists=True), help="Lint SQL from file")
@click.option("-d", "--dialect", default="generic", help="SQL dialect (postgres, mysql, etc.)")
@click.option("--no-ai", is_flag=True, help="Disable AI suggestions")
@click.option("--config", type=click.Path(exists=True), help="Path to config file")
@click.option("--json", "output_json", is_flag=True, help="Output as JSON")
@click.option("--fail-on-error", is_flag=True, help="Exit with error code if issues found")
def lint(
    query: Optional[str],
    file: Optional[str],
    dialect: str,
    no_ai: bool,
    config: Optional[str],
    output_json: bool,
    fail_on_error: bool,
):
    """Lint a SQL query or file."""
    # Load configuration
    if config:
        linter_config = Config.from_file(Path(config))
    else:
        linter_config = Config()

    linter_config.linter.dialect = dialect

    # Initialize linter
    linter = SQLLinter(linter_config)

    # Get SQL to lint
    if file:
        with open(file, "r") as f:
            sql_queries = [q.strip() for q in f.read().split(";") if q.strip()]
    elif query:
        sql_queries = [query]
    elif not sys.stdin.isatty():
        # Read from stdin
        sql_queries = [q.strip() for q in sys.stdin.read().split(";") if q.strip()]
    else:
        console.print("[red]Error: Provide a query, file, or pipe SQL via stdin[/red]")
        sys.exit(1)

    # Lint each query
    all_passed = True
    for i, sql in enumerate(sql_queries, 1):
        result = linter.lint(sql, enable_ai=not no_ai)

        if output_json:
            import json

            console.print(json.dumps(result.model_dump(), indent=2))
        else:
            _display_result(result, i, len(sql_queries))

        if not result.passed:
            all_passed = False

    # Exit with error code if requested and issues found
    if fail_on_error and not all_passed:
        sys.exit(1)


@cli.command()
@click.argument("query")
@click.option("-d", "--dialect", default="generic", help="SQL dialect")
def format(query: str, dialect: str):
    """Format a SQL query."""
    from sql_linter.parsers.sql_parser import SQLParser

    parser = SQLParser(dialect=dialect)
    formatted = parser.format_sql(query, pretty=True)

    console.print(Panel(Syntax(formatted, "sql", theme="monokai"), title="Formatted SQL"))


@cli.command()
@click.argument("query")
@click.option("-d", "--dialect", default="generic", help="SQL dialect")
def analyze(query: str, dialect: str):
    """Analyze SQL query structure."""
    from sql_linter.parsers.sql_parser import SQLParser

    parser = SQLParser(dialect=dialect)
    metadata = parser.extract_metadata(query)

    table = Table(title="Query Analysis")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="magenta")

    for key, value in metadata.items():
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value) if value else "None"
        table.add_row(key, str(value))

    console.print(table)


@cli.command()
def rules():
    """List all available linting rules."""
    from sql_linter.rules import registry

    table = Table(title="Available Linting Rules")
    table.add_column("Rule ID", style="cyan")
    table.add_column("Name", style="magenta")
    table.add_column("Severity", style="yellow")
    table.add_column("Enabled", style="green")

    for rule in registry.get_all():
        enabled = "✓" if rule.enabled else "✗"
        table.add_row(rule.rule_id, rule.name, rule.severity.value, enabled)

    console.print(table)


@cli.command()
@click.option("--host", default="0.0.0.0", help="Server host")
@click.option("--port", default=8000, help="Server port")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def serve(host: str, port: int, reload: bool):
    """Start the API server."""
    try:
        import uvicorn
        from sql_linter.api.server import app

        console.print(f"[green]Starting SQL Linter API server on {host}:{port}[/green]")
        uvicorn.run(app, host=host, port=port, reload=reload)
    except ImportError:
        console.print("[red]Error: uvicorn not installed. Install with: pip install uvicorn[/red]")
        sys.exit(1)


def _display_result(result, query_num: int, total_queries: int):
    """Display lint result in a nice format."""
    # Header
    if total_queries > 1:
        console.print(f"\n[bold]Query {query_num}/{total_queries}[/bold]")

    # Status
    status_color = "green" if result.passed else "red"
    status_text = "✓ PASSED" if result.passed else "✗ FAILED"
    console.print(f"[{status_color}]{status_text}[/{status_color}]")

    # Stats
    console.print(
        f"Errors: {result.error_count} | "
        f"Warnings: {result.warning_count} | "
        f"Info: {result.info_count} | "
        f"Time: {result.execution_time_ms:.1f}ms"
    )

    if result.ai_enhanced:
        console.print("[dim]AI suggestions included[/dim]")

    # Issues
    if result.issues:
        console.print("\n[bold]Issues:[/bold]")
        for issue in result.issues:
            _display_issue(issue)
    else:
        console.print("[green]No issues found![/green]")

    console.print()


def _display_issue(issue):
    """Display a single issue."""
    # Color based on severity
    colors = {
        Severity.ERROR: "red",
        Severity.WARNING: "yellow",
        Severity.INFO: "blue",
        Severity.HINT: "cyan",
    }
    color = colors.get(issue.severity, "white")

    # Format location
    location = ""
    if issue.line:
        location = f"Line {issue.line}"
        if issue.column:
            location += f", Col {issue.column}"
        location = f"[dim]{location}[/dim] "

    console.print(f"  [{color}]●[/{color}] {location}[{color}]{issue.message}[/{color}]")
    console.print(f"    [dim]Rule: {issue.rule_id}[/dim]")

    if issue.sql_snippet:
        console.print(f"    [dim]Snippet: {issue.sql_snippet[:80]}...[/dim]")

    if issue.suggestion:
        console.print(f"    💡 {issue.suggestion}")

    if issue.fix:
        console.print(f"    🔧 Suggested fix:\n       {issue.fix}")


if __name__ == "__main__":
    cli()
