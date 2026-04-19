"""Tests for report generation."""

from billable.report import generate_report, get_month_range, get_project_map
from billable.store import Store


class TestReportGeneration:
    def test_month_range(self):
        from_date, to_date = get_month_range(2026, 4)
        assert from_date == "2026-04-01T00:00:00"
        assert to_date == "2026-05-01T00:00:00"

    def test_month_range_december(self):
        from_date, to_date = get_month_range(2026, 12)
        assert from_date == "2026-12-01T00:00:00"
        assert to_date == "2027-01-01T00:00:00"

    def test_generate_report_current_month(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("proj", 5000)
        store.start_session("proj", 5000)
        store.stop_running()

        sessions, title = generate_report(store)
        assert len(sessions) == 1
        assert "Monthly Report" in title
        store.close()

    def test_generate_report_filter_project(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("a", 1000)
        store.create_project("b", 2000)
        store.start_session("a", 1000)
        store.stop_running()
        store.start_session("b", 2000)
        store.stop_running()

        sessions, _ = generate_report(store, project="a")
        assert len(sessions) == 1
        assert sessions[0].project == "a"
        store.close()

    def test_generate_report_specific_month(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        sessions, title = generate_report(store, month="2025-01")
        assert len(sessions) == 0
        assert "2025-01" in title
        store.close()

    def test_get_project_map(self, tmp_path):
        store = Store(db_path=tmp_path / "test.db")
        store.create_project("a", 1000)
        store.create_project("b", 2000)
        project_map = get_project_map(store)
        assert "a" in project_map
        assert "b" in project_map
        assert project_map["a"].rate == 1000
        store.close()
