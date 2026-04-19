"""Shared test fixtures."""

import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def _isolate_db(tmp_path, monkeypatch):
    config_dir = tmp_path / ".billable"
    config_dir.mkdir(parents=True, exist_ok=True)
    db_path = config_dir / "billable.db"
    config_path = config_dir / "config.toml"

    monkeypatch.setattr("billable.config.DEFAULT_CONFIG_DIR", config_dir)
    monkeypatch.setattr("billable.config.DEFAULT_DB_PATH", db_path)
    monkeypatch.setattr("billable.config.DEFAULT_CONFIG_PATH", config_path)

    monkeypatch.setenv("HOME", str(tmp_path))

    original_get_db = __import__("billable.config", fromlist=["get_db_path"]).get_db_path
    monkeypatch.setattr("billable.config.get_db_path", lambda: db_path)
    monkeypatch.setattr("billable.store.get_db_path", lambda: db_path)

    original_ensure = __import__("billable.config", fromlist=["ensure_config_dir"]).ensure_config_dir
    monkeypatch.setattr("billable.config.ensure_config_dir", lambda: config_dir)
    monkeypatch.setattr("billable.store.ensure_config_dir", lambda: config_dir)
