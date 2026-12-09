"""Tiered idle ecology timing (short / long desk idle) — pure logic, no Qt."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Literal, Sequence

ShortIdleKind = Literal["drink", "stretch", "stretch_long", "phone"]
LongIdleKind = Literal["stretch_long", "phone"]

SHORT_IDLE_MIN_MS = 25_000
SHORT_IDLE_MAX_MS = 45_000
SHORT_IDLE_TRIGGER_CHANCE = 0.35
SHORT_IDLE_COOLDOWN_MS = 3 * 60_000

LONG_DESK_IDLE_MS = 2 * 60_000

_SHORT_IDLE_WEIGHTS: tuple[tuple[ShortIdleKind, int], ...] = (
    ("drink", 2),
    ("stretch", 2),
    ("stretch_long", 1),
)


def random_short_idle_threshold_ms(rng: random.Random | None = None) -> int:
    """Ms of calm pet idle before a short-idle roll may fire."""
    source = rng or random
    return source.randint(SHORT_IDLE_MIN_MS, SHORT_IDLE_MAX_MS)


def pick_short_idle_kind(rng: random.Random | None = None) -> ShortIdleKind:
    """Weighted random short-idle performance kind."""
    source = rng or random
    kinds = list(_SHORT_IDLE_WEIGHTS)
    total = sum(weight for _kind, weight in kinds)
    roll = source.uniform(0, total)
    acc = 0.0
    for kind, weight in kinds:
        acc += weight
        if roll <= acc:
            return kind
    return kinds[-1][0]


def should_roll_short_idle(rng: random.Random | None = None) -> bool:
    source = rng or random
    return source.random() < SHORT_IDLE_TRIGGER_CHANCE


def short_idle_ready(
    *,
    calm_ms: int,
    threshold_ms: int,
    cooldown_until_ms: int,
    now_ms: int,
) -> bool:
    if now_ms < cooldown_until_ms:
        return False
    return calm_ms >= threshold_ms


def long_idle_ready(*, desk_idle_ms: int, nap_imminent: bool) -> bool:
    """Desk has been quiet long enough for a long-idle performance (not nap)."""
    if nap_imminent:
        return False
    return desk_idle_ms >= LONG_DESK_IDLE_MS


def pick_long_idle_kind(*, last_kind: LongIdleKind | None, rng: random.Random | None = None) -> LongIdleKind:
    """Rotate between long-idle kinds."""
    source = rng or random
    options: tuple[LongIdleKind, ...] = ("stretch_long", "phone")
    if last_kind is None:
        return source.choice(options)
    for kind in options:
        if kind != last_kind:
            return kind
    return options[0]


@dataclass(frozen=True)
class EcologyActionNames:
    """Shimeji action name candidates for a performance kind."""

    kind: str
    action_names: tuple[str, ...]


ECOLOGY_ACTION_CANDIDATES: dict[str, EcologyActionNames] = {
    "drink": EcologyActionNames(
        "drink",
        ("EatHoney", "Drink", "SitAndEat"),
    ),
    "stretch": EcologyActionNames(
        "stretch",
        ("SitAndReach", "SitAndLookUp", "Sprawl"),
    ),
    "stretch_long": EcologyActionNames(
        "stretch_long",
        (
            "SitWhileDanglingLegs",
            "SitAndDangleLegs",
            "Sprawl",
            "Sleep",
        ),
    ),
    "phone": EcologyActionNames(
        "phone",
        ("SitAndLookAtMouse", "SitWithLegsDown", "Sit"),
    ),
}


def action_names_for_kind(kind: str) -> Sequence[str]:
    entry = ECOLOGY_ACTION_CANDIDATES.get(kind)
    if entry is None:
        return ()
    return entry.action_names