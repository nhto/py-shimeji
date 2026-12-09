"""Dialog for application preferences (UI language)."""

from __future__ import annotations

from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from config import (
    CHAT_WINDOW_GAP_PX,
    PREFERENCES_CANCEL_LABELS,
    PREFERENCES_LANGUAGE_HEADING_LABELS,
    PREFERENCES_LANGUAGE_HINT_LABELS,
    PREFERENCES_SAVE_LABELS,
    PREFERENCES_TITLE_LABELS,
    get_chat_language,
    language_option_labels,
    localized,
    localized_with_pet,
    set_chat_language,
)
from dialog_theme import DIALOG_HEADING_STYLE, DIALOG_HINT_STYLE, apply_light_dialog_theme
from pet_window import PetWindow


class PreferencesDialog(QDialog):
    """Let the user manage UI language."""

    def __init__(
        self,
        parent: QWidget | None = None,
        pet: PetWindow | None = None,
    ) -> None:
        super().__init__(parent)
        self._pet = pet
        self._positioned = False
        self._initial_language = get_chat_language()
        self._ui_language = self._initial_language
        self._setup_window()
        self._build_ui()
        self._apply_language(self._ui_language)

    @property
    def language_changed(self) -> bool:
        language_id = self._language_picker.currentData()
        return isinstance(language_id, str) and language_id != self._initial_language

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
        """Place the dialog centered above the shimeji."""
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

        self._language_heading = QLabel()
        self._language_heading.setStyleSheet(DIALOG_HEADING_STYLE)
        layout.addWidget(self._language_heading)

        self._language_hint = QLabel()
        self._language_hint.setWordWrap(True)
        self._language_hint.setStyleSheet(DIALOG_HINT_STYLE)
        layout.addWidget(self._language_hint)

        self._language_picker = QComboBox()
        self._language_picker.currentIndexChanged.connect(self._on_language_picker_changed)
        layout.addWidget(self._language_picker)

        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        self._button_box.accepted.connect(self._save_preferences)
        self._button_box.rejected.connect(self.reject)
        self._save_button = self._button_box.button(QDialogButtonBox.StandardButton.Save)
        self._cancel_button = self._button_box.button(QDialogButtonBox.StandardButton.Cancel)
        layout.addWidget(self._button_box)

    def _on_language_picker_changed(self, index: int) -> None:
        if index < 0:
            return
        language_id = self._language_picker.itemData(index)
        if not isinstance(language_id, str):
            return
        self._ui_language = language_id
        self._apply_language(language_id)

    def _populate_language_picker(self, ui_language: str) -> None:
        selected = self._language_picker.currentData()
        if not isinstance(selected, str):
            selected = self._initial_language
        self._language_picker.blockSignals(True)
        self._language_picker.clear()
        for lang_id, label in language_option_labels(ui_language):
            self._language_picker.addItem(label, lang_id)
        index = self._language_picker.findData(selected)
        if index >= 0:
            self._language_picker.setCurrentIndex(index)
        self._language_picker.blockSignals(False)

    def _apply_language(self, language: str) -> None:
        self.setWindowTitle(localized(PREFERENCES_TITLE_LABELS, language))
        self._language_heading.setText(
            localized(PREFERENCES_LANGUAGE_HEADING_LABELS, language)
        )
        self._language_hint.setText(
            localized_with_pet(PREFERENCES_LANGUAGE_HINT_LABELS, language)
        )
        if self._save_button is not None:
            self._save_button.setText(localized(PREFERENCES_SAVE_LABELS, language))
        if self._cancel_button is not None:
            self._cancel_button.setText(localized(PREFERENCES_CANCEL_LABELS, language))
        self._populate_language_picker(language)

    def _save_preferences(self) -> None:
        language_id = self._language_picker.currentData()
        if isinstance(language_id, str):
            set_chat_language(language_id)
        self.accept()


# Legacy alias for older imports.
OpenRouterKeyDialog = PreferencesDialog


def open_preferences_dialog(
    parent: QWidget | None = None,
    pet: PetWindow | None = None,
) -> bool:
    """
    Show the preferences dialog.

    Returns True when preferences were saved.
    """
    if pet is not None:
        pet.begin_chat_hold()
    try:
        dialog = PreferencesDialog(parent, pet=pet)
        result = dialog.exec()
        return result == QDialog.DialogCode.Accepted
    finally:
        if pet is not None:
            pet.end_chat_hold()


def open_api_key_dialog(
    parent: QWidget | None = None,
    pet: PetWindow | None = None,
) -> bool:
    """Backward-compatible alias for :func:`open_preferences_dialog`."""
    return open_preferences_dialog(parent, pet=pet)