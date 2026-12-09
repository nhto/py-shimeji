"""Template speech-bubble nudges (no LLM) driven by desk/weather/outlook signals."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from config import get_ambient_phrase, get_ambient_speech_enabled
from settings.behavior import NUDGE_COOLDOWN_MS

if TYPE_CHECKING:
    from pet_window import PetWindow

POST_TYPING_IDLE_MS = 30_000
DESK_BREAK_IDLE_MS = 2 * 60_000


class ContextNudgeController:
    """Rate-limited ambient bubbles for focus and wellness hints."""

    def __init__(self) -> None:
        self._last_by_kind: dict[str, int] = {}
        self._typing_active = False
        self._last_burst_end_ms = 0

    def note_typing_burst(self, now_ms: int) -> None:
        self._typing_active = True

    def on_tick(
        self,
        *,
        now_ms: int,
        desk_idle_ms: int,
        actor: PetWindow | None,
        desk_long_idle_played: bool,
    ) -> None:
        if actor is None or not get_ambient_speech_enabled():
            self._sync_typing_idle(now_ms)
            return

        if self._typing_active and desk_idle_ms >= 400:
            self._typing_active = False
            self._last_burst_end_ms = now_ms

        self._maybe_post_typing_rest(now_ms, desk_idle_ms, actor)
        self._maybe_desk_break(now_ms, desk_idle_ms, actor, desk_long_idle_played)

    def maybe_weather_nudge(self, pet: PetWindow, phrase: str) -> None:
        if not get_ambient_speech_enabled():
            return
        if not self._cooldown_ready("weather", int(time.monotonic() * 1000)):
            return
        pet.show_speech_bubble(phrase)

    def maybe_meeting_nudge(self, pet: PetWindow, phrase: str) -> None:
        if not get_ambient_speech_enabled():
            return
        if not self._cooldown_ready("meeting", int(time.monotonic() * 1000)):
            return
        pet.show_speech_bubble(phrase)

    def _sync_typing_idle(self, now_ms: int) -> None:
        if self._typing_active and now_ms - self._last_burst_end_ms > 2_000:
            self._typing_active = False
            self._last_burst_end_ms = now_ms

    def _maybe_post_typing_rest(
        self,
        now_ms: int,
        desk_idle_ms: int,
        actor: PetWindow,
    ) -> None:
        if self._last_burst_end_ms <= 0:
            return
        if now_ms - self._last_burst_end_ms < POST_TYPING_IDLE_MS:
            return
        if desk_idle_ms < POST_TYPING_IDLE_MS:
            return
        phrase = get_ambient_phrase("nudge_rest")
        if phrase is None:
            return
        if not self._cooldown_ready("post_typing", now_ms):
            return
        actor.show_speech_bubble(phrase)
        self._last_burst_end_ms = 0

    def _maybe_desk_break(
        self,
        now_ms: int,
        desk_idle_ms: int,
        actor: PetWindow,
        desk_long_idle_played: bool,
    ) -> None:
        if desk_idle_ms < DESK_BREAK_IDLE_MS:
            return
        if desk_long_idle_played:
            return
        phrase = get_ambient_phrase("nudge_break")
        if phrase is None:
            return
        if not self._cooldown_ready("desk_break", now_ms):
            return
        actor.show_speech_bubble(phrase)

    def _cooldown_ready(self, kind: str, now_ms: int) -> bool:
        last = self._last_by_kind.get(kind, 0)
        if now_ms - last < NUDGE_COOLDOWN_MS:
            return False
        self._last_by_kind[kind] = now_ms
        return True