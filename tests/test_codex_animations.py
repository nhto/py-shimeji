"""Unit tests for Codex named animations and idle-ecology row playback."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PyQt6.QtGui import QColor, QImage

from codex_pet import (
    CELL_HEIGHT,
    CELL_WIDTH,
    DEFAULT_CODEX_ANIMATIONS,
    GRID_COLUMNS,
    V1_ROWS,
    load_codex_animations,
    resolve_codex_named_animation,
)
from ecology_manifest import (
    invalidate_ecology_manifest_cache,
    load_ecology_manifest,
    pick_long_idle,
    pick_short_idle,
)
from shimeji_pack import resolve_named_action
from settings.paths import SPRITES_ROOT


def _make_codex_spritesheet(path: Path, *, rows: int = V1_ROWS) -> None:
    width = GRID_COLUMNS * CELL_WIDTH
    height = rows * CELL_HEIGHT
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    image.fill(QColor(0, 0, 0, 0))
    for row in range(rows):
        for col in range(GRID_COLUMNS):
            color = QColor((40 * row) % 255, (30 * col) % 255, 180, 255)
            for py in range(row * CELL_HEIGHT, (row + 1) * CELL_HEIGHT):
                for px in range(col * CELL_WIDTH, (col + 1) * CELL_WIDTH):
                    image.setPixelColor(px, py, color)
    assert image.save(str(path), "PNG")


@pytest.fixture(autouse=True)
def _clear_ecology_cache() -> None:
    invalidate_ecology_manifest_cache()
    yield
    invalidate_ecology_manifest_cache()


@pytest.fixture
def codex_pack(tmp_path: Path, qapp) -> Path:
    pack = tmp_path / "anim-codie"
    pack.mkdir()
    spritesheet = pack / "spritesheet.png"
    _make_codex_spritesheet(spritesheet)
    (pack / "pet.json").write_text(
        json.dumps(
            {
                "id": "anim-codie",
                "spritesheetPath": "spritesheet.png",
                "animations": {
                    "custom_wave": {"row": 3, "count": 4, "frame_ms": 100},
                    "rest": {
                        "frames": [[5, 3], [5, 6]],
                        "frame_ms": 250,
                        "loops": 2,
                    },
                },
                "idle_ecology": {
                    "short": [{"id": "stretch", "actions": ["custom_wave"], "weight": 1}],
                    "long": [{"id": "phone", "actions": ["rest"], "weight": 1}],
                },
            }
        ),
        encoding="utf-8",
    )
    return pack


def test_load_codex_animations_merges_defaults_and_overrides(codex_pack: Path) -> None:
    animations = load_codex_animations(codex_pack)
    assert "wave" in animations  # default
    assert "custom_wave" in animations
    assert animations["custom_wave"].frames == ((3, 0), (3, 1), (3, 2), (3, 3))
    assert animations["rest"].frames == ((5, 3), (5, 6), (5, 3), (5, 6))
    assert animations["rest"].frame_ms == 250


def test_resolve_codex_named_animation_exports_frames(codex_pack: Path) -> None:
    animation = resolve_codex_named_animation(codex_pack, ("custom_wave",))
    assert animation is not None
    assert len(animation.paths) == 4
    assert all(path.is_file() for path in animation.paths)
    assert animation.durations_ms == [100, 100, 100, 100]


def test_resolve_named_action_falls_back_to_codex(codex_pack: Path) -> None:
    animation = resolve_named_action(codex_pack, ("MissingShimeji", "custom_wave"))
    assert animation is not None
    assert len(animation.paths) == 4


def test_codex_idle_ecology_manifest_uses_pack_block(codex_pack: Path) -> None:
    manifest = load_ecology_manifest(codex_pack)
    assert manifest is not None
    assert manifest.short[0].action_names == ("custom_wave",)
    pick = pick_short_idle(manifest)
    resolved = resolve_named_action(codex_pack, pick.action_names)
    assert resolved is not None
    assert len(resolved.paths) == 4


def test_codex_default_idle_ecology_when_block_absent(tmp_path: Path, qapp) -> None:
    pack = tmp_path / "plain-codie"
    pack.mkdir()
    _make_codex_spritesheet(pack / "spritesheet.png")
    (pack / "pet.json").write_text(
        json.dumps({"id": "plain", "spritesheetPath": "spritesheet.png"}),
        encoding="utf-8",
    )
    manifest = load_ecology_manifest(pack)
    assert manifest is not None
    assert any("wave" in entry.action_names for entry in manifest.short)
    pick = pick_long_idle(manifest, last_phrase_kind=None)
    assert pick.action_names
    animation = resolve_named_action(pack, pick.action_names)
    assert animation is not None
    assert len(animation.paths) >= 1


def test_default_animation_catalog_covers_official_rows() -> None:
    assert set(DEFAULT_CODEX_ANIMATIONS) >= {
        "wave",
        "jump",
        "failed",
        "waiting",
        "working",
        "review",
    }


@pytest.mark.parametrize(
    ("pack_name", "short_action", "long_action"),
    [
        ("cinnamoroll.codex-pet", "wave", "rest"),
        ("chou-bubu.codex-pet", "rocking_horse", "phone_bath"),
        ("dudu-bubu.codex-pet", "wave", "sleep"),
        ("white-big-ear-dog.codex-pet", "wave", "blanket"),
    ],
)
def test_bundled_codex_pets_resolve_ecology_actions(
    pack_name: str,
    short_action: str,
    long_action: str,
    qapp,
) -> None:
    pack = SPRITES_ROOT / pack_name
    assert pack.is_dir(), f"missing bundled pack {pack}"
    animations = load_codex_animations(pack)
    assert short_action in animations
    assert long_action in animations

    short = resolve_named_action(pack, (short_action,))
    long = resolve_named_action(pack, (long_action,))
    assert short is not None and len(short.paths) >= 2
    assert long is not None and len(long.paths) >= 2

    manifest = load_ecology_manifest(pack)
    assert manifest is not None
    assert manifest.short
    assert manifest.long
    for entry in (*manifest.short, *manifest.long):
        # Pose id doubles as the bubble catalog key unless phrase is set.
        assert entry.phrase or entry.id == entry.action_names[0]
