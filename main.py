"""Entry point for the Shimeji desktop pet application."""

from __future__ import annotations

import sys

from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon

from chat_context import clear_chat_context_providers, register_chat_context_provider
from desktop_context import DesktopChatContext
from config import (
    ensure_startup_registry_matches_setting,
    get_outlook_enabled,
    get_pet_sprites_dir,
    get_saved_pet_visible,
    get_saved_pets_paused,
    get_saved_pet_count,
    get_weather_enabled,
    outlook_ui_available,
    should_launch_minimized,
)
from display import DisplayChangeWatcher
from pet_window import PetWindow
from power_watcher import PowerStateWatcher
from pet_life_controller import PetLifeController
from surfaces import SharedSurfaceCoordinator
from tray import SystemTray
from weather_monitor import WeatherMonitor


def main() -> int:
    """Create the Qt application and show the pet windows."""
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)

    # Ensure the global application font has a valid point size.
    # Some platforms/theme setups can default to pointSize -1, which triggers
    # the runtime warning "QFont::setPointSize: Point size <= 0 (-1)".
    font = app.font()
    if font.pointSize() <= 0:
        font.setPointSize(10)
        app.setFont(font)

    exclude_hwnds: set[int] = set()
    pet_count = max(1, get_saved_pet_count())
    surface_coordinator = SharedSurfaceCoordinator(exclude_hwnds)
    pets = [
        PetWindow(
            pet_index=index,
            pet_count=pet_count,
            exclude_hwnds=exclude_hwnds,
            sprites_dir=get_pet_sprites_dir(index),
            surface_coordinator=surface_coordinator,
        )
        for index in range(pet_count)
    ]
    surface_coordinator.set_pets(pets)
    surface_coordinator.refresh()
    for index, pet in enumerate(pets):
        pet.set_peer_pets([other for other_index, other in enumerate(pets) if other_index != index])
        pet.apply_behavior_settings()

    if get_saved_pets_paused():
        for pet in pets:
            pet.set_motion_paused(True)

    ensure_startup_registry_matches_setting()
    launch_minimized = should_launch_minimized()

    for index, pet in enumerate(pets):
        visible = get_saved_pet_visible(index)
        if visible is None:
            visible = pet.has_sprites
        if not launch_minimized and visible:
            pet.show()

    display_watcher = DisplayChangeWatcher(
        pets,
        surface_coordinator=surface_coordinator,
        parent=pets[0] if pets else None,
    )
    power_watcher = PowerStateWatcher(
        pets,
        parent=pets[0] if pets else None,
    )
    life_controller = PetLifeController(pets, parent=pets[0] if pets else None)
    life_controller.start()

    clear_chat_context_providers()
    desktop_context = DesktopChatContext(pets, exclude_hwnds=exclude_hwnds)
    register_chat_context_provider(desktop_context.chat_context)

    weather_monitor = WeatherMonitor(
        pets,
        parent=pets[0] if pets else None,
    )
    register_chat_context_provider(weather_monitor.chat_context)

    outlook_status = None
    outlook_monitor = None
    if outlook_ui_available():
        from outlook_monitor import OutlookMonitor
        from outlook_status import OutlookStatusManager

        outlook_status = OutlookStatusManager(parent=pets[0] if pets else None)
        outlook_monitor = OutlookMonitor(
            pets,
            outlook_status=outlook_status,
            parent=pets[0] if pets else None,
        )
        register_chat_context_provider(outlook_monitor.chat_context)

    if QSystemTrayIcon.isSystemTrayAvailable():
        app.setQuitOnLastWindowClosed(False)
        tray = SystemTray(
            app,
            pets,
            exclude_hwnds=exclude_hwnds,
            display_watcher=display_watcher,
            power_watcher=power_watcher,
            surface_coordinator=surface_coordinator,
            outlook_status=outlook_status,
            outlook_monitor=outlook_monitor,
            weather_monitor=weather_monitor,
        )
        weather_monitor.set_tray_notifier(tray.show_outlook_tray_message)
        if outlook_monitor is not None:
            outlook_monitor.set_tray_notifier(tray.show_outlook_tray_message)
        for pet in pets:
            pet.set_context_menu_handler(tray.show_context_menu)
        if outlook_status is not None and get_outlook_enabled():
            outlook_status.try_restore_connection()
        if outlook_monitor is not None and get_outlook_enabled():
            outlook_monitor.start()
    elif not any(pet.isVisible() for pet in pets):
        return 0

    if get_weather_enabled():
        weather_monitor.start()

    def _shutdown_services() -> None:
        life_controller.shutdown()
        power_watcher.shutdown()
        weather_monitor.shutdown()
        if outlook_monitor is not None:
            outlook_monitor.shutdown()
        if outlook_status is not None:
            outlook_status.shutdown()
        clear_chat_context_providers()

    app.aboutToQuit.connect(_shutdown_services)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
