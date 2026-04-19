# billable -- Time Tracker + Billing Calculator

## Product Requirements Document v0.1.0

### Overview

Project-based time tracker with hourly rate management and automatic billing calculations for solopreneurs and freelancers. Stores data locally in SQLite. Zero cloud dependency.

### Problem

Solopreneurs juggling multiple projects need per-project time tracking with hourly rates and billable calculation. Watson (2.5k stars) tracks time but explicitly avoids billing. timetrace (788 stars) and trackie (50 stars) also lack billing features.

### Target Users

- Freelance developers / designers / consultants
- Solopreneurs managing multiple client projects
- Small teams needing simple time+billing without SaaS overhead

### Core Features

1. **Project-based Timer** - Start/stop/switch timers per project with configurable hourly rates
2. **Rate Management** - Set and update per-project rates in JPY/USD/etc.
3. **Session Tracking** - SQLite-backed persistent sessions that survive restarts
4. **Status Display** - Rich-formatted current session info with running duration
5. **Reports** - Weekly/monthly billing summaries with earnings breakdown
6. **Export** - CSV/JSON export for accounting integration

### CLI Commands

```
billable start --project <name> [--rate <amount>] [--currency <code>]
billable stop [--note <text>]
billable switch --project <name> [--rate <amount>]
billable status
billable report [--week | --month <YYYY-MM>] [--project <name>]
billable export [--from <date>] [--to <date>] [--format csv|json]
billable project list
billable project set-rate <name> <amount>
billable log
```

### Architecture

```
src/billable/
  __init__.py
  cli.py          # Click CLI entry point
  timer.py        # Timer state machine (running/paused/stopped)
  store.py        # SQLite data layer (sessions, projects)
  report.py       # Report generation engine
  export.py       # CSV/JSON export
  display.py      # Rich formatting helpers
  config.py       # Config file management (~/.billable/config.toml)
  models.py       # Data classes (Project, Session, TimeEntry)
tests/
  test_timer.py
  test_store.py
  test_report.py
  test_export.py
  test_cli.py
  test_display.py
```

### Tech Stack

| Component | Choice | Rationale |
|-----------|--------|-----------|
| CLI framework | click | De facto Python CLI standard, decorator-based |
| Output formatting | rich | Beautiful terminal output, tables, progress bars |
| Database | sqlite3 (stdlib) | Zero-config local storage, no server needed |
| Config | TOML (tomllib/tomli) | Python 3.11+ stdlib, fallback tomli |
| Date handling | datetime (stdlib) | No heavy dependencies |
| Testing | pytest | Standard Python testing |
| Packaging | pyproject.toml (setuptools) | Modern Python packaging |

### Data Model

```sql
CREATE TABLE projects (
  name TEXT PRIMARY KEY,
  rate REAL NOT NULL DEFAULT 0,
  currency TEXT NOT NULL DEFAULT 'JPY',
  color TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE sessions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project TEXT NOT NULL REFERENCES projects(name),
  start_time TEXT NOT NULL,
  end_time TEXT,
  duration_seconds INTEGER,
  note TEXT,
  earnings REAL,
  is_running INTEGER NOT NULL DEFAULT 0
);
```

### Milestones

**M1: Core Data Layer** - models.py, store.py, config.py
**M2: Timer Engine** - timer.py with start/stop/switch/state
**M3: CLI Commands** - cli.py with all commands wired up
**M4: Reports & Display** - report.py, display.py with rich formatting
**M5: Export & Polish** - export.py, final README, CI, packaging

### Out of Scope (v0.1.0)

- Multi-user / team features
- Cloud sync
- Invoice generation (separate tool)
- Tax calculation
- Web/API interface
- Mobile app

### Testing Strategy

- Unit tests for all public functions (pytest)
- Integration tests for CLI commands (CliRunner)
- Target: 80%+ coverage
- Edge cases: concurrent sessions, timezone handling, zero-rate projects

### License

MIT
