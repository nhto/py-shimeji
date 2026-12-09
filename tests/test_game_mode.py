"""Tests for fullscreen game-mode geometry helper."""

from game_mode import ScreenRect, window_covers_monitor


def test_window_covers_monitor_when_matching() -> None:
    monitor = ScreenRect(0, 0, 1920, 1080)
    window = ScreenRect(0, 0, 1920, 1080)
    assert window_covers_monitor(window, monitor)


def test_window_covers_monitor_rejects_small_window() -> None:
    monitor = ScreenRect(0, 0, 1920, 1080)
    window = ScreenRect(100, 100, 900, 700)
    assert not window_covers_monitor(window, monitor)