"""Tests for CLI commands."""

from click.testing import CliRunner

from billable.cli import cli


def _invoke(*args, **kwargs):
    runner = CliRunner()
    return runner.invoke(cli, *args, **kwargs)


class TestStartCommand:
    def test_start_basic(self):
        result = _invoke(["start", "--project", "test-proj", "--rate", "5000"])
        assert result.exit_code == 0
        assert "Timer started" in result.output

    def test_start_missing_project(self):
        result = _invoke(["start"])
        assert result.exit_code != 0


class TestStopCommand:
    def test_stop_no_timer(self):
        result = _invoke(["stop"])
        assert result.exit_code == 0
        assert "No running timer" in result.output

    def test_stop_running_timer(self):
        _invoke(["start", "--project", "test", "--rate", "5000"])
        result = _invoke(["stop"])
        assert result.exit_code == 0
        assert "Timer stopped" in result.output


class TestStatusCommand:
    def test_status_no_timer(self):
        result = _invoke(["status"])
        assert result.exit_code == 0
        assert "No active timer" in result.output

    def test_status_running(self):
        _invoke(["start", "--project", "test", "--rate", "5000"])
        result = _invoke(["status"])
        assert result.exit_code == 0
        assert "test" in result.output


class TestSwitchCommand:
    def test_switch(self):
        _invoke(["start", "--project", "a", "--rate", "3000"])
        result = _invoke(["switch", "--project", "b", "--rate", "5000"])
        assert result.exit_code == 0
        assert "Switched to b" in result.output


class TestVersionCommand:
    def test_version(self):
        result = _invoke(["--version"])
        assert result.exit_code == 0
        assert "billable" in result.output


class TestProjectCommands:
    def test_project_list_empty(self):
        result = _invoke(["project", "list"])
        assert result.exit_code == 0
        assert "No projects found" in result.output

    def test_project_set_rate(self):
        _invoke(["start", "--project", "test", "--rate", "3000"])
        result = _invoke(["project", "set-rate", "test", "5000"])
        assert result.exit_code == 0
        assert "5,000" in result.output


class TestReportCommand:
    def test_report_no_data(self):
        result = _invoke(["report", "--month", "2025-01"])
        assert result.exit_code == 0


class TestLogCommand:
    def test_log_empty(self):
        result = _invoke(["log"])
        assert result.exit_code == 0
        assert "No" in result.output


class TestExportCommand:
    def test_export_csv_no_data(self):
        result = _invoke(["export", "--from", "2025-01-01", "--to", "2025-01-31"])
        assert result.exit_code == 0
        assert "No sessions" in result.output
