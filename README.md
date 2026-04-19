<p align="center">
  <img src="docs/header.svg" alt="billable - Time Tracker + Billing Calculator" width="800">
</p>

<p align="center">
  <strong>Project-based time tracker with hourly rates and automatic billing for freelancers and solopreneurs</strong>
</p>

<p align="center">
  <strong>English</strong> | <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="https://github.com/izag8216/billable"><img src="https://img.shields.io/badge/GitHub-izag8216%2Fbillable-181717?style=flat-square&logo=github" alt="GitHub"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT License">
  <img src="https://img.shields.io/badge/tests-62%20passing-brightgreen?style=flat-square" alt="Tests">
</p>

---

## Why billable?

Freelancers and solopreneurs juggle multiple projects with different hourly rates. Watson tracks time but explicitly avoids billing. timetrace and trackie also lack billing. **billable** fills this gap: one CLI to track time AND calculate earnings, with zero cloud dependency.

## Features

- Project-based timer with configurable hourly rates
- Multi-currency support (JPY, USD, EUR, and more)
- Auto-stop when switching projects
- Weekly and monthly billing reports with rich formatting
- CSV and JSON export for accounting integration
- All data stored locally in SQLite -- no cloud, no sign-up

## Installation

```bash
# pip
pip install billable

# pipx (recommended for CLI tools)
pipx install billable

# from source
git clone https://github.com/izag8216/billable.git
cd billable && pip install -e .
```

## Quick Start

```bash
# Start tracking
billable start --project wiki --rate 5000

# Check current session
billable status

# Switch to another project (auto-stops current)
billable switch --project game-dev --rate 3000

# Stop timer
billable stop --note "finished API integration"

# View monthly report
billable report --month 2026-04

# Export to CSV
billable export --from 2026-04-01 --to 2026-04-30 --format csv > april.csv
```

## Commands

| Command | Description |
|---------|-------------|
| `billable start -p <name> -r <rate>` | Start timer for a project |
| `billable stop [-n note]` | Stop running timer |
| `billable switch -p <name> -r <rate>` | Stop current, start new |
| `billable status` | Show running session info |
| `billable report [-m YYYY-MM \| --week]` | Billing report |
| `billable export [--from --to --format]` | Export sessions |
| `billable log` | Show recent sessions |
| `billable project list` | List all projects |
| `billable project set-rate <name> <rate>` | Update project rate |

## Report Example

```
            Monthly Report (2026-04)
┏━━━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Project    ┃ Sessions ┃ Time      ┃ Earnings   ┃
┡━━━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ wiki       │ 12       │ 18h 30m   │ ¥92,500    │
│ game-dev   │ 8        │ 14h 15m   │ ¥42,750    │
│ consulting │ 3        │ 6h 0m     │ ¥60,000    │
└────────────┴──────────┴───────────┴────────────┘

  Total: 38h 45m  ¥195,250  (23 sessions)
```

## Configuration

Config stored at `~/.billable/config.toml`:

```toml
[defaults]
currency = "JPY"
rate = 0

[database]
path = "~/.billable/billable.db"
```

## Development

```bash
git clone https://github.com/izag8216/billable.git
cd billable
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -v
```

## License

MIT License - see [LICENSE](LICENSE) for details.

---

<p align="center">
  <sub>Built with <a href="https://github.com/izag8216">yusaku</a> OSS pipeline</sub>
</p>
