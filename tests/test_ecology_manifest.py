"""Unit tests for pack idle_ecology manifests."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from ecology_manifest import (
    invalidate_ecology_manifest_cache,
    load_ecology_manifest,
    pick_long_idle,
    pick_short_idle,
)
from shimeji_pack import resolve_named_action


@pytest.fixture(autouse=True)
def _clear_ecology_cache() -> None:
    invalidate_ecology_manifest_cache()
    yield
    invalidate_ecology_manifest_cache()


def test_load_ecology_json(tmp_path: Path) -> None:
    pack = tmp_path / "pack"
    pack.mkdir()
    (pack / "ecology.json").write_text(
        json.dumps(
            {
                "short": [
                    {"id": "tea", "actions": ["Sit"], "weight": 1},
                ],
                "long": [
                    {"id": "phone", "actions": ["Walk"], "weight": 2},
                ],
            }
        ),
        encoding="utf-8",
    )
    manifest = load_ecology_manifest(pack)
    assert manifest is not None
    assert manifest.short[0].id == "tea"
    assert manifest.long[0].action_names == ("Walk",)


def test_pet_json_idle_ecology_block(tmp_path: Path) -> None:
    pack = tmp_path / "codex"
    pack.mkdir()
    (pack / "pet.json").write_text(
        json.dumps(
            {
                "spritesheetPath": "spritesheet.webp",
                "idle_ecology": {
                    "short": [{"id": "stretch", "actions": ["Stand"]}],
                },
            }
        ),
        encoding="utf-8",
    )
    manifest = load_ecology_manifest(pack)
    assert manifest is not None
    assert manifest.short[0].action_names == ("Stand",)


def test_missing_manifest_falls_back_to_defaults() -> None:
    rng = random.Random(0)
    pick = pick_short_idle(None, rng=rng)
    assert pick.action_names


def test_unknown_action_names_do_not_crash(tmp_path: Path) -> None:
    pack = tmp_path / "pack"
    pack.mkdir()
    (pack / "ecology.json").write_text(
        json.dumps({"short": [{"id": "x", "actions": ["NotARealAction"]}]}),
        encoding="utf-8",
    )
    assert resolve_named_action(pack, ("NotARealAction",)) is None
    pick = pick_short_idle(load_ecology_manifest(pack), rng=random.Random(1))
    assert pick.action_names == ("NotARealAction",)


def test_pick_long_rotates_manifest_ids(tmp_path: Path) -> None:
    pack = tmp_path / "pack"
    pack.mkdir()
    (pack / "ecology.json").write_text(
        json.dumps(
            {
                "long": [
                    {"id": "a", "actions": ["Sit"]},
                    {"id": "b", "actions": ["Walk"]},
                ]
            }
        ),
        encoding="utf-8",
    )
    manifest = load_ecology_manifest(pack)
    rng = random.Random(2)
    first = pick_long_idle(manifest, last_phrase_kind=None, rng=rng)
    second = pick_long_idle(
        manifest,
        last_phrase_kind=first.entry_id or first.phrase_kind,
        rng=rng,
    )
    assert (second.entry_id or second.phrase_kind) != (first.entry_id or first.phrase_kind)


def test_phrase_override_separate_from_entry_id(tmp_path: Path) -> None:
    pack = tmp_path / "pack"
    pack.mkdir()
    (pack / "ecology.json").write_text(
        json.dumps(
            {
                "short": [
                    {
                        "id": "phone_bath",
                        "actions": ["SitAndLookAtMouse"],
                        "phrase": "phone",
                        "weight": 1,
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    manifest = load_ecology_manifest(pack)
    assert manifest is not None
    assert manifest.short[0].id == "phone_bath"
    assert manifest.short[0].phrase == "phone"
    pick = pick_short_idle(manifest, rng=random.Random(0))
    assert pick.entry_id == "phone_bath"
    assert pick.phrase_kind == "phone"