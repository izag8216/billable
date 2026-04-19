from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config import ensure_config_dir, get_db_path
from .models import Project, Session

_CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS projects (
    name TEXT PRIMARY KEY,
    rate REAL NOT NULL DEFAULT 0,
    currency TEXT NOT NULL DEFAULT 'JPY',
    color TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project TEXT NOT NULL REFERENCES projects(name),
    start_time TEXT NOT NULL,
    end_time TEXT,
    duration_seconds INTEGER,
    note TEXT,
    earnings REAL,
    is_running INTEGER NOT NULL DEFAULT 0
);
"""


class Store:
    def __init__(self, db_path: Optional[Path] = None) -> None:
        self._db_path = db_path or get_db_path()
        ensure_config_dir()
        self._conn = sqlite3.connect(str(self._db_path))
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.executescript(_CREATE_TABLES)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    # -- Projects --

    def create_project(self, name: str, rate: float, currency: str = "JPY", color: Optional[str] = None) -> Project:
        now = datetime.now().isoformat()
        self._conn.execute(
            "INSERT OR REPLACE INTO projects (name, rate, currency, color, created_at) VALUES (?, ?, ?, ?, ?)",
            (name, rate, currency, color, now),
        )
        self._conn.commit()
        return Project(name=name, rate=rate, currency=currency, color=color, created_at=now)

    @staticmethod
    def _row_to_project(row: sqlite3.Row) -> Project:
        d = dict(row)
        return Project(**d)

    @staticmethod
    def _row_to_session(row: sqlite3.Row) -> Session:
        d = dict(row)
        d["is_running"] = bool(d["is_running"])
        return Session(**d)

    def get_project(self, name: str) -> Optional[Project]:
        row = self._conn.execute("SELECT * FROM projects WHERE name = ?", (name,)).fetchone()
        if not row:
            return None
        return self._row_to_project(row)

    def list_projects(self) -> list[Project]:
        rows = self._conn.execute("SELECT * FROM projects ORDER BY created_at").fetchall()
        return [self._row_to_project(r) for r in rows]

    def update_rate(self, name: str, rate: float) -> Optional[Project]:
        self._conn.execute("UPDATE projects SET rate = ? WHERE name = ?", (rate, name))
        self._conn.commit()
        return self.get_project(name)

    # -- Sessions --

    def start_session(self, project: str, rate: float, currency: str = "JPY") -> Session:
        self.stop_running()
        now = datetime.now().isoformat()
        cursor = self._conn.execute(
            "INSERT INTO sessions (project, start_time, is_running) VALUES (?, ?, 1)",
            (project, now),
        )
        self._conn.commit()
        return Session(
            id=cursor.lastrowid,
            project=project,
            start_time=now,
            is_running=True,
        )

    def stop_running(self, note: Optional[str] = None) -> Optional[Session]:
        row = self._conn.execute("SELECT * FROM sessions WHERE is_running = 1").fetchone()
        if not row:
            return None
        now = datetime.now()
        start = datetime.fromisoformat(row["start_time"])
        duration = int((now - start).total_seconds())
        project = self.get_project(row["project"])
        rate = project.rate if project else 0
        earnings = (duration / 3600) * rate
        self._conn.execute(
            """UPDATE sessions SET end_time = ?, duration_seconds = ?,
               earnings = ?, is_running = 0, note = COALESCE(?, note) WHERE id = ?""",
            (now.isoformat(), duration, earnings, note, row["id"]),
        )
        self._conn.commit()
        return Session(
            id=row["id"],
            project=row["project"],
            start_time=row["start_time"],
            end_time=now.isoformat(),
            duration_seconds=duration,
            note=note or row["note"],
            earnings=earnings,
            is_running=False,
        )

    def get_running(self) -> Optional[Session]:
        row = self._conn.execute("SELECT * FROM sessions WHERE is_running = 1").fetchone()
        if not row:
            return None
        return self._row_to_session(row)

    def get_sessions(
        self,
        project: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
    ) -> list[Session]:
        query = "SELECT * FROM sessions WHERE is_running = 0"
        params: list[object] = []
        if project:
            query += " AND project = ?"
            params.append(project)
        if from_date:
            query += " AND start_time >= ?"
            params.append(from_date)
        if to_date:
            query += " AND start_time <= ?"
            params.append(to_date)
        query += " ORDER BY start_time DESC"
        rows = self._conn.execute(query, params).fetchall()
        return [self._row_to_session(r) for r in rows]

    def get_all_sessions(
        self,
        project: Optional[str] = None,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
    ) -> list[Session]:
        query = "SELECT * FROM sessions WHERE 1=1"
        params: list[object] = []
        if project:
            query += " AND project = ?"
            params.append(project)
        if from_date:
            query += " AND start_time >= ?"
            params.append(from_date)
        if to_date:
            query += " AND start_time <= ?"
            params.append(to_date)
        query += " ORDER BY start_time DESC"
        rows = self._conn.execute(query, params).fetchall()
        return [self._row_to_session(r) for r in rows]
