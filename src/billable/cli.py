from __future__ import annotations

import sys
from datetime import datetime
from typing import Optional

import click
from rich.console import Console

from . import __version__
from .display import show_projects_table, show_report, show_sessions_table, show_status
from .export import sessions_to_csv, sessions_to_json
from .report import generate_report, get_project_map
from .store import Store
from .timer import Timer

console = Console()


@click.group()
@click.version_option(__version__, prog_name="billable")
def cli() -> None:
    """billable -- Time Tracker + Billing Calculator.

    Track project time with hourly rates and automatic billing.
    """
    pass


@cli.command()
@click.option("--project", "-p", required=True, help="Project name")
@click.option("--rate", "-r", type=float, default=None, help="Hourly rate")
@click.option("--currency", "-c", default=None, help="Currency code (JPY, USD, etc.)")
def start(project: str, rate: Optional[float], currency: Optional[str]) -> None:
    """Start a timer for a project."""
    timer = Timer()
    try:
        session = timer.start(project, rate, currency)
        proj = timer._store.get_project(project)
        show_status(session, proj)
        console.print(f"[green]Timer started for {project}[/]")
    finally:
        timer.close()


@cli.command()
@click.option("--note", "-n", default=None, help="Note for this session")
def stop(note: Optional[str]) -> None:
    """Stop the running timer."""
    timer = Timer()
    try:
        session = timer.stop(note=note)
        if not session:
            console.print("[yellow]No running timer found.[/]")
            return
        proj = timer._store.get_project(session.project)
        show_status(session, proj)
        console.print(f"[green]Timer stopped for {session.project}[/]")
    finally:
        timer.close()


@cli.command()
@click.option("--project", "-p", required=True, help="New project name")
@click.option("--rate", "-r", type=float, default=None, help="Hourly rate")
@click.option("--currency", "-c", default=None, help="Currency code")
def switch(project: str, rate: Optional[float], currency: Optional[str]) -> None:
    """Stop current timer and start a new one."""
    timer = Timer()
    try:
        stopped, started = timer.switch(project, rate, currency)
        if stopped:
            proj = timer._store.get_project(stopped.project)
            console.print(f"[yellow]Stopped: {stopped.project}[/]")
        proj = timer._store.get_project(project)
        show_status(started, proj)
        console.print(f"[green]Switched to {project}[/]")
    finally:
        timer.close()


@cli.command()
def status() -> None:
    """Show current running timer."""
    timer = Timer()
    try:
        session = timer.status()
        if not session:
            console.print("[yellow]No active timer running.[/]")
            return
        proj = timer._store.get_project(session.project)
        show_status(session, proj)
    finally:
        timer.close()


@cli.command()
@click.option("--week", "-w", is_flag=True, help="Show weekly report")
@click.option("--month", "-m", default=None, help="Month (YYYY-MM)")
@click.option("--project", "-p", default=None, help="Filter by project")
def report(week: bool, month: Optional[str], project: Optional[str]) -> None:
    """Show billing report."""
    store = Store()
    try:
        sessions, title = generate_report(store, project=project, month=month, week=week)
        project_map = get_project_map(store)
        show_report(sessions, title, project_map)
    finally:
        store.close()


@cli.command()
@click.option("--from", "from_date", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--to", "to_date", default=None, help="End date (YYYY-MM-DD)")
@click.option("--format", "fmt", type=click.Choice(["csv", "json"]), default="csv", help="Export format")
@click.option("--project", "-p", default=None, help="Filter by project")
def export(from_date: Optional[str], to_date: Optional[str], fmt: str, project: Optional[str]) -> None:
    """Export sessions to CSV or JSON."""
    store = Store()
    try:
        from_iso = f"{from_date}T00:00:00" if from_date else None
        to_iso = f"{to_date}T23:59:59" if to_date else None
        sessions = store.get_all_sessions(project=project, from_date=from_iso, to_date=to_iso)

        if not sessions:
            console.print("[yellow]No sessions found for the given range.[/]")
            return

        if fmt == "csv":
            output = sessions_to_csv(sessions)
        else:
            output = sessions_to_json(sessions)

        click.echo(output)
    finally:
        store.close()


@cli.command("log")
def show_log() -> None:
    """Show recent sessions."""
    store = Store()
    try:
        sessions = store.get_sessions()
        show_sessions_table(sessions[:20], title="Recent Sessions")
    finally:
        store.close()


@cli.group()
def project() -> None:
    """Manage projects."""
    pass


@project.command("list")
def project_list() -> None:
    """List all projects."""
    store = Store()
    try:
        projects = store.list_projects()
        show_projects_table(projects)
    finally:
        store.close()


@project.command("set-rate")
@click.argument("name")
@click.argument("rate", type=float)
def project_set_rate(name: str, rate: float) -> None:
    """Set hourly rate for a project."""
    store = Store()
    try:
        proj = store.update_rate(name, rate)
        if not proj:
            console.print(f"[red]Project '{name}' not found. Start it first with: billable start --project {name}[/]")
            return
        from .display import format_currency
        console.print(f"[green]Rate for {name} set to {format_currency(rate, proj.currency)}/h[/]")
    finally:
        store.close()


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
