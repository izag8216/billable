from __future__ import annotations

from datetime import datetime
from typing import Optional

from .models import Project, Session
from .store import Store


def get_month_range(year: int, month: int) -> tuple[str, str]:
    from_date = f"{year}-{month:02d}-01T00:00:00"
    if month == 12:
        to_date = f"{year + 1}-01-01T00:00:00"
    else:
        to_date = f"{year}-{month + 1:02d}-01T00:00:00"
    return from_date, to_date


def get_week_range() -> tuple[str, str]:
    today = datetime.now()
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)
    return (
        start_of_week.replace(hour=0, minute=0, second=0).isoformat(),
        end_of_week.replace(hour=23, minute=59, second=59).isoformat(),
    )


from datetime import timedelta  # noqa: E402


def generate_report(
    store: Store,
    project: Optional[str] = None,
    month: Optional[str] = None,
    week: bool = False,
) -> tuple[list[Session], str]:
    if week:
        from_date, to_date = get_week_range()
        title = f"Weekly Report ({from_date[:10]} to {to_date[:10]})"
    elif month:
        parts = month.split("-")
        year, m = int(parts[0]), int(parts[1])
        from_date, to_date = get_month_range(year, m)
        title = f"Monthly Report ({year}-{m:02d})"
    else:
        now = datetime.now()
        from_date, to_date = get_month_range(now.year, now.month)
        title = f"Monthly Report ({now.year}-{now.month:02d})"

    sessions = store.get_sessions(project=project, from_date=from_date, to_date=to_date)
    return sessions, title


def get_project_map(store: Store) -> dict[str, Project]:
    projects = store.list_projects()
    return {p.name: p for p in projects}
