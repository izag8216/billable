"""Tests for billable data store."""

from datetime import datetime

from billable.models import Project
from billable.store import Store


class TestProjectCRUD:
    def test_create_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        proj = store.create_project("web-app", 5000, "JPY")
        assert proj.name == "web-app"
        assert proj.rate == 5000
        assert proj.currency == "JPY"
        store.close()

    def test_get_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("api", 3000)
        proj = store.get_project("api")
        assert proj is not None
        assert proj.name == "api"
        store.close()

    def test_get_nonexistent_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        assert store.get_project("nope") is None
        store.close()

    def test_list_projects(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("a", 1000)
        store.create_project("b", 2000)
        projects = store.list_projects()
        assert len(projects) == 2
        names = {p.name for p in projects}
        assert names == {"a", "b"}
        store.close()

    def test_update_rate(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 1000)
        updated = store.update_rate("proj", 2000)
        assert updated is not None
        assert updated.rate == 2000
        store.close()

    def test_update_rate_nonexistent(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        result = store.update_rate("nope", 1000)
        assert result is None
        store.close()

    def test_upsert_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 1000)
        store.create_project("proj", 2000)
        proj = store.get_project("proj")
        assert proj.rate == 2000
        store.close()


class TestSessionCRUD:
    def test_start_session(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 5000)
        session = store.start_session("proj", 5000)
        assert session.id is not None
        assert session.project == "proj"
        assert session.is_running is True
        store.close()

    def test_stop_session(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 5000)
        store.start_session("proj", 5000)
        session = store.stop_running()
        assert session is not None
        assert session.is_running is False
        assert session.end_time is not None
        assert session.duration_seconds is not None
        assert session.duration_seconds >= 0
        store.close()

    def test_stop_no_running(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        result = store.stop_running()
        assert result is None
        store.close()

    def test_stop_calculates_earnings(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 3600)
        store.start_session("proj", 3600)
        session = store.stop_running()
        assert session is not None
        assert session.earnings is not None
        assert session.earnings >= 0
        store.close()

    def test_get_running(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 5000)
        assert store.get_running() is None
        store.start_session("proj", 5000)
        running = store.get_running()
        assert running is not None
        assert running.project == "proj"
        store.close()

    def test_start_stops_previous(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("a", 1000)
        store.create_project("b", 2000)
        store.start_session("a", 1000)
        store.start_session("b", 2000)
        running = store.get_running()
        assert running is not None
        assert running.project == "b"
        sessions = store.get_sessions()
        assert len(sessions) == 1
        assert sessions[0].project == "a"
        store.close()

    def test_get_sessions_filter_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("a", 1000)
        store.create_project("b", 2000)
        store.start_session("a", 1000)
        store.stop_running()
        store.start_session("b", 2000)
        store.stop_running()

        a_sessions = store.get_sessions(project="a")
        assert len(a_sessions) == 1
        assert a_sessions[0].project == "a"
        store.close()

    def test_get_sessions_filter_date(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 1000)
        store.start_session("proj", 1000)
        store.stop_running()

        now = datetime.now().isoformat()
        sessions = store.get_sessions(from_date=now)
        assert len(sessions) == 0

        sessions = store.get_sessions(to_date=now)
        assert len(sessions) == 1
        store.close()

    def test_get_all_sessions_includes_running(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 1000)
        store.start_session("proj", 1000)
        all_sessions = store.get_all_sessions()
        assert len(all_sessions) == 1
        assert all_sessions[0].is_running is True
        store.close()
