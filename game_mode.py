"""Fullscreen game / focus mode (Windows-first)."""

from __future__ import annotations

import logging
import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING

from PyQt6.QtCore import QObject, QTimer

from config import (
    get_chat_language,
    get_desk_input_react_enabled,
    get_game_mode_auto_click_through,
    get_game_mode_enabled,
    localized,
    set_desk_input_react_enabled,
)
from i18n.strings import (
    TRAY_GAME_MODE_ENTERED_MESSAGE_LABELS,
    TRAY_GAME_MODE_ENTERED_TITLE_LABELS,
    TRAY_GAME_MODE_EXITED_MESSAGE_LABELS,
    TRAY_GAME_MODE_EXITED_TITLE_LABELS,
)

if TYPE_CHECKING:
    from pet_window import PetWindow
    from tray import SystemTray

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ScreenRect:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return self.right - self.left

    @property
    def height(self) -> int:
        return self.bottom - self.top


def window_covers_monitor(
    window: ScreenRect,
    monitor: ScreenRect,
    *,
    tolerance_px: int = 12,
) -> bool:
    """Heuristic: foreground window matches monitor bounds (borderless fullscreen)."""
    if window.width < monitor.width - tolerance_px:
        return False
    if window.height < monitor.height - tolerance_px:
        return False
    if abs(window.left - monitor.left) > tolerance_px:
        return False
    if abs(window.top - monitor.top) > tolerance_px:
        return False
    if abs(window.right - monitor.right) > tolerance_px:
        return False
    if abs(window.bottom - monitor.bottom) > tolerance_px:
        return False
    return True


def is_foreground_fullscreen(exclude_hwnds: set[int] | None = None) -> bool:
    """Return True when the foreground window covers its monitor (Windows only)."""
    if sys.platform != "win32":
        return False

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    hwnd = int(user32.GetForegroundWindow())
    if not hwnd:
        return False
    if exclude_hwnds and hwnd in exclude_hwnds:
        return False

    rect = wintypes.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return False
    window = ScreenRect(rect.left, rect.top, rect.right, rect.bottom)

    monitor = user32.MonitorFromWindow(hwnd, 2)  # MONITOR_DEFAULTTONEAREST
    if not monitor:
        return False

    class MONITORINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", ctypes.c_ulong),
            ("rcMonitor", wintypes.RECT),
            ("rcWork", wintypes.RECT),
            ("dwFlags", ctypes.c_ulong),
        ]

    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(MONITORINFO)
    if not user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
        return False
    mon = info.rcMonitor
    monitor_rect = ScreenRect(mon.left, mon.top, mon.right, mon.bottom)
    return window_covers_monitor(window, monitor_rect)


class GameModeController(QObject):
    """Auto-pause desk reactions (and optional click-through) during fullscreen apps."""

    def __init__(
        self,
        pets: list[PetWindow],
        *,
        tray: SystemTray | None = None,
        exclude_hwnds: set[int] | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._pets = pets
        self._tray = tray
        self._exclude_hwnds = exclude_hwnds if exclude_hwnds is not None else set()
        self._active = False
        self._saved_desk_react: bool | None = None
        self._saved_click_through: bool | None = None
        self._timer = QTimer(self)
        self._timer.setInterval(1_000)
        self._timer.timeout.connect(self._poll)

    def start(self) -> None:
        self._timer.start()
        self._poll()

    def shutdown(self) -> None:
        self._timer.stop()
        if self._active:
            self._restore_user_state(notify=False)

    def _poll(self) -> None:
        if not get_game_mode_enabled():
            if self._active:
                self._restore_user_state(notify=True)
            return

        fullscreen = is_foreground_fullscreen(self._exclude_hwnds)
        if fullscreen and not self._active:
            self._enter_game_mode()
        elif not fullscreen and self._active:
            self._restore_user_state(notify=True)

    def _enter_game_mode(self) -> None:
        self._saved_desk_react = get_desk_input_react_enabled()
        self._saved_click_through = bool(self._pets) and all(
            pet.click_through for pet in self._pets
        )
        set_desk_input_react_enabled(False)
        if get_game_mode_auto_click_through() and self._pets:
            for pet in self._pets:
                pet.set_click_through(True)
        self._active = True
        self._notify_entered()
        if self._tray is not None:
            self._tray.refresh_after_pet_visibility_change()

    def _restore_user_state(self, *, notify: bool) -> None:
        if not self._active:
            return
        if self._saved_desk_react is not None:
            set_desk_input_react_enabled(self._saved_desk_react)
        if (
            get_game_mode_auto_click_through()
            and self._saved_click_through is not None
            and self._pets
        ):
            for pet in self._pets:
                pet.set_click_through(self._saved_click_through)
        self._active = False
        self._saved_desk_react = None
        self._saved_click_through = None
        if notify:
            self._notify_exited()
        if self._tray is not None:
            self._tray.refresh_after_pet_visibility_change()

    def _notify_entered(self) -> None:
        if self._tray is None:
            return
        language = get_chat_language()
        self._tray.show_short_message(
            localized(TRAY_GAME_MODE_ENTERED_TITLE_LABELS, language),
            localized(TRAY_GAME_MODE_ENTERED_MESSAGE_LABELS, language),
            timeout_ms=5_000,
        )

    def _notify_exited(self) -> None:
        if self._tray is None:
            return
        language = get_chat_language()
        self._tray.show_short_message(
            localized(TRAY_GAME_MODE_EXITED_TITLE_LABELS, language),
            localized(TRAY_GAME_MODE_EXITED_MESSAGE_LABELS, language),
            timeout_ms=5_000,
        )