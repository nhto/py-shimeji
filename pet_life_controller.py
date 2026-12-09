"""Drive nap and live desk reactions from the activity clock."""

from __future__ import annotations

import logging
import random
import time
from datetime import datetime

from PyQt6.QtCore import QObject, QPoint, QTimer
from PyQt6.QtGui import QCursor

from desk_activity import DeskActivity
from context_nudges import ContextNudgeController
from ecology_manifest import get_ecology_manifest, pick_long_idle, pick_short_idle
from pet_idle_ecology import (
    LONG_DESK_IDLE_MS,
    long_idle_ready,
    should_roll_short_idle,
    short_idle_ready,
)
from pet_life import (
    ACTIVITY_WAKE_MS,
    count_new_keys,
    idle_for_ms,
    is_typing_burst,
    nap_after_idle_ms,
    should_nap,
)
from pet_window import PetWindow
from settings.behavior import (
    desk_reactions_enabled,
    get_long_idle_enabled,
    get_nap_enabled,
    get_short_idle_enabled,
    get_typing_react_enabled,
)

logger = logging.getLogger(__name__)


class PetLifeController(QObject):
    """Wake, doze, and mirror keyboard and mouse activity on the nearest pet."""

    def __init__(self, pets: list[PetWindow], parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._pets = pets
        self._activity = DeskActivity()
        self._napping = False
        self._last_burst_ms = 0
        self._seen_key_ms = 0
        self._seen_clicks = 0
        self._seen_wheels = 0
        self._mouse_gesturing = False
        self._last_cursor = QCursor.pos()
        self._desk_long_idle_played = False
        self._last_long_idle_kind: str | None = None
        self._nudges = ContextNudgeController()
        self._timer = QTimer(self)
        self._timer.setInterval(200)
        self._timer.timeout.connect(self._tick)

    def start(self) -> None:
        try:
            self._activity.start()
        except Exception:
            logger.exception("desk activity monitor failed to start")
        snapshot = self._activity.snapshot()
        self._seen_clicks = snapshot.click_count
        self._seen_wheels = snapshot.wheel_count
        _, self._seen_key_ms = count_new_keys(snapshot.key_times_ms, 0)
        self._timer.start()

    def shutdown(self) -> None:
        self._timer.stop()
        self._activity.stop()

    def _tick(self) -> None:
        cursor = QCursor.pos()
        cursor_moved = cursor != self._last_cursor
        if cursor_moved:
            self._activity.note_input()

        now_ms = int(time.monotonic() * 1000)
        snapshot = self._activity.snapshot()
        idle_ms = idle_for_ms(now_ms, snapshot.last_input_ms)
        hour = datetime.now().hour

        if idle_ms < ACTIVITY_WAKE_MS:
            self._desk_long_idle_played = False

        if idle_ms < ACTIVITY_WAKE_MS and self._napping:
            self._wake_all()

        if should_nap(enabled=get_nap_enabled(), idle_ms=idle_ms, hour=hour):
            asleep = False
            for pet in self._pets:
                if pet.begin_nap():
                    asleep = True
            self._napping = asleep or any(pet.napping for pet in self._pets)
            self._last_cursor = cursor
            return

        if self._napping:
            self._wake_all()

        self._maybe_play_idle_ecology(now_ms, idle_ms, hour, cursor)

        nudge_actor = self._closest_pet(cursor)
        self._nudges.on_tick(
            now_ms=now_ms,
            desk_idle_ms=idle_ms,
            actor=nudge_actor,
            desk_long_idle_played=self._desk_long_idle_played,
        )

        if not desk_reactions_enabled() or idle_ms >= ACTIVITY_WAKE_MS:
            self._mouse_gesturing = False
            self._last_cursor = cursor
            self._sync_seen(snapshot)
            return

        for pet in self._pets:
            pet.look_toward(cursor.x())

        key_count, self._seen_key_ms = count_new_keys(snapshot.key_times_ms, self._seen_key_ms)
        click_count = max(0, snapshot.click_count - self._seen_clicks)
        wheel_count = max(0, snapshot.wheel_count - self._seen_wheels)
        self._seen_clicks = snapshot.click_count
        self._seen_wheels = snapshot.wheel_count

        actor = self._closest_pet(cursor)
        if actor is not None and get_typing_react_enabled() and is_typing_burst(
            snapshot.key_times_ms,
            now_ms,
            self._last_burst_ms,
        ):
            self._last_burst_ms = now_ms
            self._nudges.note_typing_burst(now_ms)
            actor.react_to_typing()

        if actor is not None:
            if key_count:
                actor.notice_action("key")
            elif click_count:
                actor.notice_action("click")
            elif wheel_count:
                actor.notice_action("wheel")
            elif cursor_moved and not self._mouse_gesturing:
                actor.notice_action("mouse")

        self._mouse_gesturing = cursor_moved
        self._last_cursor = cursor

    def _maybe_play_idle_ecology(
        self,
        now_ms: int,
        desk_idle_ms: int,
        hour: int,
        cursor: QPoint,
    ) -> None:
        if any(pet.ecology_active for pet in self._pets):
            return

        nap_imminent = (
            get_nap_enabled()
            and desk_idle_ms >= nap_after_idle_ms(hour) - 5_000
        )

        if get_long_idle_enabled() and not self._desk_long_idle_played and long_idle_ready(
            desk_idle_ms=desk_idle_ms,
            nap_imminent=nap_imminent,
        ):
            actor = self._closest_pet(cursor)
            if actor is not None:
                manifest = get_ecology_manifest(actor.sprites_dir)
                pick = pick_long_idle(
                    manifest,
                    last_phrase_kind=self._last_long_idle_kind,
                    rng=random,
                )
                if actor.try_begin_ecology(
                    pick.phrase_kind,
                    action_names=pick.action_names,
                    max_duration_ms=pick.duration_ms,
                ):
                    self._last_long_idle_kind = pick.entry_id or pick.phrase_kind
                    self._desk_long_idle_played = True
                    return

        if not get_short_idle_enabled():
            return

        for pet in self._pets:
            if not pet.can_play_ecology():
                continue
            calm_ms = pet.calm_idle_ms(now_ms)
            if not short_idle_ready(
                calm_ms=calm_ms,
                threshold_ms=pet.short_idle_threshold_ms(),
                cooldown_until_ms=pet.ecology_cooldown_until_ms(),
                now_ms=now_ms,
            ):
                continue
            if desk_idle_ms >= LONG_DESK_IDLE_MS:
                continue
            if not should_roll_short_idle(random):
                continue
            manifest = get_ecology_manifest(pet.sprites_dir)
            pick = pick_short_idle(manifest, rng=random)
            if pet.try_begin_ecology(
                pick.phrase_kind,
                action_names=pick.action_names,
                max_duration_ms=pick.duration_ms,
            ):
                pet.mark_ecology_cooldown(now_ms)
                break

    def _sync_seen(self, snapshot) -> None:
        _, self._seen_key_ms = count_new_keys(snapshot.key_times_ms, self._seen_key_ms)
        self._seen_clicks = snapshot.click_count
        self._seen_wheels = snapshot.wheel_count

    def _closest_pet(self, cursor: QPoint) -> PetWindow | None:
        best: PetWindow | None = None
        best_distance: int | None = None
        for pet in self._pets:
            if not pet.can_react_to_typing():
                continue
            center = pet.frameGeometry().center()
            distance = abs(center.x() - cursor.x()) + abs(center.y() - cursor.y())
            if best is None or best_distance is None or distance < best_distance:
                best = pet
                best_distance = distance
        return best

    def _wake_all(self) -> None:
        for pet in self._pets:
            pet.wake_from_nap()
        self._napping = False