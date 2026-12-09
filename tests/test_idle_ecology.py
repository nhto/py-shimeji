"""Unit tests for tiered idle ecology timing."""

import random

from pet_idle_ecology import (
    LONG_DESK_IDLE_MS,
    long_idle_ready,
    pick_long_idle_kind,
    pick_short_idle_kind,
    random_short_idle_threshold_ms,
    short_idle_ready,
)
from config import desk_reactions_enabled


def test_short_idle_threshold_range() -> None:
    rng = random.Random(0)
    for _ in range(20):
        value = random_short_idle_threshold_ms(rng)
        assert 25_000 <= value <= 45_000


def test_short_idle_ready_respects_cooldown() -> None:
    now = 50_000
    assert not short_idle_ready(
        calm_ms=30_000,
        threshold_ms=25_000,
        cooldown_until_ms=now + 1_000,
        now_ms=now,
    )
    assert short_idle_ready(
        calm_ms=30_000,
        threshold_ms=25_000,
        cooldown_until_ms=now,
        now_ms=now,
    )


def test_long_idle_requires_two_minute_desk() -> None:
    assert not long_idle_ready(desk_idle_ms=LONG_DESK_IDLE_MS - 1, nap_imminent=False)
    assert long_idle_ready(desk_idle_ms=LONG_DESK_IDLE_MS, nap_imminent=False)
    assert not long_idle_ready(desk_idle_ms=LONG_DESK_IDLE_MS, nap_imminent=True)


def test_long_idle_kind_rotates() -> None:
    rng = random.Random(1)
    first = pick_long_idle_kind(last_kind=None, rng=rng)
    second = pick_long_idle_kind(last_kind=first, rng=rng)
    assert second != first


def test_pick_short_idle_kind_is_stable() -> None:
    rng = random.Random(2)
    kind = pick_short_idle_kind(rng)
    assert kind in {"drink", "stretch", "stretch_long"}


def test_desk_reactions_enabled_requires_both_flags(monkeypatch) -> None:
    monkeypatch.setattr(
        "settings.behavior.load_app_settings",
        lambda: {
            "behavior": {
                "typing_react_enabled": True,
                "desk_input_react_enabled": True,
            }
        },
    )
    assert desk_reactions_enabled()

    monkeypatch.setattr(
        "settings.behavior.load_app_settings",
        lambda: {
            "behavior": {
                "typing_react_enabled": True,
                "desk_input_react_enabled": False,
            }
        },
    )
    assert not desk_reactions_enabled()