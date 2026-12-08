"""Drive nap and live desk reactions from the activity clock."""

from __future__ import annotations

import logging
import time
from datetime import datetime

from PyQt6.QtCore import QObject, QPoint, QTimer
from PyQt6.QtGui import QCursor

from desk_activity import DeskActivity
from pet_life import (
    ACTIVITY_WAKE_MS,
    count_new_keys,
    idle_for_ms,
    is_typing_burst,
    should_nap,
)
from pet_window import PetWindow
from settings.behavior import get_nap_enabled, get_typing_react_enabled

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

        if not get_typing_react_enabled() or idle_ms >= ACTIVITY_WAKE_MS:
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
        if actor is not None and is_typing_burst(
            snapshot.key_times_ms,
            now_ms,
            self._last_burst_ms,
        ):
            self._last_burst_ms = now_ms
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
