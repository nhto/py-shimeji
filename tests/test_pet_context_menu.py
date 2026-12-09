"""Unit tests for pet context menu label formatting and context-menu event."""

from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QContextMenuEvent

def test_context_menu_event_uses_global_pos(qapp) -> None:
    from surfaces import SharedSurfaceCoordinator
    from pet_window import PetWindow

    coordinator = SharedSurfaceCoordinator(set())
    pet = PetWindow(pet_index=0, pet_count=1, surface_coordinator=coordinator)
    shown: list[QPoint] = []

    def handler(pos: QPoint, _pet: PetWindow) -> None:
        shown.append(pos)

    pet.set_context_menu_handler(handler)
    screen_pos = pet.mapToGlobal(QPoint(4, 4))
    event = QContextMenuEvent(
        QContextMenuEvent.Reason.Mouse,
        QPoint(4, 4),
        screen_pos,
    )
    pet.contextMenuEvent(event)
    qapp.processEvents()
    assert len(shown) == 1
    assert shown[0] == screen_pos