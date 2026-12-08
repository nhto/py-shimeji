"""Idle naps and fast-typing reactions for desktop pets.

Inspired by desk-pet life cycles: a pet dozes when the computer sits unused
(sooner late at night) and huffs when typing stays quick for a few seconds.
Key identities are never stored — only event times.
"""

from __future__ import annotations

TYPING_BURST_WINDOW_MS = 3_000
TYPING_BURST_MIN_KEYS = 10
TYPING_BURST_MAX_GAP_MS = 700
TYPING_BURST_MIN_SPAN_MS = 2_500
TYPING_COOLDOWN_MS = 25_000

NAP_IDLE_MS = 8 * 60 * 1000
NAP_NIGHT_IDLE_MS = 2 * 60 * 1000
NIGHT_START_HOUR = 23
NIGHT_END_HOUR = 5

ACTIVITY_WAKE_MS = 800
LOOK_DEAD_ZONE_PX = 48


def is_late_night(hour: int) -> bool:
    """Return whether *hour* falls in the 23:00–05:00 doze window."""
    return hour >= NIGHT_START_HOUR or hour < NIGHT_END_HOUR


def nap_after_idle_ms(hour: int) -> int:
    """Idle time required before a pet should doze."""
    if is_late_night(hour):
        return NAP_NIGHT_IDLE_MS
    return NAP_IDLE_MS


def idle_for_ms(now_ms: int, last_input_ms: int) -> int:
    """Milliseconds since the last pointer or keyboard activity."""
    if last_input_ms <= 0:
        return 0
    return max(0, now_ms - last_input_ms)


def should_nap(*, enabled: bool, idle_ms: int, hour: int) -> bool:
    """Return whether pets should be dozing for this idle stretch."""
    if not enabled:
        return False
    return idle_ms >= nap_after_idle_ms(hour)


def is_typing_burst(
    key_times_ms: tuple[int, ...] | list[int],
    now_ms: int,
    last_burst_ms: int,
) -> bool:
    """Return whether recent key-down times look like a sustained fast burst.

    *key_times_ms* holds timestamps only. The keys themselves are not inspected.
    """
    if last_burst_ms > 0 and now_ms - last_burst_ms < TYPING_COOLDOWN_MS:
        return False

    recent = sorted(
        timestamp
        for timestamp in key_times_ms
        if 0 <= now_ms - timestamp <= TYPING_BURST_WINDOW_MS
    )
    if len(recent) < TYPING_BURST_MIN_KEYS:
        return False
    if recent[-1] - recent[0] < TYPING_BURST_MIN_SPAN_MS:
        return False
    return all(
        later - earlier <= TYPING_BURST_MAX_GAP_MS
        for earlier, later in zip(recent, recent[1:])
    )


def count_new_keys(key_times_ms: tuple[int, ...] | list[int], seen_ms: int) -> tuple[int, int]:
    """Return how many key-down times are newer than *seen_ms*, and the newest time."""
    fresh = [timestamp for timestamp in key_times_ms if timestamp > seen_ms]
    if not fresh:
        return 0, seen_ms
    return len(fresh), max(fresh)


def facing_for_cursor(
    pet_center_x: int,
    cursor_x: int,
    current_direction: int,
    *,
    dead_zone_px: int = LOOK_DEAD_ZONE_PX,
) -> int:
    """Face the cursor, keeping the current facing when the cursor is nearly above the pet."""
    delta = cursor_x - pet_center_x
    if abs(delta) <= dead_zone_px:
        return current_direction
    return 1 if delta > 0 else -1
