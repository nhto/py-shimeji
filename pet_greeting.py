"""Lightweight multi-pet greetings after roster or sprite changes."""

from __future__ import annotations

import random
import time
from typing import TYPE_CHECKING

from config import get_ambient_phrase, get_ambient_speech_enabled

if TYPE_CHECKING:
    from pet_window import PetWindow

_GREETING_COOLDOWN_MS = 45_000
_peer_pair_cooldown_ms = 60_000
_last_roster_greeting_ms = 0
_peer_last_ms: dict[tuple[int, int], int] = {}


def trigger_roster_greeting(pets: list[PetWindow], *, reason: str) -> None:
    """Show a short hello bubble on visible pets (sprite reload, pet count change)."""
    global _last_roster_greeting_ms
    if not get_ambient_speech_enabled() or not pets:
        return
    now_ms = int(time.monotonic() * 1000)
    if now_ms - _last_roster_greeting_ms < _GREETING_COOLDOWN_MS:
        return
    phrase = get_ambient_phrase("greeting")
    if phrase is None:
        return
    visible = [pet for pet in pets if pet.isVisible() and pet.has_sprites]
    if not visible:
        return
    for pet in visible:
        pet.show_speech_bubble(phrase)
    _last_roster_greeting_ms = now_ms


def maybe_peer_greeting(left: PetWindow, right: PetWindow) -> None:
    """Rare paired bubble when two pets are close on the same ledge."""
    if not get_ambient_speech_enabled():
        return
    if random.random() > 0.08:
        return
    pair = tuple(sorted((left.pet_index, right.pet_index)))
    now_ms = int(time.monotonic() * 1000)
    last = _peer_last_ms.get(pair, 0)
    if now_ms - last < _peer_pair_cooldown_ms:
        return
    phrase = get_ambient_phrase("greeting")
    if phrase is None:
        return
    left.try_ambient_speech("greeting")
    right.try_ambient_speech("greeting")
    _peer_last_ms[pair] = now_ms