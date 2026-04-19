"""Tests for export functionality."""

import json

from billable.export import sessions_to_csv, sessions_to_json
from billable.models import Session


def _make_session(**overrides):
    defaults = {
        "id": 1,
        "project": "test",
        "start_time": "2026-04-19T10:00:00",
        "end_time": "2026-04-19T11:00:00",
        "duration_seconds": 3600,
        "note": None,
        "earnings": 5000.0,
        "is_running": False,
    }
    defaults.update(overrides)
    return Session(**defaults)


class TestCsvExport:
    def test_basic_export(self):
        sessions = [_make_session()]
        csv_output = sessions_to_csv(sessions)
        assert "project" in csv_output
        assert "test" in csv_output
        assert "3600" in csv_output

    def test_multiple_sessions(self):
        sessions = [
            _make_session(id=1, project="a"),
            _make_session(id=2, project="b"),
        ]
        csv_output = sessions_to_csv(sessions)
        lines = csv_output.strip().split("\n")
        assert len(lines) == 3  # header + 2 data rows

    def test_empty_sessions(self):
        csv_output = sessions_to_csv([])
        lines = csv_output.strip().split("\n")
        assert len(lines) == 1  # header only


class TestJsonExport:
    def test_basic_export(self):
        sessions = [_make_session()]
        json_output = sessions_to_json(sessions)
        data = json.loads(json_output)
        assert len(data) == 1
        assert data[0]["project"] == "test"

    def test_multiple_sessions(self):
        sessions = [
            _make_session(id=1, project="a"),
            _make_session(id=2, project="b"),
        ]
        data = json.loads(sessions_to_json(sessions))
        assert len(data) == 2

    def test_empty_sessions(self):
        data = json.loads(sessions_to_json([]))
        assert data == []

    def test_unicode_in_note(self):
        sessions = [_make_session(note="\u30c6\u30b9\u30c8")]
        data = json.loads(sessions_to_json(sessions))
        assert data[0]["note"] == "\u30c6\u30b9\u30c8"
