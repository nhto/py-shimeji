"""Drive nap and typing reactions from the desk activity clock."""

from __future__ import annotations

import logging
from datetime import datetime

from PyQt6.QtCore import QObject, QTimer
from PyQt6.QtGui import QCursor

import time

from desk_activity import DeskActivity
from pet_life import ACTIVITY_WAKE_MS, idle_for_ms, is_typing_burst, should_nap
from pet_window import PetWindow
from settings.behavior import get_nap_enabled, get_typing_react_enabled

logger = logging.getLogger(__name__)


class PetLifeController(QObject):
    """Wake, doze, and typing reactions for the current pet list."""

    def __init__(self, pets: list[PetWindow], parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._pets = pets
        self._activity = DeskActivity()
        self._napping = False
        self._last_burst_ms = 0
        self._react_index = 0
        self._last_cursor = QCursor.pos()
        self._timer = QTimer(self)
        self._timer.setInterval(500)
        self._timer.timeout.connect(self._tick)

    def start(self) -> None:
        try:
            self._activity.start()
        except Exception:
            logger.exception("desk activity monitor failed to start")
        self._timer.start()

    def shutdown(self) -> None:
        self._timer.stop()
        self._activity.stop()

    def _tick(self) -> None:
        cursor = QCursor.pos()
        if cursor != self._last_cursor:
            self._last_cursor = cursor
            self._activity.note_input()

        now_ms = int(time.monotonic() * 1000)
        snapshot = self._activity.snapshot()
        idle_ms = idle_for_ms(now_ms, snapshot.last_input_ms)
        hour = datetime.now().hour

        if idle_ms < ACTIVITY_WAKE_MS:
            if self._napping:
                self._wake_all()
                return
            if get_typing_react_enabled() and is_typing_burst(
                snapshot.key_times_ms,
                now_ms,
                self._last_burst_ms,
            ):
                self._last_burst_ms = now_ms
                self._react_to_typing()
            return

        if should_nap(enabled=get_nap_enabled(), idle_ms=idle_ms, hour=hour):
            asleep = False
            for pet in self._pets:
                if pet.begin_nap():
                    asleep = True
            self._napping = asleep or any(pet.napping for pet in self._pets)
            return

        if self._napping:
            self._wake_all()

    def _wake_all(self) -> None:
        for pet in self._pets:
            pet.wake_from_nap()
        self._napping = False

    def _react_to_typing(self) -> None:
        candidates = [pet for pet in self._pets if pet.can_react_to_typing()]
        if not candidates:
            return
        pet = candidates[self._react_index % len(candidates)]
        self._react_index += 1
        pet.react_to_typing()
