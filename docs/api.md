# API Reference

## Timer

Main interface for time tracking operations.

### `Timer(store=None)`

Create a timer instance. Optionally pass a custom `Store`.

### `Timer.start(project, rate=None, currency=None) -> Session`

Start a timer for a project. Creates the project if it doesn't exist. Stops any running session first.

### `Timer.stop(note=None) -> Session | None`

Stop the running timer. Returns the completed session or `None` if no timer was running.

### `Timer.switch(project, rate=None, currency=None) -> tuple[Session | None, Session]`

Stop current timer and start a new one. Returns `(stopped_session, new_session)`.

### `Timer.status() -> Session | None`

Get the currently running session, or `None`.

## Store

SQLite data layer.

### `Store(db_path=None)`

Create a store. Defaults to `~/.billable/billable.db`.

### `Store.create_project(name, rate, currency="JPY", color=None) -> Project`

### `Store.get_project(name) -> Project | None`

### `Store.list_projects() -> list[Project]`

### `Store.update_rate(name, rate) -> Project | None`

### `Store.start_session(project, rate, currency="JPY") -> Session`

### `Store.stop_running(note=None) -> Session | None`

### `Store.get_running() -> Session | None`

### `Store.get_sessions(project=None, from_date=None, to_date=None) -> list[Session]`

Returns completed (non-running) sessions.

### `Store.get_all_sessions(project=None, from_date=None, to_date=None) -> list[Session]`

Returns all sessions including running ones.

## Models

### `Project(name, rate, currency, color, created_at)`

Frozen dataclass.

### `Session(id, project, start_time, end_time, duration_seconds, note, earnings, is_running)`

Frozen dataclass with computed properties `start_dt`, `end_dt`, `elapsed_seconds`.

## Export

### `sessions_to_csv(sessions) -> str`

### `sessions_to_json(sessions) -> str`

## Display

### `format_duration(seconds) -> str`

### `format_currency(amount, currency) -> str`

### `show_status(session, project=None)`

### `show_sessions_table(sessions, title="Sessions")`

### `show_projects_table(projects)`

### `show_report(sessions, title, projects=None)`
