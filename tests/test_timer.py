"""Tests for billable timer engine."""

from datetime import datetime, timedelta

from billable.models import Session
from billable.store import Store
from billable.timer import Timer


class TestTimerStart:
    def test_start_creates_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        session = timer.start("test-project", rate=5000)
        assert session.project == "test-project"
        assert session.is_running is True
        assert session.id is not None
        proj = store.get_project("test-project")
        assert proj is not None
        assert proj.rate == 5000
        timer.close()

    def test_start_stops_previous(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        timer.start("proj-a", rate=3000)
        timer.start("proj-b", rate=5000)
        running = store.get_running()
        assert running is not None
        assert running.project == "proj-b"
        sessions = store.get_sessions()
        assert len(sessions) == 1
        assert sessions[0].project == "proj-a"
        timer.close()

    def test_start_uses_existing_project_rate(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("existing", rate=8000)
        timer = Timer(store=store)
        session = timer.start("existing")
        assert session.is_running is True
        timer.close()


class TestTimerStop:
    def test_stop_returns_session(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        timer.start("proj", rate=5000)
        session = timer.stop()
        assert session is not None
        assert session.is_running is False
        assert session.end_time is not None
        assert session.duration_seconds is not None
        assert session.duration_seconds >= 0
        timer.close()

    def test_stop_with_note(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        timer.start("proj", rate=5000)
        session = timer.stop(note="finished feature X")
        assert session.note == "finished feature X"
        timer.close()

    def test_stop_no_running(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        result = timer.stop()
        assert result is None
        timer.close()


class TestTimerSwitch:
    def test_switch_stops_and_starts(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        timer.start("proj-a", rate=3000)
        stopped, started = timer.switch("proj-b", rate=5000)
        assert stopped is not None
        assert stopped.project == "proj-a"
        assert started.project == "proj-b"
        assert started.is_running is True
        timer.close()

    def test_switch_no_running(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        stopped, started = timer.switch("proj-new", rate=4000)
        assert stopped is None
        assert started.project == "proj-new"
        timer.close()


class TestTimerStatus:
    def test_status_running(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        timer.start("proj", rate=5000)
        session = timer.status()
        assert session is not None
        assert session.is_running is True
        timer.close()

    def test_status_idle(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        timer = Timer(store=store)
        session = timer.status()
        assert session is None
        timer.close()
