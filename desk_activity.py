"""Local desk-activity clock.

On Windows, low-level hooks record key-down times plus click and wheel counts so
pets can react as you work. Virtual-key codes and pointer positions are not stored.
Idle time comes from ``GetLastInputInfo``, which also covers the mouse.
Other platforms only notice cursor movement reported by the caller.
"""

from __future__ import annotations

import sys
import threading
import time
from collections import deque
from dataclasses import dataclass

_KEY_HISTORY_MS = 4_000


def monotonic_ms() -> int:
    return int(time.monotonic() * 1000)


@dataclass(frozen=True)
class ActivitySnapshot:
    """Recent activity times and gesture counts. No key codes or pointer coordinates."""

    last_input_ms: int
    key_times_ms: tuple[int, ...]
    click_count: int = 0
    wheel_count: int = 0


class DeskActivity:
    """Tracks when the desk was last used, plus recent key-down times."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._key_times: deque[int] = deque()
        self._click_count = 0
        self._wheel_count = 0
        self._manual_last_input_ms = monotonic_ms()
        self._thread: threading.Thread | None = None
        self._thread_id = 0
        self._hook = None
        self._mouse_hook = None
        self._callback = None
        self._mouse_callback = None
        self._running = False

    def start(self) -> None:
        """Install the Windows keyboard hook when the platform supports it."""
        if self._running or sys.platform != "win32":
            self._running = True
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._hook_thread,
            name="py-shimeji-desk-activity",
            daemon=True,
        )
        self._thread.start()

    def stop(self) -> None:
        """Remove the keyboard hook and leave the message loop."""
        self._running = False
        thread = self._thread
        thread_id = self._thread_id
        if sys.platform == "win32" and thread_id:
            import ctypes

            ctypes.WinDLL("user32").PostThreadMessageW(thread_id, 0x0012, 0, 0)
        if thread is not None:
            thread.join(timeout=2.0)
        self._thread = None
        self._thread_id = 0

    def note_input(self) -> None:
        """Record activity that this process observed, such as cursor motion."""
        with self._lock:
            self._manual_last_input_ms = monotonic_ms()

    def snapshot(self) -> ActivitySnapshot:
        """Return the latest idle clock and key-down timestamps."""
        now = monotonic_ms()
        with self._lock:
            self._prune_locked(now)
            keys = tuple(self._key_times)
            manual = self._manual_last_input_ms
            clicks = self._click_count
            wheels = self._wheel_count
        os_last = self._os_last_input_ms(now)
        return ActivitySnapshot(
            last_input_ms=max(manual, os_last),
            key_times_ms=keys,
            click_count=clicks,
            wheel_count=wheels,
        )

    def _note_key_down(self) -> None:
        now = monotonic_ms()
        with self._lock:
            self._key_times.append(now)
            self._manual_last_input_ms = now
            self._prune_locked(now)

    def _note_click(self) -> None:
        with self._lock:
            self._click_count += 1
            self._manual_last_input_ms = monotonic_ms()

    def _note_wheel(self) -> None:
        with self._lock:
            self._wheel_count += 1
            self._manual_last_input_ms = monotonic_ms()

    def _prune_locked(self, now_ms: int) -> None:
        while self._key_times and now_ms - self._key_times[0] > _KEY_HISTORY_MS:
            self._key_times.popleft()

    def _os_last_input_ms(self, now_ms: int) -> int:
        if sys.platform != "win32":
            return 0
        try:
            import ctypes
            from ctypes import wintypes

            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

            info = LASTINPUTINFO()
            info.cbSize = ctypes.sizeof(LASTINPUTINFO)
            user32 = ctypes.windll.user32
            if not user32.GetLastInputInfo(ctypes.byref(info)):
                return 0
            idle = (user32.GetTickCount() - info.dwTime) & 0xFFFFFFFF
            return now_ms - int(idle)
        except (OSError, AttributeError, ValueError):
            return 0

    def _hook_thread(self) -> None:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        wh_keyboard_ll = 13
        wh_mouse_ll = 14
        wm_keydown = 0x0100
        wm_syskeydown = 0x0104
        wm_lbutton = 0x0201
        wm_rbutton = 0x0204
        wm_mbutton = 0x0207
        wm_mousewheel = 0x020A
        wm_mousehwheel = 0x020E
        llkhf_up = 0x80

        class KBDLLHOOKSTRUCT(ctypes.Structure):
            _fields_ = [
                ("vkCode", wintypes.DWORD),
                ("scanCode", wintypes.DWORD),
                ("flags", wintypes.DWORD),
                ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t),
            ]

        lresult = ctypes.c_ssize_t
        hookproc = ctypes.WINFUNCTYPE(
            lresult,
            ctypes.c_int,
            wintypes.WPARAM,
            wintypes.LPARAM,
        )

        def _on_key(n_code: int, w_param: int, l_param: int) -> int:
            if n_code >= 0 and w_param in (wm_keydown, wm_syskeydown):
                info = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                if not (info.flags & llkhf_up):
                    self._note_key_down()
            return user32.CallNextHookEx(None, n_code, w_param, l_param)

        def _on_mouse(n_code: int, w_param: int, l_param: int) -> int:
            if n_code >= 0:
                if w_param in (wm_lbutton, wm_rbutton, wm_mbutton):
                    self._note_click()
                elif w_param in (wm_mousewheel, wm_mousehwheel):
                    self._note_wheel()
            return user32.CallNextHookEx(None, n_code, w_param, l_param)

        self._callback = hookproc(_on_key)
        self._mouse_callback = hookproc(_on_mouse)
        user32.SetWindowsHookExW.argtypes = [
            ctypes.c_int,
            hookproc,
            wintypes.HINSTANCE,
            wintypes.DWORD,
        ]
        user32.SetWindowsHookExW.restype = ctypes.c_void_p
        user32.CallNextHookEx.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int,
            wintypes.WPARAM,
            wintypes.LPARAM,
        ]
        user32.CallNextHookEx.restype = ctypes.c_ssize_t
        user32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
        user32.UnhookWindowsHookEx.restype = wintypes.BOOL
        user32.GetMessageW.argtypes = [
            ctypes.POINTER(wintypes.MSG),
            wintypes.HWND,
            wintypes.UINT,
            wintypes.UINT,
        ]
        user32.GetMessageW.restype = ctypes.c_int
        self._thread_id = int(kernel32.GetCurrentThreadId())
        module = kernel32.GetModuleHandleW(None)
        self._hook = user32.SetWindowsHookExW(
            wh_keyboard_ll,
            self._callback,
            module,
            0,
        )
        self._mouse_hook = user32.SetWindowsHookExW(
            wh_mouse_ll,
            self._mouse_callback,
            module,
            0,
        )

        message = wintypes.MSG()
        while self._running and user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(message))
            user32.DispatchMessageW(ctypes.byref(message))

        if self._mouse_hook:
            user32.UnhookWindowsHookEx(self._mouse_hook)
            self._mouse_hook = None
        if self._hook:
            user32.UnhookWindowsHookEx(self._hook)
            self._hook = None
