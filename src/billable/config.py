from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib  # type: ignore[no-redef]

try:
    import tomli_w
except ModuleNotFoundError:
    tomli_w = None  # type: ignore[assignment]

DEFAULT_CONFIG_DIR = Path.home() / ".billable"
DEFAULT_DB_PATH = DEFAULT_CONFIG_DIR / "billable.db"
DEFAULT_CONFIG_PATH = DEFAULT_CONFIG_DIR / "config.toml"

DEFAULT_CONFIG: dict[str, Any] = {
    "defaults": {
        "currency": "JPY",
        "rate": 0,
    },
    "database": {
        "path": str(DEFAULT_DB_PATH),
    },
}


def config_dir() -> Path:
    return DEFAULT_CONFIG_DIR


def ensure_config_dir() -> Path:
    DEFAULT_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    return DEFAULT_CONFIG_DIR


def load_config() -> dict[str, Any]:
    if not DEFAULT_CONFIG_PATH.exists():
        return dict(DEFAULT_CONFIG)
    with open(DEFAULT_CONFIG_PATH, "rb") as f:
        user_config = tomllib.load(f)
    merged = dict(DEFAULT_CONFIG)
    for key, value in user_config.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key].update(value)
        else:
            merged[key] = value
    return merged


def save_config(config: dict[str, Any]) -> None:
    if tomli_w is None:
        _save_config_fallback(config)
        return
    ensure_config_dir()
    with open(DEFAULT_CONFIG_PATH, "wb") as f:
        tomli_w.dump(config, f)


def _save_config_fallback(config: dict[str, Any]) -> None:
    ensure_config_dir()
    lines = ["# billable configuration\n"]
    for section, values in config.items():
        lines.append(f"[{section}]\n")
        if isinstance(values, dict):
            for k, v in values.items():
                if isinstance(v, str):
                    lines.append(f'{k} = "{v}"\n')
                elif isinstance(v, bool):
                    lines.append(f"{k} = {'true' if v else 'false'}\n")
                else:
                    lines.append(f"{k} = {v}\n")
        lines.append("\n")
    DEFAULT_CONFIG_PATH.write_text("".join(lines))


def get_db_path() -> Path:
    config = load_config()
    return Path(config["database"]["path"])
