"""Tests for display formatting."""

from billable.display import format_currency, format_duration
from billable.models import Project, Session


class TestFormatDuration:
    def test_seconds_only(self):
        assert format_duration(45) == "45s"

    def test_minutes_and_seconds(self):
        assert format_duration(125) == "2m 5s"

    def test_hours_minutes_seconds(self):
        assert format_duration(3665) == "1h 1m 5s"

    def test_zero(self):
        assert format_duration(0) == "0s"

    def test_exact_hour(self):
        assert format_duration(3600) == "1h 0m 0s"


class TestFormatCurrency:
    def test_jpy(self):
        assert format_currency(5000, "JPY") == "\u00a55,000"

    def test_usd(self):
        assert format_currency(50.5, "USD") == "$50.50"

    def test_eur(self):
        assert format_currency(100, "EUR") == "\u20ac100.00"

    def test_unknown_currency(self):
        assert format_currency(100, "BTC") == "BTC100.00"

    def test_jpy_no_decimals(self):
        assert format_currency(1234.56, "JPY") == "\u00a51,235"
