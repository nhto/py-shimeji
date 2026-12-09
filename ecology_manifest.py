"""Pack-authored idle ecology definitions (ecology.json or pet.json extension)."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from codex_pet import find_pet_json
from pet_idle_ecology import (
    LongIdleKind,
    ShortIdleKind,
    action_names_for_kind,
    pick_long_idle_kind,
    pick_short_idle_kind,
)

_ECOLOGY_JSON_NAME = "ecology.json"


@dataclass(frozen=True)
class EcologyEntry:
    id: str
    action_names: tuple[str, ...]
    weight: int = 1
    duration_ms: int | None = None
    phrase: str | None = None


@dataclass(frozen=True)
class EcologyManifest:
    short: tuple[EcologyEntry, ...]
    long: tuple[EcologyEntry, ...]


@dataclass(frozen=True)
class EcologyPick:
    """Resolved ecology performance for one playback."""

    phrase_kind: str
    action_names: tuple[str, ...]
    duration_ms: int | None = None
    entry_id: str | None = None


_manifest_cache: dict[str, EcologyManifest | None] = {}


def _cache_key(pack_dir: Path) -> str:
    return str(pack_dir.resolve())


def invalidate_ecology_manifest_cache(pack_dir: Path | None = None) -> None:
    if pack_dir is None:
        _manifest_cache.clear()
        return
    _manifest_cache.pop(_cache_key(pack_dir), None)


def _parse_entry_list(raw: object) -> tuple[EcologyEntry, ...]:
    if not isinstance(raw, list):
        return ()
    entries: list[EcologyEntry] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        entry_id = item.get("id")
        actions = item.get("actions")
        if not isinstance(entry_id, str) or not entry_id.strip():
            continue
        if not isinstance(actions, list):
            continue
        names = tuple(
            stripped
            for name in actions
            if isinstance(name, str) and (stripped := name.strip())
        )
        if not names:
            continue
        weight_raw = item.get("weight", 1)
        try:
            weight = max(1, int(weight_raw))
        except (TypeError, ValueError):
            weight = 1
        duration_ms = None
        if "duration_ms" in item:
            try:
                duration_ms = max(500, int(item["duration_ms"]))
            except (TypeError, ValueError):
                duration_ms = None
        phrase = item.get("phrase")
        if isinstance(phrase, str) and phrase.strip():
            phrase_key = phrase.strip()
        else:
            phrase_key = None
        entries.append(
            EcologyEntry(
                id=entry_id.strip(),
                action_names=names,
                weight=weight,
                duration_ms=duration_ms,
                phrase=phrase_key,
            )
        )
    return tuple(entries)


def _pick_to_ecology_pick(entry: EcologyEntry) -> EcologyPick:
    return EcologyPick(
        phrase_kind=entry.phrase or entry.id,
        action_names=entry.action_names,
        duration_ms=entry.duration_ms,
        entry_id=entry.id,
    )


def _load_json_object(path: Path) -> dict | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def load_ecology_manifest(pack_dir: Path) -> EcologyManifest | None:
    """Load pack ecology metadata, or None when absent."""
    key = _cache_key(pack_dir)
    if key in _manifest_cache:
        return _manifest_cache[key]

    manifest: EcologyManifest | None = None
    ecology_path = pack_dir / _ECOLOGY_JSON_NAME
    payload: dict | None = None
    if ecology_path.is_file():
        payload = _load_json_object(ecology_path)
        if payload is not None and "idle_ecology" in payload:
            payload = payload.get("idle_ecology")
        elif payload is not None and ("short" in payload or "long" in payload):
            pass
        else:
            payload = None

    has_codex_manifest = False
    if payload is None:
        pet_json = find_pet_json(pack_dir)
        if pet_json is not None:
            pet_data = _load_json_object(pet_json)
            if isinstance(pet_data, dict):
                has_codex_manifest = True
                block = pet_data.get("idle_ecology")
                if isinstance(block, dict):
                    payload = block

    if payload is None and has_codex_manifest:
        # Codex pet.json without idle_ecology → map kinds to official rows.
        from codex_pet import default_codex_idle_ecology_payload

        payload = default_codex_idle_ecology_payload()

    if isinstance(payload, dict):
        short = _parse_entry_list(payload.get("short"))
        long_entries = _parse_entry_list(payload.get("long"))
        if short or long_entries:
            manifest = EcologyManifest(short=short, long=long_entries)

    _manifest_cache[key] = manifest
    return manifest


def get_ecology_manifest(pack_dir: Path) -> EcologyManifest | None:
    """Cached wrapper around :func:`load_ecology_manifest`."""
    return load_ecology_manifest(pack_dir)


def _pick_weighted(entries: Sequence[EcologyEntry], rng: random.Random) -> EcologyEntry | None:
    if not entries:
        return None
    total = sum(entry.weight for entry in entries)
    if total <= 0:
        return None
    roll = rng.uniform(0, total)
    acc = 0.0
    for entry in entries:
        acc += entry.weight
        if roll <= acc:
            return entry
    return entries[-1]


def pick_short_idle(
    manifest: EcologyManifest | None,
    rng: random.Random | None = None,
) -> EcologyPick:
    source = rng or random
    if manifest is not None and manifest.short:
        entry = _pick_weighted(manifest.short, source)
        if entry is not None:
            return _pick_to_ecology_pick(entry)
    kind: ShortIdleKind = pick_short_idle_kind(source)
    return EcologyPick(
        phrase_kind=kind,
        action_names=tuple(action_names_for_kind(kind)),
        duration_ms=None,
        entry_id=kind,
    )


def pick_long_idle(
    manifest: EcologyManifest | None,
    *,
    last_phrase_kind: str | None,
    rng: random.Random | None = None,
) -> EcologyPick:
    """Pick a long-idle performance.

    ``last_phrase_kind`` is the previous entry id (not the bubble phrase key),
    so rotation stays unique when several poses share one phrase catalog.
    """
    source = rng or random
    if manifest is not None and manifest.long:
        if last_phrase_kind is not None and len(manifest.long) > 1:
            candidates = [e for e in manifest.long if e.id != last_phrase_kind]
            entry = _pick_weighted(candidates or manifest.long, source)
        else:
            entry = _pick_weighted(manifest.long, source)
        if entry is not None:
            return _pick_to_ecology_pick(entry)
    last_kind: LongIdleKind | None = None
    if last_phrase_kind in ("stretch_long", "phone"):
        last_kind = last_phrase_kind  # type: ignore[assignment]
    kind = pick_long_idle_kind(last_kind=last_kind, rng=source)
    return EcologyPick(
        phrase_kind=kind,
        action_names=tuple(action_names_for_kind(kind)),
        duration_ms=None,
        entry_id=kind,
    )