"""Frameless transparent pet window with rendering, input, and physics."""

from __future__ import annotations

import sys
import random
import time
from collections import deque
from collections.abc import Callable, Sequence
from pathlib import Path

from PyQt6.QtCore import QPoint, QPointF, QRect, Qt, QTimer
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QContextMenuEvent,
    QCursor,
    QGuiApplication,
    QHideEvent,
    QImage,
    QMouseEvent,
    QPaintEvent,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QScreen,
    QShowEvent,
)
from PyQt6.QtWidgets import QWidget

from config import (
    ANIMATION_INTERVAL_MS,
    BEHAVIOR_INTERVAL_MS,
    CURSOR_CHASE_MAX_MS,
    CURSOR_CHASE_MIN_MS,
    CURSOR_SIT_DISTANCE_PX,
    CURSOR_STILL_MS,
    CURSOR_STILL_TOLERANCE_PX,
    CURSOR_Y_TOLERANCE_PX,
    PEER_INTERACTION_Y_TOLERANCE_PX,
    PEER_NUDGE_PX,
    PEER_SIT_ON_BUMP_CHANCE,
    PET_FALLBACK_PALETTES,
    TOP_PERCH_MARGIN_PX,
    get_ambient_phrase,
    get_ambient_speech_enabled,
    get_cursor_chase_chance,
    get_effective_climb_speed_px,
    get_effective_gravity_px,
    get_effective_walk_speed_px,
    get_move_tick_ms,
    get_pet_opacity_percent,
    get_pet_sprites_dir,
    get_sprite_scale_percent,
    set_saved_pet_opacity_percent,
    effective_pet_size,
    set_saved_pet_sprite_scale_percent,
    set_saved_pet_sprites_dir,
    AMBIENT_SPEECH_EVENT_CHANCE,
    AMBIENT_SPEECH_INTERVAL_MAX_MS,
    AMBIENT_SPEECH_INTERVAL_MIN_MS,
    DRAG_THRESHOLD_PX,
    HEAD_PAT_MAX_TRAVEL_PX,
    HEAD_PAT_ZONE_RATIO,
    NAP_BUBBLE_MS,
    POKE_ANIMATION_MS,
    POKE_SIT_DURATION_MS,
    TYPING_EFFORT_MS,
    TYPING_REACT_SIT_MS,
    ATTENTION_SQUASH_MS,
    get_typing_sweat_enabled,
)
from settings.core import format_speech_bubble_text
from pet_life import facing_for_cursor
from ecology_manifest import invalidate_ecology_manifest_cache
from pet_hit_zones import HitZone, pointer_hit_zone
from pet_idle_ecology import action_names_for_kind, random_short_idle_threshold_ms
from pet_greeting import maybe_peer_greeting
from shimeji_pack import resolve_named_action
from speech_bubble import SpeechBubbleWindow
from states import PetState, PetStateMachine
from surfaces import (
    HorizontalLedge,
    SharedSurfaceCoordinator,
    SurfaceTracker,
    VerticalLedge,
    WindowRect,
)


def _is_background_pixel(color: QColor, threshold: int = 200) -> bool:
    """Heuristic for opaque white/gray export backgrounds."""
    return (
        color.alpha() > 0
        and color.red() >= threshold
        and color.green() >= threshold
        and color.blue() >= threshold
    )


def _key_out_background(image: QImage, threshold: int = 200) -> QImage:
    """
    Remove edge-connected light pixels.

    Many "transparent" PNG exports keep a solid white/gray backdrop with a
    fully opaque alpha channel; flood-filling from the image border fixes that.
    """
    image = image.convertToFormat(QImage.Format.Format_ARGB32)
    width, height = image.width(), image.height()
    if width == 0 or height == 0:
        return image

    visited: set[tuple[int, int]] = set()
    queue: deque[tuple[int, int]] = deque()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in visited:
            continue
        visited.add((x, y))

        color = image.pixelColor(x, y)
        if not _is_background_pixel(color, threshold):
            continue

        image.setPixelColor(x, y, QColor(color.red(), color.green(), color.blue(), 0))
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < width and 0 <= ny < height:
                queue.append((nx, ny))

    return image


def _has_transparent_border(image: QImage, *, alpha_threshold: int = 128) -> bool:
    """True when any image border pixel is already transparent."""
    width, height = image.width(), image.height()
    if width == 0 or height == 0:
        return False

    def transparent(x: int, y: int) -> bool:
        return image.pixelColor(x, y).alpha() < alpha_threshold

    for x in range(width):
        if transparent(x, 0) or transparent(x, height - 1):
            return True
    for y in range(height):
        if transparent(0, y) or transparent(width - 1, y):
            return True
    return False


def _prepare_sprite(path: Path, width: int, height: int) -> QPixmap | None:
    """Load, scale, de-background, and center a sprite frame."""
    image = QImage(str(path))
    if image.isNull():
        return None

    scale_mode = (
        Qt.TransformationMode.FastTransformation
        if image.width() > width or image.height() > height
        else Qt.TransformationMode.SmoothTransformation
    )
    scaled = image.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        scale_mode,
    )
    if not _has_transparent_border(scaled):
        scaled = _key_out_background(scaled)

    canvas = QImage(width, height, QImage.Format.Format_ARGB32)
    canvas.fill(Qt.GlobalColor.transparent)

    painter = QPainter(canvas)
    painter.drawImage(
        (width - scaled.width()) // 2,
        (height - scaled.height()) // 2,
        scaled,
    )
    painter.end()

    pixmap = QPixmap.fromImage(canvas)
    return pixmap if not pixmap.isNull() else None


class SpriteCache:
    """Loads sprite frames from disk; missing files are represented as None."""

    def __init__(self, assets_dir: Path, *, width: int, height: int) -> None:
        self._assets_dir = assets_dir
        self._width = width
        self._height = height
        self._cache: dict[str, list[QPixmap | None]] = {}
        self._frame_durations_ms: dict[str, list[int] | None] = {}
        self._load_all()

    def _load_all(self) -> None:
        from shimeji_pack import resolve_sprite_animations

        animations = resolve_sprite_animations(self._assets_dir)
        for group, animation in animations.items():
            frames: list[QPixmap | None] = []
            for path in animation.paths:
                frames.append(
                    _prepare_sprite(path, self._width, self._height)
                    if path.is_file()
                    else None
                )
            if any(frame is not None for frame in frames):
                self._cache[group] = frames
                self._frame_durations_ms[group] = animation.durations_ms

    def reload(
        self,
        assets_dir: Path | None = None,
        *,
        width: int | None = None,
        height: int | None = None,
    ) -> None:
        """Reload sprite frames from disk (optionally from a new folder or size)."""
        if assets_dir is not None:
            self._assets_dir = assets_dir
        if width is not None:
            self._width = width
        if height is not None:
            self._height = height
        self._cache.clear()
        self._frame_durations_ms.clear()
        self._load_all()

    @property
    def has_sprites(self) -> bool:
        """True when at least one sprite frame loaded successfully."""
        return any(
            frame is not None
            for frames in self._cache.values()
            for frame in frames
        )

    def _animation_group_for_state(self, state: PetState) -> str:
        mapping = {
            PetState.IDLE: "idle",
            PetState.SIT: "sit",
            PetState.WALKING: "walk",
            PetState.CHASING_CURSOR: "walk",
            PetState.CLIMBING: "climb",
            PetState.FALLING: "fall",
            PetState.DRAGGED: "drag",
        }
        return mapping.get(state, "idle")

    def frames_for_state(self, state: PetState) -> list[QPixmap | None]:
        key = self._animation_group_for_state(state)
        frames = self._cache.get(key)
        if frames is None and key == "climb":
            frames = self._cache.get("walk")
        if frames is None:
            frames = self._cache.get("idle", [])
        if state == PetState.SIT and not any(frame is not None for frame in frames):
            return self._cache.get("idle", [])
        return frames

    def frame_duration_ms(self, state: PetState, frame_index: int) -> int:
        key = self._animation_group_for_state(state)
        durations = self._frame_durations_ms.get(key)
        if durations is None and key == "climb":
            durations = self._frame_durations_ms.get("walk")
        if durations is not None and frame_index < len(durations):
            return durations[frame_index]
        return ANIMATION_INTERVAL_MS

    def has_any_sprites(self, state: PetState) -> bool:
        return any(frame is not None for frame in self.frames_for_state(state))


class PetWindow(QWidget):
    """
    Transparent, always-on-top desktop pet widget.

    Handles FSM-driven movement, drag-and-drop, gravity, sprite animation,
    and vector fallback rendering when assets are unavailable.
    """

    def __init__(
        self,
        pet_index: int = 0,
        pet_count: int = 1,
        exclude_hwnds: set[int] | None = None,
        sprites_dir: Path | None = None,
        surface_coordinator: SharedSurfaceCoordinator | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._pet_index = pet_index
        self._pet_count = max(1, pet_count)
        self._exclude_hwnds = exclude_hwnds if exclude_hwnds is not None else set()
        self._surface_coordinator = surface_coordinator
        self._sprites_dir = sprites_dir or get_pet_sprites_dir(pet_index)
        self._start_fraction = (pet_index + 1) / (self._pet_count + 1)
        self._sprite_scale_percent = get_sprite_scale_percent(pet_index)
        self._pet_width, self._pet_height = effective_pet_size(self._sprite_scale_percent)
        palette = PET_FALLBACK_PALETTES[pet_index % len(PET_FALLBACK_PALETTES)]
        self._fallback_body = palette["body"]
        self._fallback_outline = palette["outline"]
        self._fallback_eye = palette["eye"]
        self._fallback_pupil = palette["pupil"]

        self._sprites = SpriteCache(
            self._sprites_dir,
            width=self._pet_width,
            height=self._pet_height,
        )
        self._frame_index: int = 0
        self._anim_elapsed_ms: int = 0
        self._drag_offset = QPoint(0, 0)
        self._is_dragging: bool = False
        self._drag_pending: bool = False
        self._press_global_pos: QPoint | None = None
        self._poke_anim_active: bool = False
        self._poke_anim_token: int = 0
        self._play_area: QRect = QRect()
        self._surfaces = SurfaceTracker()
        self._surfaces.set_pet_dimensions(self._pet_width, self._pet_height)
        self._active_ledge: HorizontalLedge | None = None
        self._fall_exclude_ledge_id: str | None = None
        self._climb_ledge: VerticalLedge | None = None
        self._climb_direction: int = -1  # -1 = up, 1 = down
        self._click_through: bool = False
        self._motion_paused: bool = False
        self._context_menu_handler: Callable[[QPoint, PetWindow], None] | None = None
        self._peer_pets: list[PetWindow] = []
        self._menu_hold: bool = False
        self._chat_hold: bool = False
        self._system_sleep_hold: bool = False
        self._napping: bool = False
        self._huff_until_ms: int = 0
        self._effort_until_ms: int = 0
        self._attention_until_ms: int = 0
        self._calm_since_ms: int = int(time.monotonic() * 1000)
        self._short_idle_threshold_ms: int = random_short_idle_threshold_ms()
        self._ecology_cooldown_until_ms: int = 0
        self._ecology_active: bool = False
        self._ecology_token: int = 0
        self._ecology_frames: list[QPixmap | None] = []
        self._ecology_durations_ms: list[int] | None = None
        self._pat_zone: HitZone | None = None
        self._patting: bool = False
        self._pat_dx: int = 0
        self._pat_dy: int = 0
        self._cursor_sit_active: bool = False
        self._cursor_still_ms: int = 0
        self._last_cursor_pos: QPoint | None = None
        self._cursor_chase_ms_left: int = 0
        self._idle_chase_accum_ms: int = 0
        self._speech_bubble: SpeechBubbleWindow | None = None
        self._was_falling: bool = False
        self._applied_sprite_mask_key: tuple[PetState, int, int] | None = None
        self._pending_sprite_mask_key: tuple[PetState, int, int] | None = None
        self._pending_sprite_mask_pixmap: QPixmap | None = None
        self._sprite_mask_sync_scheduled: bool = False
        self._flipped_pixmap_cache: dict[tuple[PetState, int], QPixmap] = {}
        self._opacity_percent = get_pet_opacity_percent(pet_index)
        self._entrance_active = False
        self._entrance_target_x = 0
        self._startup_entrance_done = False
        self._farewell_active = False

        self._fsm = PetStateMachine(self._on_fsm_state_changed, parent=self)

        self._setup_window()
        self._apply_window_opacity()
        self._setup_timers()
        self._place_on_floor()

    @property
    def pet_index(self) -> int:
        return self._pet_index

    @property
    def sprites_dir(self) -> Path:
        return self._sprites_dir

    @property
    def has_sprites(self) -> bool:
        return self._sprites.has_sprites

    @property
    def click_through(self) -> bool:
        return self._click_through

    @property
    def motion_paused(self) -> bool:
        return self._motion_paused

    @property
    def system_sleep_hold(self) -> bool:
        return self._system_sleep_hold

    def set_context_menu_handler(
        self, handler: Callable[[QPoint, PetWindow], None] | None
    ) -> None:
        self._context_menu_handler = handler

    def set_click_through(self, enabled: bool) -> None:
        """Pass mouse clicks to windows below when enabled."""
        self._click_through = enabled
        self._apply_click_through()

    def set_motion_paused(self, enabled: bool) -> None:
        """Freeze autonomous movement and animation (accessibility / meetings)."""
        if enabled == self._motion_paused:
            return
        self._motion_paused = enabled
        if enabled:
            self._enter_motion_pause()
        else:
            self._leave_motion_pause()

    @property
    def sprite_scale_percent(self) -> int:
        return self._sprite_scale_percent

    @property
    def opacity_percent(self) -> int:
        return self._opacity_percent

    def _apply_window_opacity(self) -> None:
        self.setWindowOpacity(max(0.25, min(1.0, self._opacity_percent / 100.0)))

    def set_opacity_percent(self, opacity_percent: int) -> None:
        from settings.core import (
            PET_OPACITY_PERCENT_DEFAULT,
            PET_OPACITY_PERCENT_MAX,
            PET_OPACITY_PERCENT_MIN,
        )
        from settings.persistence import clamp_int

        self._opacity_percent = clamp_int(
            opacity_percent,
            PET_OPACITY_PERCENT_MIN,
            PET_OPACITY_PERCENT_MAX,
            PET_OPACITY_PERCENT_DEFAULT,
        )
        set_saved_pet_opacity_percent(self._pet_index, self._opacity_percent)
        self._apply_window_opacity()

    def show_with_optional_entrance(self) -> None:
        """Show the pet, optionally walking in from the screen edge once per launch."""
        from settings.behavior import get_startup_entrance_enabled

        if (
            self._startup_entrance_done
            or not get_startup_entrance_enabled()
            or self._motion_paused
        ):
            self.show()
            return

        self._startup_entrance_done = True
        self._refresh_play_area()
        self._entrance_target_x = self.pos().x()
        y = self.pos().y()
        toward_right = self._entrance_target_x > self._play_area.center().x()
        if toward_right:
            start_x = self._play_area.left() - self._pet_width - 8
            direction = 1
        else:
            start_x = self._play_area.right() + 8
            direction = -1
        self._fsm.pause()
        self._entrance_active = True
        self._fsm.set_direction(direction)
        self._fsm.force_state(PetState.WALKING)
        self.move(start_x, y)
        self.show()

    def begin_farewell(self) -> None:
        """Brief sit and bubble before the application quits."""
        if not self.isVisible():
            return
        self._farewell_active = True
        self._cancel_ecology()
        self._fsm.pause()
        phrase = get_ambient_phrase("farewell")
        if phrase is not None and get_ambient_speech_enabled():
            self.show_speech_bubble(phrase)
        from settings.core import QUIT_FAREWELL_MS

        self._fsm.begin_sit_for(max(800, QUIT_FAREWELL_MS - 400))
        self._frame_index = 0
        self._anim_timer.start()
        self.update()

    def reload_sprites(
        self,
        sprites_dir: Path,
        *,
        sprite_scale_percent: int | None = None,
        opacity_percent: int | None = None,
    ) -> None:
        """Load a new PNG set for this pet and refresh the window."""
        if opacity_percent is not None:
            self.set_opacity_percent(opacity_percent)
        if sprite_scale_percent is not None:
            from settings.core import (
                SPRITE_SCALE_PERCENT_DEFAULT,
                SPRITE_SCALE_PERCENT_MAX,
                SPRITE_SCALE_PERCENT_MIN,
            )
            from settings.persistence import clamp_int

            self._sprite_scale_percent = clamp_int(
                sprite_scale_percent,
                SPRITE_SCALE_PERCENT_MIN,
                SPRITE_SCALE_PERCENT_MAX,
                SPRITE_SCALE_PERCENT_DEFAULT,
            )
            self._update_pet_dimensions()
            set_saved_pet_sprite_scale_percent(self._pet_index, self._sprite_scale_percent)
        self._sprites_dir = sprites_dir
        self._sprites.reload(
            sprites_dir,
            width=self._pet_width,
            height=self._pet_height,
        )
        self._frame_index = 0
        self._anim_elapsed_ms = 0
        self._invalidate_sprite_display_cache()
        set_saved_pet_sprites_dir(self._pet_index, sprites_dir)
        invalidate_ecology_manifest_cache(sprites_dir)
        self._refresh_play_area()
        if self._surface_coordinator is not None:
            self._surface_coordinator.rebuild_pet(self)
        else:
            self._surfaces.refresh(self._play_area, self._exclude_hwnds)
        pos = self.pos()
        self.move(*self._clamp_position(pos.x(), pos.y()))
        self.update()

    def apply_sprite_scale(self, scale_percent: int) -> None:
        """Resize the pet widget and reload sprites at the new scale."""
        from settings.core import (
            SPRITE_SCALE_PERCENT_DEFAULT,
            SPRITE_SCALE_PERCENT_MAX,
            SPRITE_SCALE_PERCENT_MIN,
        )
        from settings.persistence import clamp_int

        scale_percent = clamp_int(
            scale_percent,
            SPRITE_SCALE_PERCENT_MIN,
            SPRITE_SCALE_PERCENT_MAX,
            SPRITE_SCALE_PERCENT_DEFAULT,
        )
        if scale_percent == self._sprite_scale_percent:
            return
        self._sprite_scale_percent = scale_percent
        self._update_pet_dimensions()
        self._sprites.reload(width=self._pet_width, height=self._pet_height)
        set_saved_pet_sprite_scale_percent(self._pet_index, self._sprite_scale_percent)
        self._frame_index = 0
        self._anim_elapsed_ms = 0
        self._invalidate_sprite_display_cache()
        self._refresh_play_area()
        if self._surface_coordinator is not None:
            self._surface_coordinator.rebuild_pet(self)
        else:
            self._surfaces.refresh(self._play_area, self._exclude_hwnds)
        pos = self.pos()
        self.move(*self._clamp_position(pos.x(), pos.y()))
        self.update()

    def _update_pet_dimensions(self) -> None:
        self._pet_width, self._pet_height = effective_pet_size(self._sprite_scale_percent)
        self.setFixedSize(self._pet_width, self._pet_height)
        self._surfaces.set_pet_dimensions(self._pet_width, self._pet_height)

    def show_speech_bubble(
        self,
        text: str,
        *,
        actions: list[tuple[str, Callable[[], None]]] | None = None,
        duration_ms: int | None = None,
    ) -> None:
        """Show a short-lived speech bubble above the pet."""
        bubble_text = format_speech_bubble_text(text)
        if bubble_text is None or not self.isVisible():
            return
        if self._speech_bubble is None:
            self._speech_bubble = SpeechBubbleWindow(self)
        self._speech_bubble.show_text(
            bubble_text,
            actions=actions,
            duration_ms=duration_ms,
        )

    def _reposition_speech_bubble(self) -> None:
        if self._speech_bubble is not None and self._speech_bubble.isVisible():
            self._speech_bubble.reposition()

    def _hide_speech_bubble(self) -> None:
        if self._speech_bubble is not None:
            self._speech_bubble.hide()

    def move(self, *args) -> None:  # noqa: ANN002
        super().move(*args)
        self._reposition_speech_bubble()

    def hideEvent(self, event: QHideEvent) -> None:  # noqa: N802
        self._hide_speech_bubble()
        super().hideEvent(event)

    def set_peer_pets(self, peers: list[PetWindow]) -> None:
        """Register other pets for overlap detection and nudging."""
        self._peer_pets = peers

    def set_total_pet_count(self, total: int) -> None:
        """Update spacing metadata when pets are added or removed."""
        self._pet_count = max(1, total)

    def apply_behavior_settings(self) -> None:
        """Apply movement speed and ambient-speech settings from config."""
        interval = get_move_tick_ms()
        self._fall_timer.setInterval(interval)
        self._move_timer.setInterval(interval)
        if get_ambient_speech_enabled():
            self._schedule_ambient_speech()
        else:
            self._ambient_timer.stop()

    def try_ambient_speech(self, event: str | None = None) -> None:
        """Show a short ambient phrase when appropriate."""
        if not get_ambient_speech_enabled():
            return
        if not self.isVisible() or self._motion_paused or self._menu_hold or self._chat_hold or self._napping:
            return
        if self._is_dragging or self._fsm.state in (
            PetState.DRAGGED,
            PetState.FALLING,
            PetState.CLIMBING,
        ):
            return
        if self._speech_bubble is not None and self._speech_bubble.isVisible():
            return
        if event is None:
            if self._fsm.state not in (PetState.IDLE, PetState.SIT, PetState.WALKING):
                return
        elif random.random() >= AMBIENT_SPEECH_EVENT_CHANCE:
            return

        phrase = get_ambient_phrase(event)
        if phrase is not None:
            self.show_speech_bubble(phrase)

    def handle_display_changed(self) -> None:
        """Re-clamp position and refresh surfaces after monitor or taskbar changes."""
        self._refresh_play_area()
        if not self.isVisible():
            return

        pos = self.pos()
        clamped_x, clamped_y = self._clamp_position(pos.x(), pos.y())
        if clamped_x != pos.x() or clamped_y != pos.y():
            self.move(clamped_x, clamped_y)

        if self._surface_coordinator is not None:
            self._surface_coordinator.rebuild_pet(self)
        else:
            self._surfaces.refresh(self._play_area, self._exclude_hwnds)
        if self._is_dragging:
            return
        if self._motion_paused:
            self._snap_to_nearest_support()
            return
        if self._fsm.state in (PetState.FALLING, PetState.CLIMBING):
            return
        self._sync_support()

    def begin_menu_hold(self) -> None:
        """Sit still and pause behavior while the context menu is open."""
        if self._fsm.state in (PetState.DRAGGED, PetState.FALLING):
            return

        self._menu_hold = True
        self._enter_hold()

    def end_menu_hold(self) -> None:
        """Resume behavior after the context menu closes."""
        if not self._menu_hold:
            return
        self._menu_hold = False
        self._leave_hold_if_idle()

    def begin_chat_hold(self) -> None:
        """Sit still and pause behavior while the chat window is open."""
        if self._fsm.state in (PetState.DRAGGED, PetState.FALLING):
            return

        self._chat_hold = True
        self._enter_hold()

    def end_chat_hold(self) -> None:
        """Resume behavior after the chat window closes."""
        if not self._chat_hold:
            return
        self._chat_hold = False
        self._leave_hold_if_idle()

    def _enter_hold(self) -> None:
        self._cursor_sit_active = False
        self._cursor_still_ms = 0
        self._cursor_chase_ms_left = 0
        self._climb_ledge = None
        if self._surface_coordinator is not None:
            self._surface_coordinator.rebuild_pet(self)
        else:
            self._refresh_surfaces()
        ledge = self._surfaces.find_ledge_at(self.pos().x(), self.pos().y())
        if ledge is not None:
            self._active_ledge = ledge
            self.move(self._clamp_x(self.pos().x()), self._clamp_y(ledge.stand_y))
        self._fsm.pause()
        self._fsm.begin_sit()
        self._frame_index = 0
        self._anim_timer.stop()
        self.update()

    def _leave_hold_if_idle(self) -> None:
        if self._menu_hold or self._chat_hold or self._motion_paused:
            return
        self._fsm.resume()
        self._anim_timer.start()
        self._move_timer.start()
        self.update()

    def enter_system_sleep_hold(self) -> None:
        """Show the pet asleep after the PC wakes until the user clicks it."""
        self._system_sleep_hold = True
        self._cursor_sit_active = False
        self._cursor_still_ms = 0
        self._cursor_chase_ms_left = 0
        self._cancel_poke_animation()
        self._fsm.pause()
        self._fsm.begin_sit(until_click=True)
        self._fall_timer.stop()
        self._move_timer.stop()
        self._frame_index = 0
        self._anim_timer.start()
        self.update()

    def wake_from_system_sleep(self) -> bool:
        """Resume normal behavior after the PC wake sleep hold."""
        if not self._system_sleep_hold:
            return False
        self._system_sleep_hold = False
        if self._motion_paused or self._menu_hold or self._chat_hold:
            return True
        self._fsm.resume()
        self._anim_timer.start()
        self._move_timer.start()
        self.update()
        return True

    def wake_from_sleep(self) -> bool:
        """Wake from PC sleep hold, a nap, or a click-to-wake sit/sleep pose."""
        if self.wake_from_system_sleep():
            self._napping = False
            return True
        if self._fsm.state == PetState.SIT and self._fsm.sit_until_click:
            self._fsm.wake_from_sit()
            if not self._motion_paused and not self._menu_hold and not self._chat_hold:
                self._anim_timer.start()
                self._move_timer.start()
            self._napping = False
            self.update()
            return True
        return False

    @property
    def napping(self) -> bool:
        """True while the pet is dozing from a quiet desk."""
        return self._napping

    def begin_nap(self) -> bool:
        """Sit and doze until the user clicks or the desk becomes active again."""
        if self._napping:
            return True
        if (
            not self.isVisible()
            or self._is_dragging
            or self._motion_paused
            or self._menu_hold
            or self._chat_hold
            or self._system_sleep_hold
            or self._fsm.state in (PetState.FALLING, PetState.CLIMBING, PetState.DRAGGED)
        ):
            return False
        if self._ecology_active:
            self._cancel_ecology()
        self._napping = True
        self._clear_head_pat()
        self._cursor_sit_active = False
        self._cursor_still_ms = 0
        self._cursor_chase_ms_left = 0
        self._cancel_poke_animation()
        self._fsm.begin_sit(until_click=True)
        self._frame_index = 0
        self._anim_timer.start()
        phrase = get_ambient_phrase("nap")
        if phrase is not None:
            self.show_speech_bubble(phrase, duration_ms=NAP_BUBBLE_MS)
        self.update()
        return True

    def wake_from_nap(self) -> bool:
        """Leave a desk nap and resume normal behavior."""
        if not self._napping:
            return False
        self._hide_speech_bubble()
        woke = self.wake_from_sleep()
        self._napping = False
        return woke

    def can_react_to_typing(self) -> bool:
        """Return whether this pet can show a fast-typing reaction."""
        if (
            not self.isVisible()
            or self._napping
            or self._is_dragging
            or self._motion_paused
            or self._menu_hold
            or self._chat_hold
            or self._system_sleep_hold
        ):
            return False
        return self._fsm.state not in (
            PetState.FALLING,
            PetState.CLIMBING,
            PetState.DRAGGED,
        )

    def react_to_typing(self) -> None:
        """Huff and sit briefly after a sustained burst of typing."""
        if not self.can_react_to_typing():
            return
        phrase = get_ambient_phrase("typing")
        if phrase is not None:
            self.show_speech_bubble(phrase)
        self._cancel_poke_animation()
        now_ms = int(time.monotonic() * 1000)
        self._huff_until_ms = now_ms + TYPING_REACT_SIT_MS
        if get_typing_sweat_enabled():
            self._effort_until_ms = now_ms + TYPING_EFFORT_MS
        self._fsm.begin_sit_for(TYPING_REACT_SIT_MS)
        self._frame_index = 0
        self._anim_timer.start()
        self.update()

    @property
    def ecology_active(self) -> bool:
        return self._ecology_active

    def calm_idle_ms(self, now_ms: int) -> int:
        """Milliseconds in a continuous IDLE/SIT stretch."""
        if self._calm_since_ms <= 0:
            return 0
        return max(0, now_ms - self._calm_since_ms)

    def short_idle_threshold_ms(self) -> int:
        return self._short_idle_threshold_ms

    def ecology_cooldown_until_ms(self) -> int:
        return self._ecology_cooldown_until_ms

    def mark_ecology_cooldown(self, now_ms: int) -> None:
        from pet_idle_ecology import SHORT_IDLE_COOLDOWN_MS

        self._ecology_cooldown_until_ms = now_ms + SHORT_IDLE_COOLDOWN_MS

    def can_play_ecology(self) -> bool:
        if (
            not self.isVisible()
            or self._napping
            or self._is_dragging
            or self._motion_paused
            or self._menu_hold
            or self._chat_hold
            or self._system_sleep_hold
            or self._ecology_active
        ):
            return False
        return self._fsm.state in (PetState.IDLE, PetState.SIT)

    def try_begin_ecology(
        self,
        kind: str,
        *,
        action_names: Sequence[str] | None = None,
        max_duration_ms: int | None = None,
    ) -> bool:
        """Play a named idle-ecology performance."""
        if not self.can_play_ecology():
            return False
        names = tuple(action_names) if action_names else tuple(action_names_for_kind(kind))
        animation = resolve_named_action(self._sprites_dir, names)
        frames: list[QPixmap | None] = []
        durations: list[int] | None = None
        if animation is not None:
            frames = [
                _prepare_sprite(path, self._pet_width, self._pet_height)
                if path.is_file()
                else None
                for path in animation.paths
            ]
            durations = animation.durations_ms
        if not any(frame is not None for frame in frames):
            frames = self._sprites.frames_for_state(PetState.SIT)
            durations = None
        if not any(frame is not None for frame in frames):
            return False

        duration_ms = self._ecology_playback_ms(frames, durations)
        if max_duration_ms is not None:
            duration_ms = min(duration_ms, max_duration_ms)
        phrase = get_ambient_phrase(f"ecology_{kind}")
        if phrase is not None and get_ambient_speech_enabled():
            self.show_speech_bubble(phrase)

        self._cancel_poke_animation()
        self._clear_ecology(emit=False)
        self._fsm.pause()
        self._ecology_active = True
        self._ecology_frames = frames
        self._ecology_durations_ms = durations
        self._frame_index = 0
        self._anim_elapsed_ms = 0
        self._ecology_token += 1
        token = self._ecology_token
        self._fsm.force_state(PetState.SIT)
        self._anim_timer.start()
        QTimer.singleShot(duration_ms, lambda: self._end_ecology(token))
        self.update()
        return True

    def _ecology_playback_ms(
        self,
        frames: list[QPixmap | None],
        durations: list[int] | None,
    ) -> int:
        if durations is not None and len(durations) == len(frames):
            total = sum(durations)
        else:
            total = len(frames) * ANIMATION_INTERVAL_MS
        return max(1_500, min(total, 12_000))

    def _end_ecology(self, token: int) -> None:
        if token != self._ecology_token:
            return
        self._clear_ecology()
        self._fsm.resume()
        self._fsm.force_state(PetState.IDLE)
        now_ms = int(time.monotonic() * 1000)
        self._calm_since_ms = now_ms
        self._short_idle_threshold_ms = random_short_idle_threshold_ms()
        self.update()

    def _clear_ecology(self, *, emit: bool = True) -> None:
        if not self._ecology_active and not self._ecology_frames:
            return
        self._ecology_active = False
        self._ecology_frames = []
        self._ecology_durations_ms = None
        if emit:
            self.update()

    def _cancel_ecology(self) -> None:
        was_active = self._ecology_active
        self._ecology_token += 1
        self._clear_ecology()
        if was_active:
            self._fsm.resume()

    def look_toward(self, cursor_x: int) -> None:
        """Turn idle or resting pets toward the cursor."""
        if self._napping or not self.can_react_to_typing():
            return
        if self._fsm.state not in (PetState.IDLE, PetState.SIT) and not self._poke_anim_active:
            return
        direction = facing_for_cursor(
            self.frameGeometry().center().x(),
            cursor_x,
            self._fsm.direction,
        )
        if direction == self._fsm.direction:
            return
        self._fsm.set_direction(direction)
        self.update()

    def notice_action(self, kind: str) -> None:
        """Play a short in-place reaction to a key, click, wheel, or mouse gesture."""
        if not self.can_react_to_typing():
            return
        if int(time.monotonic() * 1000) < self._huff_until_ms:
            return
        if self._fsm.state == PetState.SIT and self._fsm.sit_until_click:
            self.wake_from_sleep()
        if kind == "click":
            phrase = get_ambient_phrase("poke") if random.random() < 0.22 else None
            if phrase is not None:
                self.show_speech_bubble(phrase)
        duration_ms = {
            "key": 520,
            "click": 700,
            "wheel": 520,
            "mouse": 420,
        }.get(kind, 520)
        self._play_attention(duration_ms)

    def _play_attention(self, duration_ms: int) -> None:
        """Cycle walk frames in place so the pet notices without leaving its ledge."""
        if self._motion_paused or self._menu_hold or self._chat_hold:
            return
        now_ms = int(time.monotonic() * 1000)
        self._attention_until_ms = now_ms + min(ATTENTION_SQUASH_MS, duration_ms)
        if self._poke_anim_active and self._fsm.state == PetState.WALKING:
            self._poke_anim_token += 1
            token = self._poke_anim_token
            QTimer.singleShot(duration_ms, lambda: self._end_poke_animation(token))
            self.update()
            return
        self._poke_anim_active = True
        self._frame_index = 0
        self._fsm.force_state(PetState.WALKING)
        self._anim_timer.start()
        self._poke_anim_token += 1
        token = self._poke_anim_token
        QTimer.singleShot(duration_ms, lambda: self._end_poke_animation(token))
        self.update()

    def reset_to_corner(self) -> None:
        """Move this pet to the lower-right of the primary screen."""
        if self._is_dragging:
            return
        self._clear_head_pat()
        if self._napping:
            self.wake_from_nap()
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            self._play_area = screen.availableGeometry()
        else:
            self._refresh_play_area()
        gap = 12
        x = (
            self._play_area.right()
            - self._pet_width
            - gap
            - self._pet_index * (self._pet_width // 2 + gap)
        )
        y = self._play_area.bottom() - self._pet_height + 1
        self.move(self._clamp_x(x), self._clamp_y(y))
        if self._system_sleep_hold:
            self.update()
            return
        if self._motion_paused or self._menu_hold or self._chat_hold:
            self._snap_to_nearest_support()
            self._fsm.pause()
            self._fsm.begin_sit()
            self.update()
            return
        self._fsm.resume()
        self._rebuild_surfaces_from_cache()
        if self._is_on_support():
            self._active_ledge = self._surfaces.find_ledge_at(self.pos().x(), self.pos().y())
            self._fsm.begin_walking()
        else:
            self._active_ledge = None
            self._fsm.force_state(PetState.FALLING)
        self._anim_timer.start()
        self._move_timer.start()
        self.update()

    def _clear_head_pat(self) -> None:
        self._pat_zone = None
        self._patting = False
        self._pat_dx = 0
        self._pat_dy = 0

    def _finish_head_pat(self) -> None:
        self._clear_head_pat()
        phrase = get_ambient_phrase("pat")
        if phrase is not None:
            self.show_speech_bubble(phrase)
        if not self._motion_paused and not self._menu_hold and not self._chat_hold:
            self._fsm.begin_sit_for(POKE_SIT_DURATION_MS)
            self._frame_index = 0
            self._anim_timer.start()
        self.update()

    def _finish_cheek_pat(self) -> None:
        self._clear_head_pat()
        phrase = get_ambient_phrase("cheek")
        if phrase is not None:
            self.show_speech_bubble(phrase)
        self._play_attention(ATTENTION_SQUASH_MS)
        self.update()

    def _enter_motion_pause(self) -> None:
        """Stop movement and sit still; dragging remains available."""
        self._hide_speech_bubble()
        self._fall_timer.stop()
        self._anim_timer.stop()
        self._move_timer.stop()

        if self._is_dragging:
            return

        self._cursor_sit_active = False
        self._cursor_still_ms = 0
        self._cursor_chase_ms_left = 0
        self._climb_ledge = None
        self._idle_chase_accum_ms = 0
        self._snap_to_nearest_support()
        self._fsm.pause()
        self._fsm.begin_sit()
        self._frame_index = 0
        self.update()

    def _leave_motion_pause(self) -> None:
        if self._menu_hold or self._chat_hold:
            return
        self._fsm.resume()
        self._anim_timer.start()
        self._move_timer.start()
        self.update()

    def _snap_to_nearest_support(self) -> None:
        """Move the pet onto the current ledge or the screen floor."""
        self._refresh_play_area()
        if self._surface_coordinator is not None:
            self._surface_coordinator.rebuild_pet(self)
        else:
            self._surfaces.refresh(self._play_area, self._exclude_hwnds)
        pos = self.pos()
        ledge = self._surfaces.find_ledge_at(pos.x(), pos.y())
        if ledge is None:
            floor = self._surfaces.floor_ledge(self._play_area)
            self._active_ledge = floor
            self.move(self._clamp_x(pos.x()), self._clamp_y(floor.stand_y))
            return
        self._active_ledge = ledge
        self.move(self._clamp_x(pos.x()), self._clamp_y(ledge.stand_y))

    def _finish_drag_while_paused(self) -> None:
        """Land after a manual drag while reduce-motion pause is active."""
        self._snap_to_nearest_support()
        self._fsm.pause()
        self._fsm.begin_sit()
        self._frame_index = 0
        self._fall_timer.stop()
        self._anim_timer.stop()
        self._move_timer.stop()
        self.update()

    def apply_peer_nudge(self, dx: int) -> None:
        """Shift horizontally when bumped by another pet on the same ledge."""
        if self._fsm.state in (PetState.DRAGGED, PetState.FALLING, PetState.CLIMBING):
            return

        pos = self.pos()
        ledge = self._active_ledge or self._surfaces.find_ledge_at(pos.x(), pos.y())
        if ledge is None:
            return

        new_x = self._clamp_x(pos.x() + dx)
        new_x = max(ledge.left, min(new_x, ledge.max_pet_x()))
        self.move(new_x, self._clamp_y(ledge.stand_y))

    # ------------------------------------------------------------------
    # Window setup
    # ------------------------------------------------------------------

    def _setup_window(self) -> None:
        self.setFixedSize(self._pet_width, self._pet_height)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setAutoFillBackground(False)
        self.setStyleSheet("background: transparent;")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )

    def _setup_timers(self) -> None:
        self._anim_timer = QTimer(self)
        self._anim_timer.setInterval(ANIMATION_INTERVAL_MS)
        self._anim_timer.timeout.connect(self._on_animation_tick)
        self._anim_timer.start()

        self._fall_timer = QTimer(self)
        self._fall_timer.setInterval(get_move_tick_ms())
        self._fall_timer.timeout.connect(self._on_fall_tick)

        self._move_timer = QTimer(self)
        self._move_timer.setInterval(get_move_tick_ms())
        self._move_timer.timeout.connect(self._on_movement_tick)
        self._move_timer.start()

        if self._surface_coordinator is None:
            from settings.core import SURFACE_REFRESH_MS

            self._surface_timer = QTimer(self)
            self._surface_timer.setInterval(SURFACE_REFRESH_MS)
            self._surface_timer.timeout.connect(self._refresh_surfaces)
            self._surface_timer.start()

        self._ambient_timer = QTimer(self)
        self._ambient_timer.setSingleShot(True)
        self._ambient_timer.timeout.connect(self._on_ambient_timer)
        self._schedule_ambient_speech()

    def _schedule_ambient_speech(self) -> None:
        if not get_ambient_speech_enabled():
            return
        delay = random.randint(
            AMBIENT_SPEECH_INTERVAL_MIN_MS,
            AMBIENT_SPEECH_INTERVAL_MAX_MS,
        )
        self._ambient_timer.start(delay)

    def _on_ambient_timer(self) -> None:
        self.try_ambient_speech()
        self._schedule_ambient_speech()

    def _place_on_floor(self) -> None:
        self._refresh_play_area()
        x = self._play_area.left() + int(
            (self._play_area.width() - self._pet_width) * self._start_fraction
        )
        x = self._clamp_x(x)
        y = self._play_area.bottom() - self._pet_height + 1
        self.move(x, y)

    def _refresh_play_area(self) -> None:
        """Use available geometry so the pet rests above the taskbar/dock."""
        self._refresh_play_area_at(None)

    def _refresh_play_area_at(self, global_point: QPoint | None) -> None:
        """Pick the play area for *global_point* or the pet's current position."""
        if (
            global_point is None
            and self._fsm.state in (PetState.FALLING, PetState.CLIMBING)
            and self._play_area.isValid()
        ):
            # Keep the current monitor while airborne so corner probes do not
            # hop to an adjacent display and teleport the pet off-screen.
            return

        screen: QScreen | None = None
        if global_point is not None:
            screen = QGuiApplication.screenAt(global_point)

        if screen is None:
            probe = self._pet_screen_probe()
            screen = QGuiApplication.screenAt(probe)
            if screen is None:
                frame = self.frameGeometry()
                screen = QGuiApplication.screenAt(frame.topLeft())
            if screen is None:
                screen = self._nearest_screen(probe)
            if screen is None:
                screen = QGuiApplication.primaryScreen()

        if screen is None:
            self._play_area = QRect(0, 0, 1920, 1080)
            return
        self._play_area = screen.availableGeometry()

    def _pet_screen_probe(self) -> QPoint:
        """Return a screen point that stays on the pet's current display."""
        frame = self.frameGeometry()
        return QPoint(
            frame.left() + self._pet_width // 2,
            frame.top() + self._pet_height - 1,
        )

    def _nearest_screen(self, point: QPoint) -> QScreen | None:
        """Return the screen whose bounds are closest to *point*."""
        screens = QGuiApplication.screens()
        if not screens:
            return None
        best: QScreen | None = None
        best_dist = float("inf")
        for screen in screens:
            geo = screen.availableGeometry()
            dx = 0
            if point.x() < geo.left():
                dx = geo.left() - point.x()
            elif point.x() > geo.right():
                dx = point.x() - geo.right()
            dy = 0
            if point.y() < geo.top():
                dy = geo.top() - point.y()
            elif point.y() > geo.bottom():
                dy = point.y() - geo.bottom()
            dist = dx * dx + dy * dy
            if dist < best_dist:
                best_dist = dist
                best = screen
        return best

    def _min_pet_x(self) -> int:
        return self._play_area.left()

    def _max_pet_x(self) -> int:
        return self._play_area.right() - self._pet_width + 1

    def _clamp_x(self, x: int) -> int:
        return max(self._min_pet_x(), min(x, self._max_pet_x()))

    def _min_pet_y(self) -> int:
        return self._play_area.top()

    def _max_pet_y(self) -> int:
        return self._play_area.bottom() - self._pet_height + 1

    def _clamp_y(self, y: int) -> int:
        return max(self._min_pet_y(), min(y, self._max_pet_y()))

    def _clamp_y_during_fall(self, y: int) -> int:
        """Allow falling in from above the play area; only cap the bottom edge."""
        return min(y, self._max_pet_y())

    def _clamp_position(self, x: int, y: int) -> tuple[int, int]:
        return self._clamp_x(x), self._clamp_y(y)

    def _clamp_x_on_ledge(self, x: int, ledge: HorizontalLedge) -> int:
        """Clamp *x* to both the screen and a horizontal ledge."""
        return self._clamp_x(max(ledge.left, min(x, ledge.max_pet_x())))

    def rebuild_surfaces_from_cache(self, windows: list[WindowRect]) -> None:
        """Rebuild ledges from a shared window scan and sync pet support."""
        self._refresh_play_area()
        self._surfaces.rebuild_ledges(self._play_area, windows)
        self._after_surface_rebuild()

    def _refresh_surfaces(self) -> None:
        if self._surface_coordinator is not None:
            self._surface_coordinator.refresh()
            return
        self._refresh_play_area()
        self._surfaces.refresh(self._play_area, self._exclude_hwnds)
        self._after_surface_rebuild()

    def _rebuild_surfaces_from_cache(self) -> None:
        if self._surface_coordinator is not None:
            self._surface_coordinator.rebuild_pet(self)
            return
        self._refresh_surfaces()

    def _after_surface_rebuild(self) -> None:
        if not self._is_dragging and self._fsm.state not in (
            PetState.CLIMBING,
            PetState.FALLING,
        ):
            pos = self.pos()
            clamped_x, clamped_y = self._clamp_position(pos.x(), pos.y())
            if clamped_x != pos.x() or clamped_y != pos.y():
                self.move(clamped_x, clamped_y)
        if not self._is_dragging:
            self._sync_support()

    def _sync_support(self) -> None:
        """Keep ledge state in sync; fall when the pet has no surface beneath it."""
        if self._fsm.state in (
            PetState.FALLING,
            PetState.DRAGGED,
            PetState.CLIMBING,
        ):
            return

        pos = self.pos()
        ledge = self._surfaces.find_ledge_at(pos.x(), pos.y())
        if ledge is not None:
            top_zone = self._play_area.top() + TOP_PERCH_MARGIN_PX
            if ledge.ledge_id != "screen" and ledge.stand_y < top_zone:
                self._active_ledge = None
                self._start_fall()
                return
            self._active_ledge = ledge
            if self._fsm.state in (PetState.SIT, PetState.IDLE):
                stand_y = self._clamp_y(ledge.stand_y)
                if pos.y() != stand_y:
                    self.move(self._clamp_x(pos.x()), stand_y)
                return
            return

        self._active_ledge = None
        self._start_fall()

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802
        super().showEvent(event)
        self._exclude_hwnds.add(int(self.winId()))
        self._refresh_surfaces()
        self._active_ledge = self._surfaces.floor_ledge(self._play_area)
        self._apply_click_through()

    def _apply_click_through(self) -> None:
        """Make the window ignore mouse hits when click-through is on."""
        if sys.platform == "win32":
            import ctypes

            hwnd = int(self.winId())
            gwl_exstyle = -20
            ws_ex_transparent = 0x00000020
            style = ctypes.windll.user32.GetWindowLongW(hwnd, gwl_exstyle)
            if self._click_through:
                style |= ws_ex_transparent
            else:
                style &= ~ws_ex_transparent
            ctypes.windll.user32.SetWindowLongW(hwnd, gwl_exstyle, style)
        else:
            self.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents,
                self._click_through,
            )

    # ------------------------------------------------------------------
    # State machine callbacks
    # ------------------------------------------------------------------

    def _invalidate_sprite_display_cache(self) -> None:
        """Drop cached flip/mask state after sprites or animation change."""
        self._applied_sprite_mask_key = None
        self._pending_sprite_mask_key = None
        self._pending_sprite_mask_pixmap = None
        self._sprite_mask_sync_scheduled = False
        self._flipped_pixmap_cache.clear()
        self.clearMask()

    def _on_fsm_state_changed(self, old: PetState, new: PetState) -> None:
        now_ms = int(time.monotonic() * 1000)
        if new in (PetState.IDLE, PetState.SIT):
            if old not in (PetState.IDLE, PetState.SIT):
                self._calm_since_ms = now_ms
                self._short_idle_threshold_ms = random_short_idle_threshold_ms()
        else:
            self._calm_since_ms = 0
            if self._ecology_active:
                self._cancel_ecology()
        self._frame_index = 0
        self._anim_elapsed_ms = 0
        self._invalidate_sprite_display_cache()
        if new == PetState.SIT and old != PetState.CHASING_CURSOR:
            self._cursor_sit_active = False
        if new != PetState.CHASING_CURSOR and old == PetState.CHASING_CURSOR:
            self._cursor_chase_ms_left = 0
        if new == PetState.FALLING:
            self._fall_timer.start()
        elif old == PetState.FALLING:
            self._fall_timer.stop()
        self.update()

    # ------------------------------------------------------------------
    # Timers
    # ------------------------------------------------------------------

    def _on_animation_tick(self) -> None:
        if (
            self._motion_paused
            or self._menu_hold
            or self._chat_hold
            or self._fsm.state == PetState.DRAGGED
        ):
            return
        frames = self._active_animation_frames()
        if not frames:
            return
        duration = self._active_frame_duration_ms(frames)
        self._anim_elapsed_ms += ANIMATION_INTERVAL_MS
        if self._anim_elapsed_ms < duration:
            return
        self._anim_elapsed_ms -= duration
        self._frame_index = (self._frame_index + 1) % len(frames)
        self.update()

    def _active_animation_frames(self) -> list[QPixmap | None]:
        if self._ecology_active and self._ecology_frames:
            return self._ecology_frames
        return self._sprites.frames_for_state(self._fsm.state)

    def _active_frame_duration_ms(self, frames: list[QPixmap | None]) -> int:
        if self._ecology_active and self._ecology_durations_ms is not None:
            durations = self._ecology_durations_ms
            if self._frame_index < len(durations):
                return durations[self._frame_index]
        return self._sprites.frame_duration_ms(self._fsm.state, self._frame_index)

    def _on_movement_tick(self) -> None:
        if (
            self._is_dragging
            or self._motion_paused
            or self._menu_hold
            or self._chat_hold
        ):
            return
        if self._entrance_active:
            self._entrance_walk_tick()
            return
        if self._fsm.state == PetState.WALKING:
            if not self._poke_anim_active:
                self._horizontal_walk_tick()
                self._handle_peer_interactions()
        elif self._fsm.state == PetState.CHASING_CURSOR:
            self._cursor_chase_tick()
            self._handle_peer_interactions()
        elif self._fsm.state == PetState.CLIMBING:
            self._climb_tick()
        elif self._fsm.state == PetState.IDLE:
            self._idle_chase_accum_ms += get_move_tick_ms()
            if self._idle_chase_accum_ms >= BEHAVIOR_INTERVAL_MS:
                self._idle_chase_accum_ms = 0
                self._maybe_start_cursor_chase()
        elif self._fsm.state == PetState.SIT and self._cursor_sit_active:
            self._monitor_cursor_sit()

    def _entrance_walk_tick(self) -> None:
        pos = self.pos()
        step = get_effective_walk_speed_px() * self._fsm.direction
        new_x = pos.x() + step
        target = self._entrance_target_x
        if (self._fsm.direction > 0 and new_x >= target) or (
            self._fsm.direction < 0 and new_x <= target
        ):
            self.move(self._clamp_x(target), pos.y())
            self._finish_startup_entrance()
            return
        self.move(self._clamp_x(new_x), pos.y())
        self.update()

    def _finish_startup_entrance(self) -> None:
        self._entrance_active = False
        self._fsm.resume()
        self._fsm.force_state(PetState.IDLE)
        self.update()

    def _horizontal_walk_tick(self) -> None:
        self._move_on_ledge(self._fsm.direction, allow_climb=True)

    def _move_on_ledge(self, direction: int, *, allow_climb: bool) -> None:
        pos = self.pos()
        direction = self._fsm.direction
        new_x = pos.x() + get_effective_walk_speed_px() * direction
        pet_top = pos.y()
        pet_bottom = pos.y() + self._pet_height

        ledge = self._surfaces.find_ledge_at(pos.x(), pos.y())
        if ledge is None:
            self._start_fall()
            return
        self._active_ledge = ledge

        climb = self._surfaces.climb_candidate(
            pos.x(),
            pet_top,
            pet_bottom,
            direction,
            new_x,
            standing_on_hwnd=ledge.hwnd,
        )
        if climb is not None:
            if allow_climb:
                self._start_climb(climb, direction=-1)
            elif self._fsm.state == PetState.CHASING_CURSOR:
                self._end_cursor_chase()
            return

        pet_left_min = ledge.left
        pet_left_max = ledge.max_pet_x()

        if new_x < pet_left_min:
            if ledge.ledge_id != "screen" and direction < 0:
                vertical = self._surfaces.vertical_for_window(ledge.hwnd, "left")
                if vertical is not None:
                    if allow_climb:
                        self._start_climb(vertical, direction=1)
                    elif self._fsm.state == PetState.CHASING_CURSOR:
                        self._end_cursor_chase()
                    return
            if ledge.ledge_id != "screen":
                if not allow_climb:
                    self._end_cursor_chase()
                    return
                # Turn at window ledge ends; falling re-lands on the same perch
                # (find_landing_ledge matches the current surface on the first tick).
                new_x = pet_left_min
                self._fsm.set_direction(1)
                self._fsm.notify_boundary_hit()
            else:
                if not allow_climb:
                    self._end_cursor_chase()
                    return
                new_x = self._min_pet_x()
                self._fsm.set_direction(1)
                self._fsm.notify_boundary_hit()
        elif new_x > pet_left_max:
            if ledge.ledge_id != "screen" and direction > 0:
                vertical = self._surfaces.vertical_for_window(ledge.hwnd, "right")
                if vertical is not None:
                    if allow_climb:
                        self._start_climb(vertical, direction=1)
                    elif self._fsm.state == PetState.CHASING_CURSOR:
                        self._end_cursor_chase()
                    return
            if ledge.ledge_id != "screen":
                if not allow_climb:
                    self._end_cursor_chase()
                    return
                new_x = pet_left_max
                self._fsm.set_direction(-1)
                self._fsm.notify_boundary_hit()
            else:
                if not allow_climb:
                    self._end_cursor_chase()
                    return
                new_x = self._max_pet_x()
                self._fsm.set_direction(-1)
                self._fsm.notify_boundary_hit()

        new_x = self._clamp_x(new_x)
        self.move(new_x, self._clamp_y(ledge.stand_y))

    def _maybe_start_cursor_chase(self) -> None:
        if not self.isVisible() or random.random() >= get_cursor_chase_chance():
            return
        cursor = QCursor.pos()
        if not self._is_cursor_on_same_ledge(cursor):
            return
        pet_center_x = self.pos().x() + self._pet_width // 2
        if abs(cursor.x() - pet_center_x) <= CURSOR_SIT_DISTANCE_PX:
            return
        self._cursor_still_ms = 0
        self._last_cursor_pos = cursor
        self._cursor_chase_ms_left = random.randint(
            CURSOR_CHASE_MIN_MS,
            CURSOR_CHASE_MAX_MS,
        )
        self._fsm.begin_cursor_chase()

    def _cursor_chase_tick(self) -> None:
        self._cursor_chase_ms_left -= get_move_tick_ms()
        if self._cursor_chase_ms_left <= 0:
            self._end_cursor_chase()
            return

        cursor = QCursor.pos()
        if not self._is_cursor_on_same_ledge(cursor):
            self._end_cursor_chase()
            return

        pet_center_x = self.pos().x() + self._pet_width // 2
        dx = cursor.x() - pet_center_x
        self._track_cursor_stillness(cursor)

        if abs(dx) <= CURSOR_SIT_DISTANCE_PX and self._cursor_still_ms >= CURSOR_STILL_MS:
            self._cursor_sit_active = True
            self._fsm.begin_sit()
            return

        direction = 1 if dx > 0 else -1
        if dx == 0:
            direction = self._fsm.direction
        self._fsm.set_direction(direction)
        self._move_on_ledge(direction, allow_climb=False)

    def _monitor_cursor_sit(self) -> None:
        cursor = QCursor.pos()
        if not self._is_cursor_on_same_ledge(cursor):
            self._cursor_sit_active = False
            self._fsm.resume()
            self._fsm.force_state(PetState.IDLE)
            return

        self._track_cursor_stillness(cursor)
        if self._cursor_still_ms < CURSOR_STILL_MS:
            self._cursor_sit_active = False
            self._cursor_chase_ms_left = random.randint(
                CURSOR_CHASE_MIN_MS,
                CURSOR_CHASE_MAX_MS,
            )
            self._fsm.begin_cursor_chase()
            return

        self._fsm.extend_sit()

    def _end_cursor_chase(self) -> None:
        self._cursor_still_ms = 0
        self._last_cursor_pos = None
        self._cursor_chase_ms_left = 0
        self._fsm.force_state(PetState.IDLE)

    def _is_cursor_on_same_ledge(self, cursor: QPoint) -> bool:
        pos = self.pos()
        ledge = self._active_ledge or self._surfaces.find_ledge_at(pos.x(), pos.y())
        if ledge is None:
            return False

        pet_screen = self._nearest_screen(pos)
        cursor_screen = QGuiApplication.screenAt(cursor)
        if pet_screen is None or cursor_screen != pet_screen:
            return False

        feet_y = pos.y() + self._pet_height
        if abs(cursor.y() - feet_y) > CURSOR_Y_TOLERANCE_PX:
            return False

        cursor_x = cursor.x()
        return ledge.left <= cursor_x <= ledge.right

    def _track_cursor_stillness(self, cursor: QPoint) -> None:
        if self._last_cursor_pos is not None:
            moved_x = abs(cursor.x() - self._last_cursor_pos.x())
            moved_y = abs(cursor.y() - self._last_cursor_pos.y())
            if (
                moved_x <= CURSOR_STILL_TOLERANCE_PX
                and moved_y <= CURSOR_STILL_TOLERANCE_PX
            ):
                self._cursor_still_ms += get_move_tick_ms()
            else:
                self._cursor_still_ms = 0
        self._last_cursor_pos = cursor

    def _nudge_on_ledge(self, dx: int) -> None:
        """Move horizontally while staying on the current ledge."""
        pos = self.pos()
        ledge = self._active_ledge or self._surfaces.find_ledge_at(pos.x(), pos.y())
        if ledge is None:
            return

        new_x = self._clamp_x(pos.x() + dx)
        new_x = max(ledge.left, min(new_x, ledge.max_pet_x()))
        self.move(new_x, self._clamp_y(ledge.stand_y))

    def _handle_peer_interactions(self) -> None:
        """Bump, nudge, and turn around when walking into another pet."""
        if self._fsm.state not in (PetState.WALKING, PetState.CHASING_CURSOR) or not self.isVisible():
            return

        my_rect = self.frameGeometry()
        my_center_x = my_rect.center().x()
        my_y = self.pos().y()

        for peer in self._peer_pets:
            if not peer.isVisible():
                continue
            if peer._fsm.state in (
                PetState.DRAGGED,
                PetState.FALLING,
                PetState.CLIMBING,
            ):
                continue
            if abs(my_y - peer.pos().y()) > PEER_INTERACTION_Y_TOLERANCE_PX:
                continue

            peer_rect = peer.frameGeometry()
            if not my_rect.intersects(peer_rect):
                continue

            if (
                peer._fsm.state == PetState.WALKING
                and self._pet_index >= peer._pet_index
            ):
                continue
            if (
                peer._fsm.state == PetState.CHASING_CURSOR
                and self._fsm.state == PetState.CHASING_CURSOR
                and self._pet_index >= peer._pet_index
            ):
                continue

            peer_center_x = peer_rect.center().x()
            dx = my_center_x - peer_center_x
            if dx == 0:
                dx = self._fsm.direction
            nudge = PEER_NUDGE_PX if dx > 0 else -PEER_NUDGE_PX

            self._nudge_on_ledge(nudge)
            peer.apply_peer_nudge(-nudge)
            maybe_peer_greeting(self, peer)
            self.try_ambient_speech("bump")
            self._fsm.flip_direction()
            if self._fsm.state == PetState.CHASING_CURSOR:
                self._end_cursor_chase()
                return

            if peer._fsm.state == PetState.WALKING:
                peer._fsm.flip_direction()
            elif peer._fsm.state == PetState.CHASING_CURSOR:
                peer._end_cursor_chase()
            elif (
                peer._fsm.state in (PetState.IDLE, PetState.SIT)
                and random.random() < PEER_SIT_ON_BUMP_CHANCE
            ):
                self._fsm.begin_sit()

            break

    def _climb_tick(self) -> None:
        climb = self._climb_ledge
        if climb is None:
            self._start_fall()
            return

        pos = self.pos()
        pet_x = self._clamp_x(climb.pet_x())

        if self._climb_direction < 0:
            new_y = max(pos.y() - get_effective_climb_speed_px(), self._min_pet_y())
            climb_top = max(climb.top, self._play_area.top())
            if new_y <= climb_top - self._pet_height + 8:
                top_ledge = self._horizontal_ledge_for_hwnd(climb.hwnd)
                if top_ledge is None:
                    self._start_fall()
                    return
                self._active_ledge = top_ledge
                land_x = self._clamp_x(
                    max(
                        top_ledge.left,
                        min(pet_x, top_ledge.max_pet_x()),
                    )
                )
                self.move(land_x, self._clamp_y(top_ledge.stand_y))
                self._climb_ledge = None
                self._fsm.begin_walking()
            elif new_y <= self._min_pet_y():
                self.move(pet_x, self._min_pet_y())
                self._climb_ledge = None
                self._start_fall()
            else:
                self.move(pet_x, new_y)
            return

        new_y = pos.y() + get_effective_climb_speed_px()
        if new_y + self._pet_height >= climb.bottom - 4:
            floor = self._surfaces.floor_ledge(self._play_area)
            self._active_ledge = floor
            land_x = self._clamp_x(
                max(floor.left, min(pet_x, floor.max_pet_x()))
            )
            self.move(land_x, self._clamp_y(floor.stand_y))
            self._climb_ledge = None
            self._fsm.begin_walking()
        else:
            self.move(pet_x, new_y)

    def _horizontal_ledge_for_hwnd(self, hwnd: int) -> HorizontalLedge | None:
        for ledge in self._surfaces.horizontal_ledges():
            if ledge.hwnd == hwnd:
                return ledge
        return None

    def _start_climb(self, vertical: VerticalLedge, direction: int) -> None:
        self._climb_ledge = vertical
        self._climb_direction = -1 if direction < 0 else 1
        self.move(self._clamp_x(vertical.pet_x()), self.pos().y())
        self._fsm.force_state(PetState.CLIMBING)

    def _start_fall(self) -> None:
        self._was_falling = True
        self._fall_exclude_ledge_id = (
            self._active_ledge.ledge_id if self._active_ledge is not None else None
        )
        self._active_ledge = None
        self._climb_ledge = None
        self._fsm.force_state(PetState.FALLING)

    def _on_fall_tick(self) -> None:
        if self._motion_paused:
            self._enter_motion_pause()
            return
        if self._fsm.state != PetState.FALLING:
            return
        # Ledges are kept fresh by SharedSurfaceCoordinator (see SURFACE_REFRESH_MS).
        pos = self.pos()
        new_y = pos.y() + get_effective_gravity_px()
        next_feet_y = new_y + self._pet_height - 1
        landing = self._surfaces.find_landing_ledge(
            pos.x(),
            pos.y(),
            next_feet_y,
            exclude_ledge_id=self._fall_exclude_ledge_id,
        )
        if landing is not None:
            land_x = self._clamp_x_on_ledge(pos.x(), landing)
            self.move(land_x, self._clamp_y(landing.stand_y))
            self._active_ledge = landing
            self._fall_exclude_ledge_id = None
            self._fall_timer.stop()
            self._fsm.resume()
            self._fsm.begin_walking()
            if self._was_falling:
                self._was_falling = False
                self.try_ambient_speech("land")
        elif next_feet_y >= self._play_area.bottom():
            floor = self._surfaces.floor_ledge(self._play_area)
            land_x = self._clamp_x_on_ledge(pos.x(), floor)
            self.move(land_x, self._clamp_y(floor.stand_y))
            self._active_ledge = floor
            self._fall_exclude_ledge_id = None
            self._fall_timer.stop()
            self._fsm.resume()
            self._fsm.begin_walking()
            if self._was_falling:
                self._was_falling = False
                self.try_ambient_speech("land")
        else:
            self.move(self._clamp_x(pos.x()), self._clamp_y_during_fall(new_y))
            if self._fall_exclude_ledge_id is not None:
                excluded = next(
                    (
                        ledge
                        for ledge in self._surfaces.horizontal_ledges()
                        if ledge.ledge_id == self._fall_exclude_ledge_id
                    ),
                    None,
                )
                if excluded is not None:
                    excluded_feet = excluded.stand_y + self._pet_height - 1
                    if next_feet_y > excluded_feet:
                        self._fall_exclude_ledge_id = None

    def _is_on_support(self) -> bool:
        """Return whether the pet currently rests on a ledge (uses cached ledges)."""
        return self._surfaces.find_ledge_at(self.pos().x(), self.pos().y()) is not None

    # ------------------------------------------------------------------
    # Mouse interaction
    # ------------------------------------------------------------------

    def contextMenuEvent(self, event: QContextMenuEvent) -> None:  # noqa: N802
        if self._click_through:
            return
        event.accept()
        global_pos = event.globalPos()
        # Defer: QMenu must not run a nested loop inside contextMenuEvent (Windows crash).
        QTimer.singleShot(0, lambda pos=global_pos: self._right_click_at(pos))

    def _right_click_at(self, global_pos: QPoint) -> None:
        if self._context_menu_handler is not None:
            self._context_menu_handler(global_pos, self)

    def poke(self) -> None:
        """React to a double-click poke: phrase, brief sit, or walk-in-place."""
        if self._click_through or self._is_dragging:
            return
        if self._menu_hold or self._chat_hold:
            return
        if self.wake_from_sleep():
            return
        if self._fsm.state in (PetState.FALLING, PetState.CLIMBING, PetState.DRAGGED):
            return

        self._drag_pending = False
        self._press_global_pos = None
        self._cancel_poke_animation()

        roll = random.random()
        if roll < 1 / 3:
            self._poke_phrase()
        elif roll < 2 / 3:
            self._poke_sit()
        else:
            self._poke_brief_animation()

    def _poke_phrase(self) -> None:
        if self._speech_bubble is not None and self._speech_bubble.isVisible():
            return
        phrase = get_ambient_phrase("poke")
        if phrase is not None:
            self.show_speech_bubble(phrase)

    def _poke_sit(self) -> None:
        if self._menu_hold or self._chat_hold:
            return
        if self._fsm.state == PetState.SIT:
            self._fsm.extend_sit()
        elif not self._motion_paused:
            self._fsm.begin_sit_for(POKE_SIT_DURATION_MS)
        self._frame_index = 0
        self._anim_timer.start()
        self.update()

    def _poke_brief_animation(self) -> None:
        if self._motion_paused or self._menu_hold or self._chat_hold:
            self._poke_sit()
            return
        self._poke_anim_active = True
        self._frame_index = 0
        self._fsm.force_state(PetState.WALKING)
        self._anim_timer.start()
        self._poke_anim_token += 1
        token = self._poke_anim_token
        QTimer.singleShot(POKE_ANIMATION_MS, lambda: self._end_poke_animation(token))
        self.update()

    def _cancel_poke_animation(self) -> None:
        self._poke_anim_token += 1
        self._poke_anim_active = False

    def _end_poke_animation(self, token: int | None = None) -> None:
        if token is not None and token != self._poke_anim_token:
            return
        if not self._poke_anim_active:
            return
        self._poke_anim_active = False
        if self._fsm.state != PetState.WALKING:
            return
        if self._motion_paused or self._menu_hold or self._chat_hold:
            return
        self._rebuild_surfaces_from_cache()
        if self._is_on_support():
            self._fsm.force_state(PetState.IDLE)
        else:
            self._active_ledge = None
            self._fsm.force_state(PetState.FALLING)
        self.update()

    def _start_drag_at(self, global_pos: QPoint) -> None:
        self._is_dragging = True
        self._drag_pending = False
        self._cursor_sit_active = False
        self._cursor_still_ms = 0
        self._cursor_chase_ms_left = 0
        self._cancel_poke_animation()
        self._drag_offset = global_pos - self.frameGeometry().topLeft()
        self._clear_head_pat()
        self._invalidate_sprite_display_cache()
        self._fsm.pause()
        self._fsm.force_state(PetState.DRAGGED)
        self._fall_timer.stop()
        self._climb_ledge = None
        self.update()

    def mousePressEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.RightButton:
            event.accept()
            return
        if event.button() != Qt.MouseButton.LeftButton:
            return
        if not self._click_through and self.wake_from_sleep():
            event.accept()
            return
        self._drag_pending = True
        self._press_global_pos = event.globalPosition().toPoint()
        self._drag_offset = self._press_global_pos - self.frameGeometry().topLeft()
        height = max(1, self.height())
        self._pat_zone = pointer_hit_zone(event.position().y() / height)
        self._patting = False
        event.accept()

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._click_through:
            return
        if event.button() != Qt.MouseButton.LeftButton:
            return
        self.poke()
        event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if self._drag_pending and not self._is_dragging:
            if self._press_global_pos is not None:
                pos = event.globalPosition().toPoint()
                delta = pos - self._press_global_pos
                travel = delta.manhattanLength()
                if self._pat_zone in ("head", "cheek") and travel < HEAD_PAT_MAX_TRAVEL_PX:
                    if travel >= DRAG_THRESHOLD_PX:
                        self._patting = True
                        self._pat_dx = max(-12, min(12, delta.x() // 3))
                        self._pat_dy = max(-8, min(8, delta.y() // 4))
                        self.update()
                    return
                if travel >= DRAG_THRESHOLD_PX:
                    self._clear_head_pat()
                    self._start_drag_at(self._press_global_pos)
            if not self._is_dragging:
                return
        if not self._is_dragging:
            return
        new_pos = event.globalPosition().toPoint() - self._drag_offset
        self._refresh_play_area_at(new_pos)
        clamped_x, clamped_y = self._clamp_position(new_pos.x(), new_pos.y())
        self.move(clamped_x, clamped_y)
        event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:  # noqa: N802
        if event.button() != Qt.MouseButton.LeftButton:
            return
        if self._patting and not self._is_dragging:
            self._drag_pending = False
            self._press_global_pos = None
            if self._pat_zone == "cheek":
                self._finish_cheek_pat()
            else:
                self._finish_head_pat()
            event.accept()
            return
        if self._drag_pending and not self._is_dragging:
            self._drag_pending = False
            self._press_global_pos = None
            self._clear_head_pat()
            event.accept()
            return
        if not self._is_dragging:
            return
        self._is_dragging = False
        self._drag_pending = False
        self._press_global_pos = None
        if self._motion_paused:
            self._finish_drag_while_paused()
            self.update()
            event.accept()
            return
        self._fsm.resume()
        self._rebuild_surfaces_from_cache()
        if self._is_on_support():
            ledge = self._surfaces.find_ledge_at(self.pos().x(), self.pos().y())
            self._active_ledge = ledge
            self._fsm.begin_walking()
        else:
            self._active_ledge = None
            self._fsm.force_state(PetState.FALLING)
        event.accept()

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def paintEvent(self, event: QPaintEvent) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.fillRect(self.rect(), Qt.GlobalColor.transparent)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
        if self._pat_dx or self._pat_dy:
            painter.translate(self._pat_dx, self._pat_dy)

        now_ms = int(time.monotonic() * 1000)
        attention = now_ms < self._attention_until_ms
        if attention:
            painter.save()
            center_x = self.width() / 2
            center_y = self.height() / 2
            painter.translate(center_x, center_y)
            painter.scale(1.03, 0.97)
            painter.translate(-center_x, -center_y)

        frames = self._active_animation_frames()
        pixmap: QPixmap | None = None
        if frames:
            pixmap = frames[self._frame_index % len(frames)]

        if pixmap is not None and not pixmap.isNull():
            self._paint_sprite(painter, pixmap)
            if not self._is_dragging:
                self._schedule_sprite_mask_sync(self._mask_pixmap_for(pixmap))
        else:
            self._paint_fallback(painter)
            if not self._is_dragging:
                self._schedule_sprite_mask_clear()

        if attention:
            painter.restore()

        if now_ms < self._effort_until_ms and pixmap is not None and not pixmap.isNull():
            self._paint_effort_drops(painter)

        painter.end()

    def _paint_effort_drops(self, painter: QPainter) -> None:
        """Small sweat drops during a typing effort burst."""
        alpha = 200
        if self._effort_until_ms - int(time.monotonic() * 1000) < 600:
            alpha = 120
        color = QColor(120, 190, 255, alpha)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(color))
        w = self.width()
        for cx, cy, radius in (
            (int(w * 0.72), int(self.height() * 0.22), 3),
            (int(w * 0.82), int(self.height() * 0.30), 4),
            (int(w * 0.65), int(self.height() * 0.34), 2),
        ):
            painter.drawEllipse(QPoint(cx, cy), radius, radius + 1)

    def _current_sprite_mask_key(self) -> tuple[PetState, int, int]:
        return (self._fsm.state, self._frame_index, self._fsm.direction)

    def _mask_pixmap_for(self, pixmap: QPixmap) -> QPixmap:
        """Return the pixmap shape used for hit-testing mask generation."""
        if self._fsm.state == PetState.DRAGGED or self._fsm.direction >= 0:
            return pixmap

        cache_key = (self._fsm.state, self._frame_index)
        cached = self._flipped_pixmap_cache.get(cache_key)
        if cached is not None and not cached.isNull():
            return cached

        flipped = QPixmap.fromImage(pixmap.toImage().mirrored(True, False))
        if flipped.isNull():
            return pixmap
        self._flipped_pixmap_cache[cache_key] = flipped
        return flipped

    def _schedule_sprite_mask_sync(self, pixmap: QPixmap) -> None:
        """Queue a native-window mask update outside paint (Windows glitches otherwise)."""
        if self._is_dragging:
            return
        key = self._current_sprite_mask_key()
        if key == self._applied_sprite_mask_key:
            return
        self._pending_sprite_mask_key = key
        self._pending_sprite_mask_pixmap = pixmap
        if self._sprite_mask_sync_scheduled:
            return
        self._sprite_mask_sync_scheduled = True
        QTimer.singleShot(0, self._apply_pending_sprite_mask)

    def _schedule_sprite_mask_clear(self) -> None:
        """Queue clearing the native-window mask outside paint."""
        if self._is_dragging or self._applied_sprite_mask_key is None:
            return
        self._pending_sprite_mask_key = None
        self._pending_sprite_mask_pixmap = None
        if self._sprite_mask_sync_scheduled:
            return
        self._sprite_mask_sync_scheduled = True
        QTimer.singleShot(0, self._apply_pending_sprite_mask)

    def _apply_pending_sprite_mask(self) -> None:
        self._sprite_mask_sync_scheduled = False
        if self._is_dragging:
            self._pending_sprite_mask_key = None
            self._pending_sprite_mask_pixmap = None
            return

        key = self._pending_sprite_mask_key
        pixmap = self._pending_sprite_mask_pixmap
        self._pending_sprite_mask_key = None
        self._pending_sprite_mask_pixmap = None

        if key is None:
            if self._applied_sprite_mask_key is not None:
                self.clearMask()
                self._applied_sprite_mask_key = None
            return

        if key != self._current_sprite_mask_key() or pixmap is None or pixmap.isNull():
            return

        mask = pixmap.createHeuristicMask()
        if mask.isNull():
            return
        self.setMask(mask)
        self._applied_sprite_mask_key = key

    def _paint_sprite(self, painter: QPainter, pixmap: QPixmap) -> None:
        target = QRect(0, 0, self._pet_width, self._pet_height)
        face_left = self._fsm.direction < 0 and self._fsm.state != PetState.DRAGGED
        if face_left:
            painter.save()
            painter.translate(self._pet_width, 0)
            painter.scale(-1, 1)
            painter.drawPixmap(target, pixmap)
            painter.restore()
        else:
            painter.drawPixmap(target, pixmap)

    def _paint_fallback(self, painter: QPainter) -> None:
        """Draw a simple cartoon blob when sprite PNGs are missing."""
        cx, cy = self._pet_width / 2, self._pet_height / 2
        radius = min(self._pet_width, self._pet_height) * 0.38

        body = QColor(self._fallback_body)
        outline = QColor(self._fallback_outline)
        eye_white = QColor(self._fallback_eye)
        pupil = QColor(self._fallback_pupil)

        # Slight squash when falling, stretch when walking, wider when sitting.
        scale_y = 1.0
        scale_x = 1.0
        body_offset_y = 0.0
        if self._fsm.state == PetState.FALLING:
            scale_y = 1.12
        elif self._fsm.state in (PetState.WALKING, PetState.CLIMBING):
            scale_y = 0.95
        elif self._fsm.state == PetState.SIT:
            scale_x = 1.15
            scale_y = 0.72
            body_offset_y = 8.0

        painter.save()
        painter.translate(cx, cy + body_offset_y)
        painter.scale(scale_x, scale_y)

        path = QPainterPath()
        path.addEllipse(QPointF(0, 0), radius, radius * 1.05)
        painter.setPen(QPen(outline, 2))
        painter.setBrush(QBrush(body))
        painter.drawPath(path)

        # Eyes shift with facing direction; half-lidded while sitting.
        eye_dx = 7 * self._fsm.direction
        eye_y = -6
        eye_h = 4 if self._fsm.state == PetState.SIT or self._patting else 7
        for side in (-1, 1):
            ex = side * 10 + eye_dx * 0.3
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(eye_white))
            painter.drawEllipse(QPointF(ex, eye_y), 6, eye_h)
            painter.setBrush(QBrush(pupil))
            pupil_dx = 2 * self._fsm.direction
            painter.drawEllipse(QPointF(ex + pupil_dx, eye_y + 1), 3, 4)

        # Simple feet for walk animation alternation.
        if self._fsm.state in (PetState.WALKING, PetState.CLIMBING):
            painter.setPen(QPen(outline, 2))
            painter.setBrush(QBrush(body))
            step = 4 if self._frame_index % 2 == 0 else -4
            for side in (-1, 1):
                fx = side * 14
                fy = int(radius * 0.75) + (step if side > 0 else -step)
                painter.drawEllipse(QPointF(fx, fy), 5, 4)

        # Grab indicator while dragged.
        if self._fsm.state == PetState.DRAGGED:
            painter.setPen(QPen(outline, 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawArc(int(-radius - 4), int(-radius - 10), 12, 12, 0, 180 * 16)
            painter.drawArc(int(radius - 8), int(-radius - 10), 12, 12, 0, 180 * 16)

        painter.restore()
