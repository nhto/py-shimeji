"""Dialog for pet movement, chase, count, and ambient speech settings."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from config import (
    BEHAVIOR_CANCEL_LABELS,
    BEHAVIOR_CHASE_HINT_LABELS,
    BEHAVIOR_CHASE_LABELS,
    BEHAVIOR_DIALOG_INTRO_LABELS,
    BEHAVIOR_DIALOG_TITLE_LABELS,
    BEHAVIOR_AMBIENT_HINT_LABELS,
    BEHAVIOR_AMBIENT_LABELS,
    BEHAVIOR_NAP_HINT_LABELS,
    BEHAVIOR_NAP_LABELS,
    BEHAVIOR_PET_COUNT_HINT_LABELS,
    BEHAVIOR_PET_COUNT_LABELS,
    BEHAVIOR_SAVE_LABELS,
    BEHAVIOR_SPEED_HINT_LABELS,
    BEHAVIOR_SPEED_LABELS,
    BEHAVIOR_SPEED_PERCENT_MAX,
    BEHAVIOR_SPEED_PERCENT_MIN,
    BEHAVIOR_TYPING_HINT_LABELS,
    BEHAVIOR_TYPING_LABELS,
    BEHAVIOR_DESK_REACT_LABELS,
    BEHAVIOR_DESK_REACT_HINT_LABELS,
    BEHAVIOR_ECOLOGY_LABELS,
    BEHAVIOR_ECOLOGY_HINT_LABELS,
    BEHAVIOR_SHORT_IDLE_LABELS,
    BEHAVIOR_LONG_IDLE_LABELS,
    BEHAVIOR_TYPING_SWEAT_LABELS,
    BEHAVIOR_PRESET_LABELS,
    BEHAVIOR_PRESET_CUSTOM_LABELS,
    BEHAVIOR_PRESET_CLASSIC_LABELS,
    BEHAVIOR_PRESET_WORK_LABELS,
    BEHAVIOR_PRESET_CALM_LABELS,
    BEHAVIOR_STARTUP_ENTRANCE_LABELS,
    BEHAVIOR_QUIT_FAREWELL_LABELS,
    BEHAVIOR_GAME_MODE_LABELS,
    BEHAVIOR_GAME_MODE_HINT_LABELS,
    BEHAVIOR_GAME_MODE_CLICK_THROUGH_LABELS,
    CHAT_WINDOW_GAP_PX,
    MAX_PET_COUNT,
    MIN_PET_COUNT,
    get_ambient_speech_enabled,
    get_chat_language,
    get_cursor_chase_chance,
    get_desk_input_react_enabled,
    get_idle_ecology_enabled,
    get_long_idle_enabled,
    get_nap_enabled,
    get_saved_pet_count,
    get_quit_farewell_enabled,
    get_saved_behavior_preset,
    get_short_idle_enabled,
    get_speed_percent,
    get_startup_entrance_enabled,
    get_typing_react_enabled,
    get_typing_sweat_enabled,
    get_game_mode_enabled,
    get_game_mode_auto_click_through,
    localized,
    set_behavior_settings,
)
from settings.behavior import (
    BEHAVIOR_PRESET_CALM,
    BEHAVIOR_PRESET_CLASSIC,
    BEHAVIOR_PRESET_WORK_BUDDY,
    behavior_preset_fields,
)
from dialog_theme import DIALOG_HINT_STYLE, apply_light_dialog_theme
from pet_window import PetWindow


class BehaviorSettingsDialog(QDialog):
    """Adjust movement speed, cursor chase, pet count, and ambient speech."""

    def __init__(
        self,
        parent: QWidget | None = None,
        pet: PetWindow | None = None,
    ) -> None:
        super().__init__(parent)
        self._pet = pet
        self._positioned = False
        self._ui_language = get_chat_language()
        self._setup_window()
        self._build_ui()
        self._load_values()
        self._apply_language(self._ui_language)

    def _setup_window(self) -> None:
        self.setModal(True)
        self.setMinimumWidth(420)
        apply_light_dialog_theme(self)

    def showEvent(self, event) -> None:  # type: ignore[override]
        super().showEvent(event)
        if not self._positioned:
            self._position_above_pet(self._pet)
            self._positioned = True

    def _position_above_pet(self, pet: PetWindow | None) -> None:
        screen = None
        anchor = pet.frameGeometry().center() if pet is not None and pet.isVisible() else None

        if anchor is not None:
            screen = QGuiApplication.screenAt(anchor)
        if screen is None:
            screen = QGuiApplication.primaryScreen()
        if screen is None:
            return

        available = screen.availableGeometry()
        width = self.width()
        height = self.height()

        if anchor is not None and pet is not None:
            pet_rect = pet.frameGeometry()
            x = pet_rect.center().x() - width // 2
            y = pet_rect.top() - height - CHAT_WINDOW_GAP_PX
        else:
            x = available.center().x() - width // 2
            y = available.center().y() - height // 2

        x = max(available.left(), min(x, available.right() - width + 1))
        y = max(available.top(), min(y, available.bottom() - height + 1))
        self.move(x, y)

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        self._intro = QLabel()
        self._intro.setWordWrap(True)
        layout.addWidget(self._intro)

        preset_row = QHBoxLayout()
        self._preset_label = QLabel()
        preset_row.addWidget(self._preset_label)
        self._preset_combo = QComboBox()
        self._preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        preset_row.addWidget(self._preset_combo, 1)
        layout.addLayout(preset_row)

        self._speed_label = QLabel()
        layout.addWidget(self._speed_label)
        self._speed_slider = QSlider(Qt.Orientation.Horizontal)
        self._speed_slider.setRange(
            BEHAVIOR_SPEED_PERCENT_MIN,
            BEHAVIOR_SPEED_PERCENT_MAX,
        )
        self._speed_slider.valueChanged.connect(self._update_speed_label)
        layout.addWidget(self._speed_slider)
        self._speed_hint = QLabel()
        self._speed_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._speed_hint)

        self._chase_label = QLabel()
        layout.addWidget(self._chase_label)
        self._chase_slider = QSlider(Qt.Orientation.Horizontal)
        self._chase_slider.setRange(0, 100)
        self._chase_slider.valueChanged.connect(self._update_chase_label)
        layout.addWidget(self._chase_slider)
        self._chase_hint = QLabel()
        self._chase_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._chase_hint)

        pet_row = QHBoxLayout()
        self._pet_count_label = QLabel()
        pet_row.addWidget(self._pet_count_label)
        self._pet_count_spin = QSpinBox()
        self._pet_count_spin.setRange(MIN_PET_COUNT, MAX_PET_COUNT)
        pet_row.addWidget(self._pet_count_spin)
        pet_row.addStretch()
        layout.addLayout(pet_row)
        self._pet_count_hint = QLabel()
        self._pet_count_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._pet_count_hint)

        self._ambient_checkbox = QCheckBox()
        layout.addWidget(self._ambient_checkbox)
        self._ambient_hint = QLabel()
        self._ambient_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._ambient_hint)

        self._typing_checkbox = QCheckBox()
        layout.addWidget(self._typing_checkbox)
        self._typing_hint = QLabel()
        self._typing_hint.setWordWrap(True)
        self._typing_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._typing_hint)

        self._nap_checkbox = QCheckBox()
        layout.addWidget(self._nap_checkbox)
        self._nap_hint = QLabel()
        self._nap_hint.setWordWrap(True)
        self._nap_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._nap_hint)

        self._desk_pause_checkbox = QCheckBox()
        layout.addWidget(self._desk_pause_checkbox)
        self._desk_pause_hint = QLabel()
        self._desk_pause_hint.setWordWrap(True)
        self._desk_pause_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._desk_pause_hint)

        self._ecology_checkbox = QCheckBox()
        layout.addWidget(self._ecology_checkbox)
        self._ecology_hint = QLabel()
        self._ecology_hint.setWordWrap(True)
        self._ecology_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._ecology_hint)

        self._short_idle_checkbox = QCheckBox()
        layout.addWidget(self._short_idle_checkbox)
        self._long_idle_checkbox = QCheckBox()
        layout.addWidget(self._long_idle_checkbox)

        self._sweat_checkbox = QCheckBox()
        layout.addWidget(self._sweat_checkbox)

        self._entrance_checkbox = QCheckBox()
        layout.addWidget(self._entrance_checkbox)
        self._farewell_checkbox = QCheckBox()
        layout.addWidget(self._farewell_checkbox)

        self._game_mode_checkbox = QCheckBox()
        layout.addWidget(self._game_mode_checkbox)
        self._game_mode_hint = QLabel()
        self._game_mode_hint.setWordWrap(True)
        self._game_mode_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._game_mode_hint)
        self._game_mode_click_through_checkbox = QCheckBox()
        layout.addWidget(self._game_mode_click_through_checkbox)

        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        self._button_box.accepted.connect(self._save_settings)
        self._button_box.rejected.connect(self.reject)
        self._save_button = self._button_box.button(QDialogButtonBox.StandardButton.Save)
        self._cancel_button = self._button_box.button(QDialogButtonBox.StandardButton.Cancel)
        layout.addWidget(self._button_box)

    def _load_values(self) -> None:
        self._rebuild_preset_combo()
        self._speed_slider.setValue(get_speed_percent())
        self._chase_slider.setValue(round(get_cursor_chase_chance() * 100))
        self._pet_count_spin.setValue(get_saved_pet_count())
        self._ambient_checkbox.setChecked(get_ambient_speech_enabled())
        self._typing_checkbox.setChecked(get_typing_react_enabled())
        self._nap_checkbox.setChecked(get_nap_enabled())
        self._desk_pause_checkbox.setChecked(not get_desk_input_react_enabled())
        self._ecology_checkbox.setChecked(get_idle_ecology_enabled())
        self._short_idle_checkbox.setChecked(get_short_idle_enabled())
        self._long_idle_checkbox.setChecked(get_long_idle_enabled())
        self._sweat_checkbox.setChecked(get_typing_sweat_enabled())
        self._entrance_checkbox.setChecked(get_startup_entrance_enabled())
        self._farewell_checkbox.setChecked(get_quit_farewell_enabled())
        self._game_mode_checkbox.setChecked(get_game_mode_enabled())
        self._game_mode_click_through_checkbox.setChecked(
            get_game_mode_auto_click_through()
        )
        self._sync_ecology_children_enabled()
        self._ecology_checkbox.toggled.connect(self._sync_ecology_children_enabled)
        self._game_mode_checkbox.toggled.connect(self._sync_game_mode_children_enabled)
        self._sync_game_mode_children_enabled()
        self._wire_custom_preset_tracking()

    def _update_speed_label(self, value: int) -> None:
        self._speed_label.setText(
            localized(BEHAVIOR_SPEED_LABELS, self._ui_language).format(value=value)
        )

    def _update_chase_label(self, value: int) -> None:
        self._chase_label.setText(
            localized(BEHAVIOR_CHASE_LABELS, self._ui_language).format(value=value)
        )

    def _apply_language(self, language: str) -> None:
        self._ui_language = language
        self.setWindowTitle(localized(BEHAVIOR_DIALOG_TITLE_LABELS, language))
        self._intro.setText(localized(BEHAVIOR_DIALOG_INTRO_LABELS, language))
        self._speed_hint.setText(localized(BEHAVIOR_SPEED_HINT_LABELS, language))
        self._chase_hint.setText(localized(BEHAVIOR_CHASE_HINT_LABELS, language))
        self._pet_count_label.setText(localized(BEHAVIOR_PET_COUNT_LABELS, language))
        self._pet_count_hint.setText(
            localized(BEHAVIOR_PET_COUNT_HINT_LABELS, language).format(
                min=MIN_PET_COUNT,
                max=MAX_PET_COUNT,
            )
        )
        self._ambient_checkbox.setText(localized(BEHAVIOR_AMBIENT_LABELS, language))
        self._ambient_hint.setText(localized(BEHAVIOR_AMBIENT_HINT_LABELS, language))
        self._typing_checkbox.setText(localized(BEHAVIOR_TYPING_LABELS, language))
        self._typing_hint.setText(localized(BEHAVIOR_TYPING_HINT_LABELS, language))
        self._nap_checkbox.setText(localized(BEHAVIOR_NAP_LABELS, language))
        self._nap_hint.setText(localized(BEHAVIOR_NAP_HINT_LABELS, language))
        self._desk_pause_checkbox.setText(localized(BEHAVIOR_DESK_REACT_LABELS, language))
        self._desk_pause_hint.setText(localized(BEHAVIOR_DESK_REACT_HINT_LABELS, language))
        self._ecology_checkbox.setText(localized(BEHAVIOR_ECOLOGY_LABELS, language))
        self._ecology_hint.setText(localized(BEHAVIOR_ECOLOGY_HINT_LABELS, language))
        self._short_idle_checkbox.setText(localized(BEHAVIOR_SHORT_IDLE_LABELS, language))
        self._long_idle_checkbox.setText(localized(BEHAVIOR_LONG_IDLE_LABELS, language))
        self._sweat_checkbox.setText(localized(BEHAVIOR_TYPING_SWEAT_LABELS, language))
        self._preset_label.setText(localized(BEHAVIOR_PRESET_LABELS, language))
        self._entrance_checkbox.setText(localized(BEHAVIOR_STARTUP_ENTRANCE_LABELS, language))
        self._farewell_checkbox.setText(localized(BEHAVIOR_QUIT_FAREWELL_LABELS, language))
        self._game_mode_checkbox.setText(localized(BEHAVIOR_GAME_MODE_LABELS, language))
        self._game_mode_hint.setText(localized(BEHAVIOR_GAME_MODE_HINT_LABELS, language))
        self._game_mode_click_through_checkbox.setText(
            localized(BEHAVIOR_GAME_MODE_CLICK_THROUGH_LABELS, language)
        )
        self._rebuild_preset_combo()
        if self._save_button is not None:
            self._save_button.setText(localized(BEHAVIOR_SAVE_LABELS, language))
        if self._cancel_button is not None:
            self._cancel_button.setText(localized(BEHAVIOR_CANCEL_LABELS, language))
        self._update_speed_label(self._speed_slider.value())
        self._update_chase_label(self._chase_slider.value())

    def _sync_ecology_children_enabled(self) -> None:
        enabled = self._ecology_checkbox.isChecked()
        self._short_idle_checkbox.setEnabled(enabled)
        self._long_idle_checkbox.setEnabled(enabled)

    def _sync_game_mode_children_enabled(self) -> None:
        enabled = self._game_mode_checkbox.isChecked()
        self._game_mode_click_through_checkbox.setEnabled(enabled)

    def _rebuild_preset_combo(self) -> None:
        language = self._ui_language
        saved = get_saved_behavior_preset()
        self._preset_combo.blockSignals(True)
        self._preset_combo.clear()
        presets = (
            (BEHAVIOR_PRESET_CLASSIC, localized(BEHAVIOR_PRESET_CLASSIC_LABELS, language)),
            (BEHAVIOR_PRESET_WORK_BUDDY, localized(BEHAVIOR_PRESET_WORK_LABELS, language)),
            (BEHAVIOR_PRESET_CALM, localized(BEHAVIOR_PRESET_CALM_LABELS, language)),
        )
        current_index = len(presets)
        for index, (preset_id, label) in enumerate(presets):
            self._preset_combo.addItem(label, preset_id)
            if saved == preset_id:
                current_index = index
        self._preset_combo.addItem(
            localized(BEHAVIOR_PRESET_CUSTOM_LABELS, language),
            "",
        )
        self._preset_combo.setCurrentIndex(current_index)
        self._preset_combo.blockSignals(False)

    def _on_preset_selected(self, index: int) -> None:
        preset_id = self._preset_combo.itemData(index)
        if not preset_id:
            return
        fields = behavior_preset_fields(str(preset_id))
        self._typing_checkbox.setChecked(bool(fields["typing_react_enabled"]))
        self._sweat_checkbox.setChecked(bool(fields["typing_sweat_enabled"]))
        self._ambient_checkbox.setChecked(bool(fields["ambient_speech_enabled"]))
        self._ecology_checkbox.setChecked(bool(fields["idle_ecology_enabled"]))
        self._short_idle_checkbox.setChecked(bool(fields["short_idle_enabled"]))
        self._long_idle_checkbox.setChecked(bool(fields["long_idle_enabled"]))
        self._chase_slider.setValue(round(float(fields["cursor_chase_chance"]) * 100))
        self._sync_ecology_children_enabled()

    def _wire_custom_preset_tracking(self) -> None:
        for widget in (
            self._typing_checkbox,
            self._sweat_checkbox,
            self._ambient_checkbox,
            self._ecology_checkbox,
            self._short_idle_checkbox,
            self._long_idle_checkbox,
            self._chase_slider,
        ):
            if isinstance(widget, QCheckBox):
                widget.toggled.connect(self._select_custom_preset)
            else:
                widget.valueChanged.connect(self._select_custom_preset)

    def _select_custom_preset(self, *_args) -> None:
        custom_index = self._preset_combo.count() - 1
        if custom_index >= 0:
            self._preset_combo.blockSignals(True)
            self._preset_combo.setCurrentIndex(custom_index)
            self._preset_combo.blockSignals(False)

    def _save_settings(self) -> None:
        ecology_on = self._ecology_checkbox.isChecked()
        preset_id = self._preset_combo.currentData()
        set_behavior_settings(
            speed_percent=self._speed_slider.value(),
            cursor_chase_chance=self._chase_slider.value() / 100.0,
            pet_count=self._pet_count_spin.value(),
            ambient_speech_enabled=self._ambient_checkbox.isChecked(),
            typing_react_enabled=self._typing_checkbox.isChecked(),
            nap_enabled=self._nap_checkbox.isChecked(),
            desk_input_react_enabled=not self._desk_pause_checkbox.isChecked(),
            idle_ecology_enabled=ecology_on,
            short_idle_enabled=ecology_on and self._short_idle_checkbox.isChecked(),
            long_idle_enabled=ecology_on and self._long_idle_checkbox.isChecked(),
            typing_sweat_enabled=self._sweat_checkbox.isChecked(),
            startup_entrance_enabled=self._entrance_checkbox.isChecked(),
            quit_farewell_enabled=self._farewell_checkbox.isChecked(),
            game_mode_enabled=self._game_mode_checkbox.isChecked(),
            game_mode_auto_click_through=self._game_mode_click_through_checkbox.isChecked(),
            behavior_preset=str(preset_id) if preset_id else None,
            clear_behavior_preset=not bool(preset_id),
        )
        self.accept()

    @property
    def pet_count(self) -> int:
        return self._pet_count_spin.value()


def open_behavior_settings_dialog(
    parent: QWidget | None = None,
    pet: PetWindow | None = None,
) -> BehaviorSettingsDialog | None:
    """
    Show the behavior settings dialog.

    Returns the dialog when saved, or None when cancelled.
    """
    if pet is not None:
        pet.begin_menu_hold()
    try:
        dialog = BehaviorSettingsDialog(parent, pet=pet)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        return dialog
    finally:
        if pet is not None:
            pet.end_menu_hold()
