"""Tests for dashboard log viewer line-count clamping."""

from hermes_cli.web_server import _clamp_log_view_lines


class TestClampLogViewLines:
    def test_invalid_value_uses_default(self):
        assert _clamp_log_view_lines("bad") == 100

    def test_zero_clamped_to_one(self):
        assert _clamp_log_view_lines(0) == 1

    def test_negative_clamped_to_one(self):
        assert _clamp_log_view_lines(-1) == 1

    def test_excessive_lines_capped(self):
        assert _clamp_log_view_lines(9999) == 500

    def test_valid_value_unchanged(self):
        assert _clamp_log_view_lines(50) == 50
