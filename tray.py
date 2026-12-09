"""System tray icon and context menu for the desktop pet."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtGui import QAction, QBrush, QColor, QIcon, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from api_key_dialog import open_preferences_dialog
from behavior_settings_dialog import open_behavior_settings_dialog
from config import (
    FALLBACK_BODY_COLOR,
    FALLBACK_OUTLINE_COLOR,
    MAX_PET_COUNT,
    MIN_PET_COUNT,
    TRAY_BEHAVIOR_LABELS,
    TRAY_BEHAVIOR_SAVED_MESSAGE_LABELS,
    TRAY_CHANGE_SPRITES_LABELS,
    TRAY_CHANGE_PET_NAME_FOR_LABELS,
    TRAY_CHANGE_PET_NAME_LABELS,
    TRAY_CLICK_THROUGH_LABELS,
    TRAY_CLICK_THROUGH_TOOLTIP_LABELS,
    TRAY_HIDE_PET_LABELS,
    TRAY_LAUNCH_MINIMIZED_LABELS,
    TRAY_LAUNCH_MINIMIZED_TOOLTIP_LABELS,
    TRAY_OUTLOOK_CONNECT_FAILED_MESSAGE_LABELS,
    TRAY_OUTLOOK_CONNECT_FAILED_TITLE_LABELS,
    TRAY_OUTLOOK_CONNECT_LABELS,
    TRAY_OUTLOOK_CONNECTED_MESSAGE_LABELS,
    TRAY_OUTLOOK_DISCONNECTED_MESSAGE_LABELS,
    TRAY_OUTLOOK_DISCONNECT_LABELS,
    TRAY_OUTLOOK_MENU_LABELS,
    TRAY_OUTLOOK_SETTINGS_LABELS,
    TRAY_OUTLOOK_SETTINGS_SAVED_MESSAGE_LABELS,
    TRAY_PAUSE_PETS_LABELS,
    TRAY_PAUSE_PETS_TOOLTIP_LABELS,
    TRAY_DESK_REACT_LABELS,
    TRAY_DESK_REACT_TOOLTIP_LABELS,
    TRAY_PREFERENCE_LABELS,
    TRAY_PET_NAME_SAVED_MESSAGE_LABELS,
    TRAY_PREFERENCES_SAVED_MESSAGE_LABELS,
    TRAY_QUIT_LABELS,
    TRAY_RESET_POSITION_LABELS,
    TRAY_RESET_POSITION_TOOLTIP_LABELS,
    TRAY_CHECK_UPDATES_LABELS,
    TRAY_CHECKING_UPDATES_LABELS,
    TRAY_INSTALL_UPDATE_LABELS,
    TRAY_SKIP_UPDATE_LABELS,
    TRAY_UPDATE_AVAILABLE_TITLE_LABELS,
    TRAY_UPDATE_AVAILABLE_MESSAGE_LABELS,
    TRAY_UPDATE_UP_TO_DATE_TITLE_LABELS,
    TRAY_UPDATE_UP_TO_DATE_MESSAGE_LABELS,
    TRAY_UPDATE_CHECK_FAILED_TITLE_LABELS,
    TRAY_UPDATE_CHECK_FAILED_MESSAGE_LABELS,
    TRAY_UPDATE_INSTALLING_MESSAGE_LABELS,
    TRAY_UPDATE_INSTALL_FAILED_MESSAGE_LABELS,
    TRAY_TOOLTIP_VERSION_LABELS,
    TRAY_SHOW_PET_LABELS,
    TRAY_START_WITH_WINDOWS_LABELS,
    TRAY_START_WITH_WINDOWS_TOOLTIP_LABELS,
    TRAY_TOGGLE_ALL_PETS_TOOLTIP_LABELS,
    TRAY_TOOLTIP_OUTLOOK_UNREAD_LABELS,
    TRAY_TOOLTIP_OUTLOOK_UNAVAILABLE_LABELS,
    TRAY_WEATHER_ENABLED_LABELS,
    TRAY_WEATHER_MENU_LABELS,
    TRAY_WEATHER_SETTINGS_LABELS,
    TRAY_WEATHER_SETTINGS_SAVED_MESSAGE_LABELS,
    get_chat_language,
    get_hotkey_binding,
    get_launch_minimized,
    get_outlook_enabled,
    get_pet_name,
    get_pet_sprites_dir,
    get_desk_input_react_enabled,
    get_saved_pet_visible,
    get_saved_pets_paused,
    get_start_with_windows,
    get_weather_enabled,
    localized,
    outlook_integration_available,
    outlook_ui_available,
    set_launch_minimized,
    set_desk_input_react_enabled,
    set_saved_pet_visible,
    set_saved_pets_paused,
    set_start_with_windows,
    set_weather_enabled,
    startup_ui_available,
)
from hotkeys import GlobalHotkeyManager
from outlook_settings_dialog import open_outlook_settings_dialog
from weather_settings_dialog import open_weather_settings_dialog
from pet_name_dialog import open_pet_name_dialog
from pet_window import PetWindow
from surfaces import SharedSurfaceCoordinator
from pet_greeting import trigger_roster_greeting
from sprite_picker_dialog import open_sprite_picker_dialog
from update import UpdateInfo
from update_ui import UpdateController
from version import __version__

if TYPE_CHECKING:
    from display import DisplayChangeWatcher
    from outlook_monitor import OutlookMonitor
    from outlook_status import OutlookStatusManager
    from power_watcher import PowerStateWatcher
    from weather_monitor import WeatherMonitor


def _build_tray_icon() -> QIcon:
    """Use the first pet's idle sprite when available; otherwise draw a fallback blob."""
    from shimeji_pack import preview_sprite_path

    sprite_path = preview_sprite_path(get_pet_sprites_dir(0))
    if sprite_path is not None and sprite_path.is_file():
        icon = QIcon(str(sprite_path))
        if not icon.isNull():
            return icon

    size = 32
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setPen(QPen(QColor(FALLBACK_OUTLINE_COLOR), 2))
    painter.setBrush(QBrush(QColor(FALLBACK_BODY_COLOR)))
    margin = 3
    painter.drawEllipse(margin, margin, size - 2 * margin, size - 2 * margin)
    painter.end()

    return QIcon(pixmap)


class SystemTray:
    """Owns the tray icon and menu for the lifetime of the application."""

    def __init__(
        self,
        app: QApplication,
        pets: list[PetWindow],
        *,
        exclude_hwnds: set[int] | None = None,
        display_watcher: DisplayChangeWatcher | None = None,
        power_watcher: PowerStateWatcher | None = None,
        surface_coordinator: SharedSurfaceCoordinator | None = None,
        outlook_status: OutlookStatusManager | None = None,
        outlook_monitor: OutlookMonitor | None = None,
        weather_monitor: WeatherMonitor | None = None,
    ) -> None:
        self._app = app
        self._pets = pets
        self._exclude_hwnds = exclude_hwnds if exclude_hwnds is not None else set()
        self._display_watcher = display_watcher
        self._power_watcher = power_watcher
        self._surface_coordinator = surface_coordinator
        self._outlook_status = outlook_status
        self._outlook_monitor = outlook_monitor
        self._weather_monitor = weather_monitor
        self._tray = QSystemTrayIcon(_build_tray_icon(), parent=pets[0] if pets else None)
        self._update_tray_tooltip()

        self._visibility_actions: dict[int, QAction] = {}
        self._change_sprites_actions: dict[int, QAction] = {}
        self._change_pet_name_action: QAction | None = None
        self._preferences_action: QAction | None = None
        self._behavior_action: QAction | None = None
        self._outlook_menu: QMenu | None = None
        self._outlook_connect_action: QAction | None = None
        self._outlook_disconnect_action: QAction | None = None
        self._outlook_settings_action: QAction | None = None
        self._weather_menu: QMenu | None = None
        self._weather_enabled_action: QAction | None = None
        self._weather_settings_action: QAction | None = None
        self._pause_pets_action: QAction | None = None
        self._desk_react_pause_action: QAction | None = None
        self._click_through_action: QAction | None = None
        self._reset_position_action: QAction | None = None
        self._start_with_windows_action: QAction | None = None
        self._launch_minimized_action: QAction | None = None
        self._check_updates_action: QAction | None = None
        self._install_update_action: QAction | None = None
        self._skip_update_action: QAction | None = None
        self._quit_action: QAction | None = None
        self._hotkeys = GlobalHotkeyManager(parent=pets[0] if pets else None)
        self._updates = UpdateController(self)
        self._quit_in_progress = False

        self._menu = self._build_menu()
        self._menu_host_pet: PetWindow | None = None
        self._menu.aboutToHide.connect(self._on_menu_closed)
        self._tray.setContextMenu(self._menu)
        self._tray.show()

        self._apply_menu_language()
        self._setup_hotkeys()
        if self._outlook_status is not None:
            self._outlook_status.status_changed.connect(self._on_outlook_status_changed)
            self._outlook_status.unread_count_changed.connect(self._on_outlook_unread_changed)

        if self._updates.enabled:
            from PyQt6.QtCore import QTimer

            QTimer.singleShot(8_000, self._updates.maybe_check_on_startup)

    @staticmethod
    def _hotkey_hint(action: str) -> str:
        binding = get_hotkey_binding(action)
        return f" ({binding})" if binding else ""

    def _action_text_with_hotkey(self, text: str, action: str) -> str:
        """Append a visible shortcut suffix for tray menu items."""
        return text + self._hotkey_hint(action)

    def _setup_hotkeys(self) -> None:
        self._hotkeys.register("toggle_pause", self.toggle_motion_paused)
        self._hotkeys.register("toggle_click_through", self.toggle_click_through)
        self._hotkeys.register("toggle_pets_visible", self.toggle_all_pets_visible)
        self._hotkeys.reload()

    def _build_menu(self) -> QMenu:
        menu = QMenu()
        self._visibility_actions.clear()
        self._change_sprites_actions.clear()

        for index, pet in enumerate(self._pets, start=1):
            visible = pet.isVisible()
            action = QAction("", menu)
            action.setCheckable(True)
            action.setChecked(visible)
            action.toggled.connect(self._make_visibility_toggle(pet, action, index))
            menu.addAction(action)
            self._visibility_actions[index] = action

        if self._pets:
            menu.addSeparator()
            for index, pet in enumerate(self._pets, start=1):
                change_action = QAction("", menu)
                change_action.triggered.connect(
                    self._make_change_sprites_handler(pet, index)
                )
                menu.addAction(change_action)
                self._change_sprites_actions[index] = change_action

        menu.addSeparator()

        self._change_pet_name_action = QAction("", menu)
        self._change_pet_name_action.triggered.connect(self._open_pet_name_dialog)
        menu.addAction(self._change_pet_name_action)

        self._preferences_action = QAction("", menu)
        self._preferences_action.triggered.connect(self._open_preferences)
        menu.addAction(self._preferences_action)

        self._behavior_action = QAction("", menu)
        self._behavior_action.triggered.connect(self._open_behavior_settings)
        menu.addAction(self._behavior_action)

        if outlook_ui_available() and self._outlook_status is not None:
            menu.addSeparator()
            self._outlook_menu = menu.addMenu("")
            self._outlook_connect_action = self._outlook_menu.addAction("")
            self._outlook_connect_action.triggered.connect(self._connect_outlook)
            self._outlook_disconnect_action = self._outlook_menu.addAction("")
            self._outlook_disconnect_action.triggered.connect(self._disconnect_outlook)
            self._outlook_settings_action = self._outlook_menu.addAction("")
            self._outlook_settings_action.triggered.connect(self._open_outlook_settings)

        menu.addSeparator()
        self._weather_menu = menu.addMenu("")
        self._weather_enabled_action = self._weather_menu.addAction("")
        self._weather_enabled_action.setCheckable(True)
        self._weather_enabled_action.setChecked(get_weather_enabled())
        self._weather_enabled_action.toggled.connect(self._set_weather_enabled)
        self._weather_settings_action = self._weather_menu.addAction("")
        self._weather_settings_action.triggered.connect(self._open_weather_settings)

        menu.addSeparator()

        self._pause_pets_action = QAction("", menu)
        self._pause_pets_action.setCheckable(True)
        self._pause_pets_action.setChecked(get_saved_pets_paused())
        self._pause_pets_action.toggled.connect(self._set_motion_paused)
        menu.addAction(self._pause_pets_action)

        self._desk_react_pause_action = QAction("", menu)
        self._desk_react_pause_action.setCheckable(True)
        self._desk_react_pause_action.setChecked(not get_desk_input_react_enabled())
        self._desk_react_pause_action.toggled.connect(self._set_desk_react_paused)
        menu.addAction(self._desk_react_pause_action)

        self._click_through_action = QAction("", menu)
        self._click_through_action.setCheckable(True)
        self._click_through_action.setChecked(False)
        self._click_through_action.toggled.connect(self._set_click_through)
        menu.addAction(self._click_through_action)

        self._reset_position_action = QAction("", menu)
        self._reset_position_action.triggered.connect(self._reset_pet_positions)
        menu.addAction(self._reset_position_action)

        if startup_ui_available():
            menu.addSeparator()
            self._start_with_windows_action = QAction("", menu)
            self._start_with_windows_action.setCheckable(True)
            self._start_with_windows_action.setChecked(get_start_with_windows())
            self._start_with_windows_action.toggled.connect(self._set_start_with_windows)
            menu.addAction(self._start_with_windows_action)

            self._launch_minimized_action = QAction("", menu)
            self._launch_minimized_action.setCheckable(True)
            self._launch_minimized_action.setChecked(get_launch_minimized())
            self._launch_minimized_action.toggled.connect(self._set_launch_minimized)
            menu.addAction(self._launch_minimized_action)

        menu.addSeparator()

        if self._updates.enabled:
            self._check_updates_action = QAction("", menu)
            self._check_updates_action.triggered.connect(self._check_for_updates)
            menu.addAction(self._check_updates_action)

            self._install_update_action = QAction("", menu)
            self._install_update_action.triggered.connect(self._install_update)
            menu.addAction(self._install_update_action)

            self._skip_update_action = QAction("", menu)
            self._skip_update_action.triggered.connect(self._skip_update)
            menu.addAction(self._skip_update_action)

            menu.addSeparator()

        self._quit_action = QAction("", menu)
        self._quit_action.triggered.connect(self._quit)
        menu.addAction(self._quit_action)

        return menu

    def _replace_menu(self) -> None:
        old_menu = self._menu
        self._menu = self._build_menu()
        self._menu.aboutToHide.connect(self._on_menu_closed)
        self._tray.setContextMenu(self._menu)
        if old_menu is not None:
            old_menu.deleteLater()

    def show_context_menu(self, global_pos: QPoint, pet: PetWindow | None = None) -> None:
        """Show a pet context menu at a screen position (pet right-click)."""
        if pet is None:
            return
        from pet_context_menu import show_pet_context_menu

        show_pet_context_menu(self, global_pos, pet)

    def _on_menu_closed(self) -> None:
        if self._menu_host_pet is not None:
            self._menu_host_pet.end_menu_hold()
            self._menu_host_pet = None

    def _pet_visibility_label(self, index: int, visible: bool, language: str | None = None) -> str:
        labels = TRAY_HIDE_PET_LABELS if visible else TRAY_SHOW_PET_LABELS
        text = localized(labels, language).format(index=index)
        if index == 1:
            return self._action_text_with_hotkey(text, "toggle_pets_visible")
        return text

    def _apply_menu_language(self, language: str | None = None) -> None:
        lang = language or get_chat_language()

        for index, pet in enumerate(self._pets, start=1):
            action = self._visibility_actions[index]
            action.setText(self._pet_visibility_label(index, pet.isVisible(), lang))
            if index == 1:
                action.setToolTip(localized(TRAY_TOGGLE_ALL_PETS_TOOLTIP_LABELS, lang))
            else:
                action.setToolTip("")

        for index, action in self._change_sprites_actions.items():
            action.setText(
                localized(TRAY_CHANGE_SPRITES_LABELS, lang).format(index=index)
            )

        if self._change_pet_name_action is not None:
            if self._menu_host_pet is not None:
                host_name = get_pet_name(self._menu_host_pet.pet_index)
                self._change_pet_name_action.setText(
                    localized(TRAY_CHANGE_PET_NAME_FOR_LABELS, lang).format(name=host_name)
                )
            else:
                self._change_pet_name_action.setText(
                    localized(TRAY_CHANGE_PET_NAME_LABELS, lang)
                )
        if self._preferences_action is not None:
            self._preferences_action.setText(localized(TRAY_PREFERENCE_LABELS, lang))
        if self._behavior_action is not None:
            self._behavior_action.setText(localized(TRAY_BEHAVIOR_LABELS, lang))
        if self._outlook_menu is not None:
            self._outlook_menu.setTitle(localized(TRAY_OUTLOOK_MENU_LABELS, lang))
        if self._outlook_connect_action is not None:
            self._outlook_connect_action.setText(localized(TRAY_OUTLOOK_CONNECT_LABELS, lang))
        if self._outlook_disconnect_action is not None:
            self._outlook_disconnect_action.setText(
                localized(TRAY_OUTLOOK_DISCONNECT_LABELS, lang)
            )
        if self._outlook_settings_action is not None:
            self._outlook_settings_action.setText(
                localized(TRAY_OUTLOOK_SETTINGS_LABELS, lang)
            )
        if self._weather_menu is not None:
            self._weather_menu.setTitle(localized(TRAY_WEATHER_MENU_LABELS, lang))
        if self._weather_enabled_action is not None:
            self._weather_enabled_action.setText(
                localized(TRAY_WEATHER_ENABLED_LABELS, lang)
            )
        if self._weather_settings_action is not None:
            self._weather_settings_action.setText(
                localized(TRAY_WEATHER_SETTINGS_LABELS, lang)
            )
        if self._pause_pets_action is not None:
            self._pause_pets_action.setText(
                self._action_text_with_hotkey(
                    localized(TRAY_PAUSE_PETS_LABELS, lang), "toggle_pause"
                )
            )
            self._pause_pets_action.setToolTip(
                localized(TRAY_PAUSE_PETS_TOOLTIP_LABELS, lang)
            )
        if self._desk_react_pause_action is not None:
            self._desk_react_pause_action.setText(
                localized(TRAY_DESK_REACT_LABELS, lang)
            )
            self._desk_react_pause_action.setToolTip(
                localized(TRAY_DESK_REACT_TOOLTIP_LABELS, lang)
            )
        if self._click_through_action is not None:
            self._click_through_action.setText(
                self._action_text_with_hotkey(
                    localized(TRAY_CLICK_THROUGH_LABELS, lang), "toggle_click_through"
                )
            )
            self._click_through_action.setToolTip(
                localized(TRAY_CLICK_THROUGH_TOOLTIP_LABELS, lang)
            )
        if self._reset_position_action is not None:
            self._reset_position_action.setText(
                localized(TRAY_RESET_POSITION_LABELS, lang)
            )
            self._reset_position_action.setToolTip(
                localized(TRAY_RESET_POSITION_TOOLTIP_LABELS, lang)
            )
        if self._start_with_windows_action is not None:
            self._start_with_windows_action.setText(
                localized(TRAY_START_WITH_WINDOWS_LABELS, lang)
            )
            self._start_with_windows_action.setToolTip(
                localized(TRAY_START_WITH_WINDOWS_TOOLTIP_LABELS, lang)
            )
        if self._launch_minimized_action is not None:
            self._launch_minimized_action.setText(
                localized(TRAY_LAUNCH_MINIMIZED_LABELS, lang)
            )
            self._launch_minimized_action.setToolTip(
                localized(TRAY_LAUNCH_MINIMIZED_TOOLTIP_LABELS, lang)
            )
        if self._quit_action is not None:
            self._quit_action.setText(localized(TRAY_QUIT_LABELS, lang))
        self.refresh_update_menu_state(language=lang)

    def refresh_update_menu_state(self, language: str | None = None) -> None:
        lang = language or get_chat_language()
        if not self._updates.enabled:
            return

        checking = self._updates.is_checking
        pending = self._updates.pending_update

        if self._check_updates_action is not None:
            label = (
                localized(TRAY_CHECKING_UPDATES_LABELS, lang)
                if checking
                else localized(TRAY_CHECK_UPDATES_LABELS, lang)
            )
            self._check_updates_action.setText(label)
            self._check_updates_action.setEnabled(not checking)

        if self._install_update_action is not None:
            visible = pending is not None and not checking
            self._install_update_action.setVisible(visible)
            if visible and pending is not None:
                self._install_update_action.setText(
                    localized(TRAY_INSTALL_UPDATE_LABELS, lang).format(
                        version=pending.version
                    )
                )

        if self._skip_update_action is not None:
            visible = pending is not None and not checking
            self._skip_update_action.setVisible(visible)
            if visible:
                self._skip_update_action.setText(localized(TRAY_SKIP_UPDATE_LABELS, lang))

    def _refresh_menu_state(self) -> None:
        language = get_chat_language()
        self._apply_menu_language(language)

        for index, pet in enumerate(self._pets, start=1):
            action = self._visibility_actions[index]
            visible = pet.isVisible()
            action.blockSignals(True)
            action.setChecked(visible)
            action.setText(self._pet_visibility_label(index, visible, language))
            action.blockSignals(False)

        if self._click_through_action is not None:
            click_through = bool(self._pets) and all(pet.click_through for pet in self._pets)
            self._click_through_action.blockSignals(True)
            self._click_through_action.setChecked(click_through)
            self._click_through_action.blockSignals(False)

        if self._pause_pets_action is not None:
            motion_paused = bool(self._pets) and all(pet.motion_paused for pet in self._pets)
            self._pause_pets_action.blockSignals(True)
            self._pause_pets_action.setChecked(motion_paused)
            self._pause_pets_action.blockSignals(False)

        if self._desk_react_pause_action is not None:
            self._desk_react_pause_action.blockSignals(True)
            self._desk_react_pause_action.setChecked(not get_desk_input_react_enabled())
            self._desk_react_pause_action.blockSignals(False)

        self._refresh_outlook_menu_state()
        if self._weather_enabled_action is not None:
            self._weather_enabled_action.blockSignals(True)
            self._weather_enabled_action.setChecked(get_weather_enabled())
            self._weather_enabled_action.blockSignals(False)
        if self._start_with_windows_action is not None:
            self._start_with_windows_action.blockSignals(True)
            self._start_with_windows_action.setChecked(get_start_with_windows())
            self._start_with_windows_action.blockSignals(False)
        if self._launch_minimized_action is not None:
            self._launch_minimized_action.blockSignals(True)
            self._launch_minimized_action.setChecked(get_launch_minimized())
            self._launch_minimized_action.blockSignals(False)

    def _refresh_outlook_menu_state(self) -> None:
        if self._outlook_status is None:
            return
        connected = self._outlook_status.is_connected
        if self._outlook_connect_action is not None:
            self._outlook_connect_action.setVisible(not connected)
        if self._outlook_disconnect_action is not None:
            self._outlook_disconnect_action.setVisible(connected)

    def _update_tray_tooltip(self, language: str | None = None) -> None:
        lang = language or get_chat_language()
        if self._outlook_status is not None and self._outlook_status.is_connected:
            self._tray.setToolTip(
                localized(TRAY_TOOLTIP_OUTLOOK_UNREAD_LABELS, lang).format(
                    count=self._outlook_status.unread_count
                )
            )
        elif self._outlook_status is not None and get_outlook_enabled():
            self._tray.setToolTip(
                localized(TRAY_TOOLTIP_OUTLOOK_UNAVAILABLE_LABELS, lang)
            )
        else:
            self._tray.setToolTip(
                localized(TRAY_TOOLTIP_VERSION_LABELS, lang).format(version=__version__)
            )

    def show_update_message(self, kind: str, update: UpdateInfo | None = None) -> None:
        language = get_chat_language()
        if kind == "available" and update is not None:
            self._tray.showMessage(
                localized(TRAY_UPDATE_AVAILABLE_TITLE_LABELS, language),
                localized(TRAY_UPDATE_AVAILABLE_MESSAGE_LABELS, language).format(
                    version=update.version
                ),
                QSystemTrayIcon.MessageIcon.Information,
                10_000,
            )
        elif kind == "up_to_date":
            self._tray.showMessage(
                localized(TRAY_UPDATE_UP_TO_DATE_TITLE_LABELS, language),
                localized(TRAY_UPDATE_UP_TO_DATE_MESSAGE_LABELS, language).format(
                    version=__version__
                ),
                QSystemTrayIcon.MessageIcon.Information,
                6_000,
            )
        elif kind == "check_failed":
            self._tray.showMessage(
                localized(TRAY_UPDATE_CHECK_FAILED_TITLE_LABELS, language),
                localized(TRAY_UPDATE_CHECK_FAILED_MESSAGE_LABELS, language),
                QSystemTrayIcon.MessageIcon.Warning,
                8_000,
            )
        elif kind == "installing":
            self._tray.showMessage(
                "py-shimeji",
                localized(TRAY_UPDATE_INSTALLING_MESSAGE_LABELS, language),
                QSystemTrayIcon.MessageIcon.Information,
                6_000,
            )
        elif kind == "install_failed":
            self._tray.showMessage(
                "py-shimeji",
                localized(TRAY_UPDATE_INSTALL_FAILED_MESSAGE_LABELS, language),
                QSystemTrayIcon.MessageIcon.Warning,
                10_000,
            )

    def show_outlook_tray_message(self, title: str, body: str) -> None:
        self._tray.showMessage(
            title,
            body,
            QSystemTrayIcon.MessageIcon.Information,
            8_000,
        )

    def _on_outlook_status_changed(self) -> None:
        self._refresh_outlook_menu_state()
        self._update_tray_tooltip()

    def _on_outlook_unread_changed(self, _count: int) -> None:
        self._update_tray_tooltip()

    def _make_visibility_toggle(self, pet: PetWindow, action: QAction, index: int):
        def toggle(visible: bool) -> None:
            pet.setVisible(visible)
            set_saved_pet_visible(index - 1, visible)
            language = get_chat_language()
            action.setText(self._pet_visibility_label(index, visible, language))

        return toggle

    def change_pet_sprites(self, pet: PetWindow) -> None:
        result = open_sprite_picker_dialog(
            pet.pet_index + 1,
            pet.sprites_dir,
            parent=self._pets[0] if self._pets else None,
            pet=pet,
        )
        if result is None:
            return
        folder, scale_percent, opacity_percent = result
        pet.reload_sprites(
            folder,
            sprite_scale_percent=scale_percent,
            opacity_percent=opacity_percent,
        )
        if pet.has_sprites:
            pet.show()
        trigger_roster_greeting(self._pets, reason="sprites")

    def _make_change_sprites_handler(self, pet: PetWindow, index: int):
        def change_sprites() -> None:
            self.change_pet_sprites(pet)
            if pet.has_sprites:
                set_saved_pet_visible(index - 1, True)
                action = self._visibility_actions.get(index)
                if action is not None:
                    language = get_chat_language()
                    action.blockSignals(True)
                    action.setChecked(True)
                    action.setText(self._pet_visibility_label(index, True, language))
                    action.blockSignals(False)

        return change_sprites

    def _set_click_through(self, enabled: bool) -> None:
        for pet in self._pets:
            pet.set_click_through(enabled)

    def _reset_pet_positions(self) -> None:
        for pet in self._pets:
            if pet.isVisible():
                pet.reset_to_corner()

    def _set_motion_paused(self, enabled: bool) -> None:
        for pet in self._pets:
            pet.set_motion_paused(enabled)
        set_saved_pets_paused(enabled)

    def _set_desk_react_paused(self, paused: bool) -> None:
        set_desk_input_react_enabled(not paused)

    def set_desk_react_paused_from_menu(self, paused: bool) -> None:
        self._set_desk_react_paused(paused)
        if self._desk_react_pause_action is not None:
            self._desk_react_pause_action.blockSignals(True)
            self._desk_react_pause_action.setChecked(paused)
            self._desk_react_pause_action.blockSignals(False)

    def refresh_after_pet_visibility_change(self) -> None:
        self._refresh_menu_state()

    def show_short_message(self, title: str, message: str, *, timeout_ms: int = 5_000) -> None:
        self._tray.showMessage(
            title,
            message,
            QSystemTrayIcon.MessageIcon.Information,
            timeout_ms,
        )

    def open_behavior_settings_for_pet(self, pet: PetWindow) -> None:
        self._menu_host_pet = pet
        self._open_behavior_settings()

    def toggle_click_through(self) -> None:
        current = bool(self._pets) and all(pet.click_through for pet in self._pets)
        new_state = not current
        self._set_click_through(new_state)
        if self._click_through_action is not None:
            self._click_through_action.blockSignals(True)
            self._click_through_action.setChecked(new_state)
            self._click_through_action.blockSignals(False)

    def toggle_motion_paused(self) -> None:
        current = bool(self._pets) and all(pet.motion_paused for pet in self._pets)
        new_state = not current
        self._set_motion_paused(new_state)
        if self._pause_pets_action is not None:
            self._pause_pets_action.blockSignals(True)
            self._pause_pets_action.setChecked(new_state)
            self._pause_pets_action.blockSignals(False)

    def toggle_all_pets_visible(self) -> None:
        if not self._pets:
            return
        show = not any(pet.isVisible() for pet in self._pets)
        language = get_chat_language()
        for index, pet in enumerate(self._pets, start=1):
            pet.setVisible(show)
            set_saved_pet_visible(index - 1, show)
            action = self._visibility_actions.get(index)
            if action is not None:
                action.blockSignals(True)
                action.setChecked(show)
                action.setText(self._pet_visibility_label(index, show, language))
                action.blockSignals(False)

    def _sync_peer_pets(self) -> None:
        total = len(self._pets)
        for index, pet in enumerate(self._pets):
            pet.set_total_pet_count(total)
            pet.set_peer_pets(
                [other for other_index, other in enumerate(self._pets) if other_index != index]
            )

    def apply_pet_count(self, target: int) -> None:
        """Add or remove pets to match *target* without restarting."""
        target = max(MIN_PET_COUNT, min(MAX_PET_COUNT, target))
        click_through = bool(self._pets) and all(pet.click_through for pet in self._pets)
        motion_paused = bool(self._pets) and all(pet.motion_paused for pet in self._pets)

        while len(self._pets) < target:
            index = len(self._pets)
            pet = PetWindow(
                pet_index=index,
                pet_count=target,
                exclude_hwnds=self._exclude_hwnds,
                sprites_dir=get_pet_sprites_dir(index),
                surface_coordinator=self._surface_coordinator,
            )
            pet.set_click_through(click_through)
            pet.set_motion_paused(motion_paused)
            pet.set_context_menu_handler(self.show_context_menu)
            pet.apply_behavior_settings()
            visible = get_saved_pet_visible(index)
            if visible is None:
                visible = pet.has_sprites
            if visible:
                pet.show()
            self._pets.append(pet)

        while len(self._pets) > target:
            pet = self._pets.pop()
            if self._surface_coordinator is not None:
                self._surface_coordinator.unregister_pet(pet)
            pet.hide()
            pet.deleteLater()

        self._sync_peer_pets()
        if self._surface_coordinator is not None:
            self._surface_coordinator.set_pets(self._pets)
            self._surface_coordinator.refresh()
        if self._display_watcher is not None:
            self._display_watcher.set_pets(self._pets)
        if self._power_watcher is not None:
            self._power_watcher.set_pets(self._pets)
        self._replace_menu()
        self._apply_menu_language()
        trigger_roster_greeting(self._pets, reason="pet_count")

    def _open_pet_name_dialog(self) -> None:
        parent = self._pets[0] if self._pets else None
        pet = self._menu_host_pet or (self._pets[0] if self._pets else None)
        dialog = open_pet_name_dialog(parent, pet=pet)
        if dialog is None or not dialog.settings_changed:
            return

        language = get_chat_language()
        self._apply_menu_language(language)
        self._tray.showMessage(
            "py-shimeji",
            localized(TRAY_PET_NAME_SAVED_MESSAGE_LABELS, language).format(
                name=dialog.saved_name
            ),
            QSystemTrayIcon.MessageIcon.Information,
            5_000,
        )

    def _open_behavior_settings(self) -> None:
        parent = self._pets[0] if self._pets else None
        pet = self._menu_host_pet or (self._pets[0] if self._pets else None)
        dialog = open_behavior_settings_dialog(parent, pet=pet)
        if dialog is None:
            return

        for existing_pet in self._pets:
            existing_pet.apply_behavior_settings()

        if dialog.pet_count != len(self._pets):
            self.apply_pet_count(dialog.pet_count)

        language = get_chat_language()
        self._refresh_menu_state()
        self._tray.showMessage(
            "py-shimeji",
            localized(TRAY_BEHAVIOR_SAVED_MESSAGE_LABELS, language),
            QSystemTrayIcon.MessageIcon.Information,
            5_000,
        )

    def _open_preferences(self) -> None:
        parent = self._pets[0] if self._pets else None
        pet = self._menu_host_pet or (self._pets[0] if self._pets else None)
        if not open_preferences_dialog(parent, pet=pet):
            return

        language = get_chat_language()
        self._refresh_menu_state()
        self._tray.showMessage(
            "py-shimeji",
            localized(TRAY_PREFERENCES_SAVED_MESSAGE_LABELS, language),
            QSystemTrayIcon.MessageIcon.Information,
            5_000,
        )

    def _set_weather_enabled(self, enabled: bool) -> None:
        set_weather_enabled(enabled)
        if self._weather_monitor is None:
            return
        if enabled:
            self._weather_monitor.start()
        else:
            self._weather_monitor.stop()

    def _set_start_with_windows(self, enabled: bool) -> None:
        set_start_with_windows(enabled)

    def _set_launch_minimized(self, enabled: bool) -> None:
        set_launch_minimized(enabled)

    def _open_weather_settings(self) -> None:
        parent = self._pets[0] if self._pets else None
        pet = self._menu_host_pet or (self._pets[0] if self._pets else None)
        accepted = open_weather_settings_dialog(
            parent,
            pet=pet,
            weather_monitor=self._weather_monitor,
        )
        if not accepted:
            return
        language = get_chat_language()
        self._refresh_menu_state()
        self._tray.showMessage(
            "py-shimeji",
            localized(TRAY_WEATHER_SETTINGS_SAVED_MESSAGE_LABELS, language),
            QSystemTrayIcon.MessageIcon.Information,
            5_000,
        )

    def _connect_outlook(self) -> None:
        if self._outlook_status is None:
            return
        language = get_chat_language()
        if self._outlook_status.connect_outlook():
            email = self._outlook_status.email or "(unknown)"
            if self._outlook_monitor is not None:
                self._outlook_monitor.start()
            self._refresh_menu_state()
            self._tray.showMessage(
                "py-shimeji",
                localized(TRAY_OUTLOOK_CONNECTED_MESSAGE_LABELS, language).format(
                    email=email
                ),
                QSystemTrayIcon.MessageIcon.Information,
                5_000,
            )
            return

        self._refresh_menu_state()
        self._tray.showMessage(
            localized(TRAY_OUTLOOK_CONNECT_FAILED_TITLE_LABELS, language),
            localized(TRAY_OUTLOOK_CONNECT_FAILED_MESSAGE_LABELS, language),
            QSystemTrayIcon.MessageIcon.Warning,
            8_000,
        )

    def _disconnect_outlook(self) -> None:
        if self._outlook_status is None:
            return
        if self._outlook_monitor is not None:
            self._outlook_monitor.stop()
        self._outlook_status.disconnect_outlook()
        language = get_chat_language()
        self._refresh_menu_state()
        self._tray.showMessage(
            "py-shimeji",
            localized(TRAY_OUTLOOK_DISCONNECTED_MESSAGE_LABELS, language),
            QSystemTrayIcon.MessageIcon.Information,
            5_000,
        )

    def _open_outlook_settings(self) -> None:
        parent = self._pets[0] if self._pets else None
        pet = self._menu_host_pet or (self._pets[0] if self._pets else None)
        dialog = open_outlook_settings_dialog(
            parent,
            pet=pet,
            outlook_status=self._outlook_status,
            outlook_monitor=self._outlook_monitor,
        )
        if dialog is None:
            return
        language = get_chat_language()
        self._refresh_menu_state()
        self._tray.showMessage(
            "py-shimeji",
            localized(TRAY_OUTLOOK_SETTINGS_SAVED_MESSAGE_LABELS, language),
            QSystemTrayIcon.MessageIcon.Information,
            5_000,
        )

    def _check_for_updates(self) -> None:
        self._updates.check_for_updates(silent=False)

    def _install_update(self) -> None:
        self._updates.install_pending_update()

    def _skip_update(self) -> None:
        self._updates.skip_pending_update()

    def quit_for_update(self) -> None:
        self._quit(immediate=True)

    def _quit(self, *, immediate: bool = False) -> None:
        if (
            not immediate
            and not self._quit_in_progress
        ):
            from settings.behavior import get_quit_farewell_enabled
            from settings.core import QUIT_FAREWELL_MS
            from PyQt6.QtCore import QTimer

            if get_quit_farewell_enabled() and any(pet.isVisible() for pet in self._pets):
                self._quit_in_progress = True
                for pet in self._pets:
                    if pet.isVisible():
                        pet.begin_farewell()
                QTimer.singleShot(QUIT_FAREWELL_MS, lambda: self._quit(immediate=True))
                return

        self._quit_in_progress = False
        self._hotkeys.shutdown()
        if self._weather_monitor is not None:
            self._weather_monitor.shutdown()
        if self._outlook_monitor is not None:
            self._outlook_monitor.shutdown()
        if self._outlook_status is not None:
            self._outlook_status.shutdown()
        self._tray.hide()
        self._app.quit()
