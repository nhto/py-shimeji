"""Unit tests for desk-pet nap timing and typing bursts."""

from pet_life import (
    TYPING_BURST_MIN_KEYS,
    TYPING_BURST_MIN_SPAN_MS,
    TYPING_COOLDOWN_MS,
    count_new_keys,
    facing_for_cursor,
    idle_for_ms,
    is_late_night,
    is_typing_burst,
    nap_after_idle_ms,
    should_nap,
)


def test_late_night_window() -> None:
    assert is_late_night(23)
    assert is_late_night(0)
    assert is_late_night(4)
    assert not is_late_night(5)
    assert not is_late_night(22)


def test_nap_comes_sooner_at_night() -> None:
    assert nap_after_idle_ms(1) < nap_after_idle_ms(14)
    assert should_nap(enabled=True, idle_ms=nap_after_idle_ms(1), hour=1)
    assert not should_nap(enabled=True, idle_ms=nap_after_idle_ms(1), hour=14)
    assert not should_nap(enabled=False, idle_ms=nap_after_idle_ms(1) * 2, hour=1)


def test_idle_clock_never_goes_negative() -> None:
    assert idle_for_ms(1_000, 0) == 0
    assert idle_for_ms(5_000, 2_000) == 3_000
    assert idle_for_ms(1_000, 2_000) == 0


def test_typing_burst_needs_a_sustained_run() -> None:
    now = 100_000
    step = 280
    count = TYPING_BURST_MIN_KEYS
    start = now - (count - 1) * step
    keys = [start + index * step for index in range(count)]
    assert keys[-1] - keys[0] >= TYPING_BURST_MIN_SPAN_MS
    assert is_typing_burst(keys, now, 0)

    assert not is_typing_burst(keys[:3], now, 0)
    assert not is_typing_burst(keys, now, now - TYPING_COOLDOWN_MS + 1)

    clustered = [now - 200 + index for index in range(TYPING_BURST_MIN_KEYS)]
    assert not is_typing_burst(clustered, now, 0)


def test_count_new_keys_ignores_already_seen_times() -> None:
    count, newest = count_new_keys((10, 20, 30), 20)
    assert count == 1
    assert newest == 30
    count, newest = count_new_keys((10, 20), 30)
    assert count == 0
    assert newest == 30


def test_facing_keeps_direction_inside_the_dead_zone() -> None:
    assert facing_for_cursor(100, 120, -1) == -1
    assert facing_for_cursor(100, 200, -1) == 1
    assert facing_for_cursor(100, 10, 1) == -1
