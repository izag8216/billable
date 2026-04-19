from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .models import Project, Session

console = Console()


def format_duration(seconds: int) -> str:
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    if minutes > 0:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def format_currency(amount: float, currency: str) -> str:
    symbols = {"JPY": "\u00a5", "USD": "$", "EUR": "\u20ac", "GBP": "\u00a3"}
    symbol = symbols.get(currency, currency)
    if currency == "JPY":
        return f"{symbol}{amount:,.0f}"
    return f"{symbol}{amount:,.2f}"


def show_status(session: Session, project: Optional[Project] = None) -> None:
    elapsed = session.elapsed_seconds
    rate = project.rate if project else 0
    currency = project.currency if project else "JPY"
    running_earnings = (elapsed / 3600) * rate

    time_str = format_duration(elapsed)
    earning_str = format_currency(running_earnings, currency) if rate > 0 else "---"

    project_text = Text()
    project_text.append("Project: ", style="dim")
    project_text.append(session.project, style="bold cyan")
    project_text.append("  ")
    project_text.append("Elapsed: ", style="dim")
    project_text.append(time_str, style="bold green")
    project_text.append("\n")
    project_text.append("Rate: ", style="dim")
    project_text.append(format_currency(rate, currency) + "/h", style="bold yellow")
    project_text.append("  ")
    project_text.append("Earning: ", style="dim")
    project_text.append(earning_str, style="bold magenta")
    project_text.append("\n")
    project_text.append("Started: ", style="dim")
    project_text.append(session.start_dt.strftime("%Y-%m-%d %H:%M:%S"), style="white")

    panel = Panel(project_text, title="[bold]Active Session[/]", border_style="green", expand=False)
    console.print(panel)


def show_sessions_table(sessions: list[Session], title: str = "Sessions") -> None:
    if not sessions:
        console.print(f"[dim]No {title.lower()} found.[/]")
        return

    table = Table(title=title, show_lines=True)
    table.add_column("Project", style="cyan")
    table.add_column("Start", style="white")
    table.add_column("Duration", style="green", justify="right")
    table.add_column("Earnings", style="magenta", justify="right")
    table.add_column("Note", style="dim")

    for s in sessions:
        duration = format_duration(s.duration_seconds or 0)
        earnings_str = "---"
        if s.earnings is not None:
            earnings_str = f"{s.earnings:,.2f}"
        start = s.start_dt.strftime("%m/%d %H:%M")
        table.add_row(s.project, start, duration, earnings_str, s.note or "")

    console.print(table)


def show_projects_table(projects: list[Project]) -> None:
    if not projects:
        console.print("[dim]No projects found. Start one with: billable start --project <name>[/]")
        return

    table = Table(title="Projects", show_lines=True)
    table.add_column("Name", style="bold cyan")
    table.add_column("Rate", style="yellow", justify="right")
    table.add_column("Currency", style="white")
    table.add_column("Created", style="dim")

    for p in projects:
        rate_str = format_currency(p.rate, p.currency) + "/h"
        created = p.created_at[:10]
        table.add_row(p.name, rate_str, p.currency, created)

    console.print(table)


def show_report(
    sessions: list[Session],
    title: str,
    projects: Optional[dict[str, Project]] = None,
) -> None:
    if not sessions:
        console.print(f"[dim]No sessions found for {title.lower()}.[/]")
        return

    total_seconds = 0
    total_earnings = 0.0
    by_project: dict[str, dict[str, object]] = {}

    for s in sessions:
        secs = s.duration_seconds or 0
        earn = s.earnings or 0
        total_seconds += secs
        total_earnings += earn

        if s.project not in by_project:
            by_project[s.project] = {"seconds": 0, "earnings": 0.0, "count": 0}
        by_project[s.project]["seconds"] += secs  # type: ignore[operator]
        by_project[s.project]["earnings"] += earn  # type: ignore[operator]
        by_project[s.project]["count"] += 1  # type: ignore[operator]

    table = Table(title=title, show_lines=True)
    table.add_column("Project", style="bold cyan")
    table.add_column("Sessions", style="white", justify="right")
    table.add_column("Time", style="green", justify="right")
    table.add_column("Earnings", style="magenta", justify="right")

    for proj_name, data in sorted(by_project.items()):
        currency = "JPY"
        if projects and proj_name in projects:
            currency = projects[proj_name].currency
        table.add_row(
            proj_name,
            str(data["count"]),
            format_duration(data["seconds"]),  # type: ignore[arg-type]
            format_currency(data["earnings"], currency),  # type: ignore[arg-type]
        )

    console.print(table)

    summary = Text()
    summary.append("Total: ", style="bold")
    summary.append(format_duration(total_seconds), style="bold green")
    summary.append("  ")
    summary.append(format_currency(total_earnings, "JPY"), style="bold magenta")
    summary.append(f"  ({len(sessions)} sessions)")
    console.print(Panel(summary, border_style="blue", expand=False))
