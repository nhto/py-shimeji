"""Right-click context menu for a single desktop pet."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PyQt6.QtCore import QPoint
from PyQt6.QtWidgets import QMenu

from config import (
    PET_OPACITY_PERCENT_MAX,
    PET_OPACITY_PERCENT_MIN,
    get_chat_language,
    get_desk_input_react_enabled,
    localized,
)
from i18n.strings import (
    PET_MENU_BEHAVIOR_LABELS,
    PET_MENU_CHANGE_SPRITES_LABELS,
    PET_MENU_DESK_REACT_LABELS,
    PET_MENU_HIDE_LABELS,
    PET_MENU_OPACITY_LABELS,
    PET_MENU_OPACITY_VALUE_LABELS,
    PET_MENU_RESET_POSITION_LABELS,
    PET_MENU_SHOW_LABELS,
)

if TYPE_CHECKING:
    from pet_window import PetWindow
    from tray import SystemTray


def show_pet_context_menu(tray: SystemTray, global_pos: QPoint, pet: PetWindow) -> None:
    """Show a pet-local menu at *global_pos* (non-blocking; safe after contextMenuEvent)."""
    existing = getattr(pet, "_open_context_menu", None)
    if existing is not None:
        existing.close()

    pet.begin_menu_hold()
    menu = _build_pet_context_menu(tray, pet)
    pet._open_context_menu = menu

    def _cleanup() -> None:
        pet._open_context_menu = None
        pet.end_menu_hold()
        menu.deleteLater()

    menu.aboutToHide.connect(_cleanup)
    menu.popup(global_pos)


def _build_pet_context_menu(tray: SystemTray, pet: PetWindow) -> QMenu:
    language = get_chat_language()
    menu = QMenu(pet)
    index = pet.pet_index + 1

    if pet.isVisible():
        hide_action = menu.addAction(localized(PET_MENU_HIDE_LABELS, language).format(index=index))
        hide_action.triggered.connect(lambda: _set_pet_visible(tray, pet, False))
    else:
        show_action = menu.addAction(localized(PET_MENU_SHOW_LABELS, language).format(index=index))
        show_action.triggered.connect(lambda: _set_pet_visible(tray, pet, True))

    menu.addAction(
        localized(PET_MENU_RESET_POSITION_LABELS, language),
        pet.reset_to_corner,
    )
    menu.addAction(
        localized(PET_MENU_CHANGE_SPRITES_LABELS, language),
        lambda: tray.change_pet_sprites(pet),
    )
    menu.addAction(
        localized(PET_MENU_BEHAVIOR_LABELS, language),
        lambda: tray.open_behavior_settings_for_pet(pet),
    )

    opacity_menu = menu.addMenu(localized(PET_MENU_OPACITY_LABELS, language))
    for value in (100, 85, 70, 50):
        if value < PET_OPACITY_PERCENT_MIN or value > PET_OPACITY_PERCENT_MAX:
            continue
        action = opacity_menu.addAction(
            localized(PET_MENU_OPACITY_VALUE_LABELS, language).format(value=value)
        )
        action.setCheckable(True)
        action.blockSignals(True)
        action.setChecked(pet.opacity_percent == value)
        action.blockSignals(False)
        action.triggered.connect(
            lambda checked=False, v=value: pet.set_opacity_percent(v)
        )

    menu.addSeparator()

    desk_action = menu.addAction(localized(PET_MENU_DESK_REACT_LABELS, language))
    desk_action.setCheckable(True)
    desk_action.blockSignals(True)
    desk_action.setChecked(not get_desk_input_react_enabled())
    desk_action.blockSignals(False)
    desk_action.toggled.connect(tray.set_desk_react_paused_from_menu)

    return menu


def _set_pet_visible(tray: SystemTray, pet: PetWindow, visible: bool) -> None:
    from settings.persistence import set_saved_pet_visible

    pet.setVisible(visible)
    set_saved_pet_visible(pet.pet_index, visible)
    tray.refresh_after_pet_visibility_change()