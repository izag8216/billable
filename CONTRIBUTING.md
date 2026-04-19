# Contributing to billable

Thank you for your interest! Here's how to get started.

## Development Setup

```bash
git clone https://github.com/izag8216/billable.git
cd billable
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest -v
pytest --cov=src --cov-report=term-missing
```

## Code Style

- Follow PEP 8
- Use type annotations on all function signatures
- Prefer immutable data structures (frozen dataclasses)
- Use `ruff` for linting

## Commit Convention

```
<type>: <description>

Types: feat, fix, refactor, docs, test, chore, perf, ci
```

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`feat/my-feature`)
3. Write/update tests
4. Ensure all tests pass (`pytest -v`)
5. Submit PR with description of changes

## Reporting Issues

- Use GitHub Issues
- Include Python version, OS, and steps to reproduce
- Attach relevant logs or screenshots
