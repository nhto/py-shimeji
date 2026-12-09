"""Unit tests for behavior presets and per-pet opacity helpers."""

from config import (
    BEHAVIOR_PRESET_CALM,
    BEHAVIOR_PRESET_CLASSIC,
    BEHAVIOR_PRESET_WORK_BUDDY,
    behavior_preset_fields,
    get_pet_opacity_percent,
)


def test_classic_preset_disables_desk_buddy_features() -> None:
    fields = behavior_preset_fields(BEHAVIOR_PRESET_CLASSIC)
    assert fields["idle_ecology_enabled"] is False
    assert fields["typing_react_enabled"] is False
    assert fields["typing_sweat_enabled"] is False


def test_work_buddy_preset_enables_ecology_and_sweat() -> None:
    fields = behavior_preset_fields(BEHAVIOR_PRESET_WORK_BUDDY)
    assert fields["idle_ecology_enabled"] is True
    assert fields["long_idle_enabled"] is True
    assert fields["typing_sweat_enabled"] is True


def test_calm_preset_short_idle_only() -> None:
    fields = behavior_preset_fields(BEHAVIOR_PRESET_CALM)
    assert fields["short_idle_enabled"] is True
    assert fields["long_idle_enabled"] is False
    assert fields["ambient_speech_enabled"] is False


def test_opacity_defaults_without_saved_value(monkeypatch) -> None:
    monkeypatch.setattr(
        "settings.persistence.load_app_settings",
        lambda: {"pets": {}},
    )
    assert get_pet_opacity_percent(0) == 100