"""Ecology speech bubbles should describe the pose being played."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from ecology_manifest import (
    invalidate_ecology_manifest_cache,
    load_ecology_manifest,
    pick_short_idle,
)
from settings.behavior import AMBIENT_ECOLOGY_PHRASES, get_ambient_phrase
from settings.paths import SPRITES_ROOT

_LANGS = ("en", "zh-Hans", "zh-Hant")


@pytest.fixture(autouse=True)
def _clear_ecology_cache() -> None:
    invalidate_ecology_manifest_cache()
    yield
    invalidate_ecology_manifest_cache()


def _with_language(monkeypatch: pytest.MonkeyPatch, language: str) -> None:
    monkeypatch.setattr("settings.behavior.get_chat_language", lambda: language)


def test_legacy_ecology_phrase_kinds_still_resolve(monkeypatch: pytest.MonkeyPatch) -> None:
    for kind in ("drink", "stretch", "stretch_long", "phone", "tea"):
        for language in _LANGS:
            _with_language(monkeypatch, language)
            phrase = get_ambient_phrase(f"ecology_{kind}")
            assert phrase is not None
            assert phrase in AMBIENT_ECOLOGY_PHRASES[kind][language]


@pytest.mark.parametrize(
    "pack_name",
    [
        "cinnamoroll.codex-pet",
        "chou-bubu.codex-pet",
        "dudu-bubu.codex-pet",
        "white-big-ear-dog.codex-pet",
    ],
)
def test_bundled_ecology_entries_have_matching_phrase_catalogs(
    pack_name: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pack = SPRITES_ROOT / pack_name
    manifest = load_ecology_manifest(pack)
    assert manifest is not None
    for entry in (*manifest.short, *manifest.long):
        phrase_key = entry.phrase or entry.id
        assert phrase_key in AMBIENT_ECOLOGY_PHRASES, (
            f"{pack_name}: missing phrases for {phrase_key!r} (entry {entry.id})"
        )
        # Prefer pose-named ids so bubbles describe the animation.
        assert entry.id == entry.action_names[0], (
            f"{pack_name}: entry id {entry.id!r} should match action "
            f"{entry.action_names[0]!r} (or set phrase explicitly)"
        )
        for language in _LANGS:
            _with_language(monkeypatch, language)
            phrase = get_ambient_phrase(f"ecology_{phrase_key}")
            assert phrase is not None
            assert phrase in AMBIENT_ECOLOGY_PHRASES[phrase_key][language]


def test_phrase_override_uses_override_catalog(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pack = tmp_path / "pack"
    pack.mkdir()
    (pack / "ecology.json").write_text(
        json.dumps(
            {
                "short": [
                    {
                        "id": "custom_pose",
                        "actions": ["Sit"],
                        "phrase": "wave",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    pick = pick_short_idle(load_ecology_manifest(pack), rng=random.Random(1))
    assert pick.phrase_kind == "wave"
    _with_language(monkeypatch, "en")
    phrase = get_ambient_phrase(f"ecology_{pick.phrase_kind}")
    assert phrase in AMBIENT_ECOLOGY_PHRASES["wave"]["en"]
