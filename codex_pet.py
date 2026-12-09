"""Codex Pet spritesheet compatibility (pet.json + spritesheet.webp/png)."""

from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

# Codex Pet atlas layout (see https://codexpet.xyz/spec/).
GRID_COLUMNS = 8
CELL_WIDTH = 192
CELL_HEIGHT = 208
V1_ROWS = 9
V2_ROWS = 11
V1_SIZE = (GRID_COLUMNS * CELL_WIDTH, V1_ROWS * CELL_HEIGHT)
V2_SIZE = (GRID_COLUMNS * CELL_WIDTH, V2_ROWS * CELL_HEIGHT)

_CACHE_DIR_NAME = ".py-shimeji-cache"
_CACHE_FORMAT_VERSION = 4
_ATLAS_EDGE_INSET_PX = 2
_PET_JSON_NAME = "pet.json"
_SPRITESHEET_NAMES: tuple[str, ...] = (
    "spritesheet.webp",
    "spritesheet.png",
    "spritesheet.jpg",
    "spritesheet.jpeg",
)
_SAFE_ANIM_NAME = re.compile(r"[^A-Za-z0-9_-]+")

# Official Codex row frame counts (leading non-empty cells).
ROW_FRAME_COUNTS: dict[int, int] = {
    0: 6,
    1: 8,
    2: 8,
    3: 4,
    4: 5,
    5: 8,
    6: 6,
    7: 6,
    8: 6,
}

DEFAULT_FRAME_MS = 180

# Default named animations for packs that follow the Codex row contract.
DEFAULT_CODEX_ANIMATIONS: dict[str, dict] = {
    "wave": {"row": 3, "count": 4, "frame_ms": 180},
    "jump": {"row": 4, "count": 5, "frame_ms": 160},
    "failed": {"row": 5, "count": 8, "frame_ms": 200},
    "waiting": {"row": 6, "count": 6, "frame_ms": 220},
    "working": {"row": 7, "count": 6, "frame_ms": 160},
    "review": {"row": 8, "count": 6, "frame_ms": 220},
}

# Idle ecology kinds → named Codex animations when ``idle_ecology`` is absent.
# Entry ids match pose/phrase keys so speech bubbles describe the row shown.
DEFAULT_CODEX_IDLE_ECOLOGY: dict[str, list[dict]] = {
    "short": [
        {"id": "wave", "actions": ["wave"], "weight": 2},
        {"id": "working", "actions": ["working"], "weight": 2},
        {"id": "waiting", "actions": ["waiting"], "weight": 1},
    ],
    "long": [
        {"id": "failed", "actions": ["failed"], "weight": 1},
        {"id": "review", "actions": ["review"], "weight": 1},
    ],
}

# Map py-shimeji animation groups to Codex spritesheet rows and frame columns.
STATE_ROW_FRAMES: dict[str, list[tuple[int, int]]] = {
    "idle": [(0, 0), (0, 1)],
    "walk": [(1, 0), (1, 1)],
    "sit": [(6, 0)],
    "fall": [(4, 0)],
    "drag": [(4, 0)],
}

STATE_FRAME_LIMITS: dict[str, int] = {
    "idle": 2,
    "walk": 2,
    "sit": 1,
    "fall": 1,
    "drag": 1,
}


@dataclass(frozen=True)
class CodexManifest:
    """Parsed fields from a Codex ``pet.json`` manifest."""

    spritesheet_path: str
    sprite_version: int
    display_name: str | None = None
    description: str | None = None


@dataclass(frozen=True)
class CodexNamedAnimation:
    """A named spritesheet performance declared in ``pet.json`` or defaults."""

    name: str
    frames: tuple[tuple[int, int], ...]
    frame_ms: int = DEFAULT_FRAME_MS


@dataclass(frozen=True)
class CodexGrid:
    """Spritesheet grid geometry."""

    rows: int
    cell_width: int
    cell_height: int


def _load_qimage():
    """Lazy import so non-Qt callers can use manifest helpers."""
    from PyQt6.QtGui import QImage

    return QImage


def find_pet_json(pack_dir: Path) -> Path | None:
    """Return ``pet.json`` when present in a Codex pet folder."""
    path = pack_dir.resolve() / _PET_JSON_NAME
    return path if path.is_file() else None


def parse_pet_manifest(pet_json: Path) -> CodexManifest | None:
    """Parse a Codex ``pet.json`` file."""
    try:
        data = json.loads(pet_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    spritesheet_path = data.get("spritesheetPath")
    if not isinstance(spritesheet_path, str) or not spritesheet_path.strip():
        spritesheet_path = _SPRITESHEET_NAMES[0]
    version_raw = data.get("spriteVersionNumber", 1)
    try:
        sprite_version = int(version_raw)
    except (TypeError, ValueError):
        sprite_version = 1

    display_name = data.get("displayName")
    if not isinstance(display_name, str) or not display_name.strip():
        display_name = None
    else:
        display_name = " ".join(display_name.split())

    description = data.get("description")
    if not isinstance(description, str) or not description.strip():
        description = None
    else:
        description = " ".join(description.split())

    return CodexManifest(
        spritesheet_path=spritesheet_path.strip(),
        sprite_version=sprite_version,
        display_name=display_name,
        description=description,
    )


def load_codex_pet_metadata(sprites_dir: Path) -> CodexManifest | None:
    """Return Codex manifest metadata when *sprites_dir* is a Codex pack."""
    pet_json = find_pet_json(sprites_dir)
    if pet_json is None:
        return None
    return parse_pet_manifest(pet_json)


def find_spritesheet(pack_dir: Path, manifest: CodexManifest | None = None) -> Path | None:
    """Locate the Codex spritesheet image inside a pack folder."""
    pack_dir = pack_dir.resolve()
    candidates: list[Path] = []
    if manifest is not None:
        candidates.append(pack_dir / manifest.spritesheet_path)
    candidates.extend(pack_dir / name for name in _SPRITESHEET_NAMES)
    seen: set[str] = set()
    for path in candidates:
        key = str(path)
        if key in seen:
            continue
        seen.add(key)
        if path.is_file():
            return path.resolve()
    return None


def grid_for_image_size(
    width: int,
    height: int,
    *,
    sprite_version: int | None = None,
) -> CodexGrid | None:
    """Derive Codex grid geometry from a spritesheet's pixel size."""
    if width <= 0 or height <= 0 or width % GRID_COLUMNS != 0:
        return None

    cell_width = width // GRID_COLUMNS
    if sprite_version == 2 or (width, height) == V2_SIZE:
        rows = V2_ROWS
    elif sprite_version == 1 or (width, height) == V1_SIZE:
        rows = V1_ROWS
    elif height % CELL_HEIGHT == 0:
        rows = height // CELL_HEIGHT
    else:
        return None

    if rows < V1_ROWS:
        return None

    cell_height = height // rows
    if cell_height <= 0:
        return None
    return CodexGrid(rows=rows, cell_width=cell_width, cell_height=cell_height)


def _cell_is_empty(image, row: int, col: int, grid: CodexGrid) -> bool:
    """Return True when a grid cell has no visible pixels."""
    x, y, width, height = _cell_crop_rect(row, col, grid)
    for py in range(y, y + height):
        for px in range(x, x + width):
            if image.pixelColor(px, py).alpha() > 0:
                return False
    return True


def _cell_crop_rect(row: int, col: int, grid: CodexGrid) -> tuple[int, int, int, int]:
    """Return ``(x, y, width, height)`` for a grid cell, shaving shared atlas edges."""
    inset = _ATLAS_EDGE_INSET_PX
    x = col * grid.cell_width
    y = row * grid.cell_height
    left_inset = 0 if col == 0 else inset
    right_inset = 0 if col == GRID_COLUMNS - 1 else inset
    top_inset = 0 if row == 0 else inset
    bottom_inset = 0 if row == grid.rows - 1 else inset
    return (
        x + left_inset,
        y + top_inset,
        grid.cell_width - left_inset - right_inset,
        grid.cell_height - top_inset - bottom_inset,
    )


def _trim_transparent_margins(image, *, alpha_threshold: int = 8, margin: int = 0):
    """Crop away fully transparent borders around sprite content."""
    width = image.width()
    height = image.height()
    if width == 0 or height == 0:
        return image

    min_x = width
    min_y = height
    max_x = 0
    max_y = 0
    found = False

    for py in range(height):
        for px in range(width):
            if image.pixelColor(px, py).alpha() > alpha_threshold:
                found = True
                min_x = min(min_x, px)
                min_y = min(min_y, py)
                max_x = max(max_x, px)
                max_y = max(max_y, py)

    if not found:
        return image

    min_x = max(0, min_x - margin)
    min_y = max(0, min_y - margin)
    max_x = min(width - 1, max_x + margin)
    max_y = min(height - 1, max_y + margin)
    return image.copy(min_x, min_y, max_x - min_x + 1, max_y - min_y + 1)


def _extract_cell(image, row: int, col: int, grid: CodexGrid):
    """Copy one spritesheet cell into a new image."""
    x, y, width, height = _cell_crop_rect(row, col, grid)
    if width <= 0 or height <= 0:
        QImage = _load_qimage()
        return QImage()
    cell = image.copy(x, y, width, height)
    return _trim_transparent_margins(cell)


def _cache_dir(pack_dir: Path) -> Path:
    return pack_dir.resolve() / _CACHE_DIR_NAME


def _cache_stamp_path(pack_dir: Path) -> Path:
    return _cache_dir(pack_dir) / ".source-stamp"


def _read_cache_stamp(pack_dir: Path) -> str | None:
    path = _cache_stamp_path(pack_dir)
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return None


def _write_cache_stamp(pack_dir: Path, spritesheet: Path) -> None:
    cache = _cache_dir(pack_dir)
    cache.mkdir(parents=True, exist_ok=True)
    stamp = f"v{_CACHE_FORMAT_VERSION}|{spritesheet.resolve()}|{spritesheet.stat().st_mtime_ns}"
    _cache_stamp_path(pack_dir).write_text(stamp, encoding="utf-8")


def _cache_is_current(pack_dir: Path, spritesheet: Path) -> bool:
    stamp = _read_cache_stamp(pack_dir)
    if stamp is None:
        return False
    expected = f"v{_CACHE_FORMAT_VERSION}|{spritesheet.resolve()}|{spritesheet.stat().st_mtime_ns}"
    return stamp == expected


def _export_frame(
    image,
    grid: CodexGrid,
    row: int,
    col: int,
    dest: Path,
) -> bool:
    """Write one spritesheet cell to ``dest`` when it contains pixels."""
    if row >= grid.rows or col >= GRID_COLUMNS:
        return False
    if _cell_is_empty(image, row, col, grid):
        return False
    cell = _extract_cell(image, row, col, grid)
    if cell.isNull():
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    return cell.save(str(dest), "PNG")


def load_codex_spritesheet(spritesheet: Path):
    """Load a Codex spritesheet as a :class:`QImage`."""
    QImage = _load_qimage()
    image = QImage(str(spritesheet))
    return image if not image.isNull() else None


def codex_grid_for_pack(pack_dir: Path) -> tuple[Path, CodexGrid] | None:
    """Return the spritesheet path and grid geometry for a Codex pack."""
    pack_dir = pack_dir.resolve()
    manifest = None
    pet_json = find_pet_json(pack_dir)
    if pet_json is not None:
        manifest = parse_pet_manifest(pet_json)

    spritesheet = find_spritesheet(pack_dir, manifest)
    if spritesheet is None:
        return None

    image = load_codex_spritesheet(spritesheet)
    if image is None:
        return None

    version = manifest.sprite_version if manifest is not None else None
    grid = grid_for_image_size(
        image.width(),
        image.height(),
        sprite_version=version,
    )
    if grid is None:
        return None
    return spritesheet, grid


def is_codex_pack(sprites_dir: Path) -> bool:
    """True when the folder contains a readable Codex spritesheet."""
    if not sprites_dir.is_dir():
        return False
    return resolve_codex_frames(sprites_dir) is not None


def _resolve_frame_path(
    pack_dir: Path,
    spritesheet: Path,
    image,
    grid: CodexGrid,
    row: int,
    col: int,
    filename: str,
) -> Path | None:
    cache = _cache_dir(pack_dir)
    dest = cache / filename
    if not _cache_is_current(pack_dir, spritesheet):
        if cache.exists():
            shutil.rmtree(cache, ignore_errors=True)
        _write_cache_stamp(pack_dir, spritesheet)

    if dest.is_file():
        return dest
    if _export_frame(image, grid, row, col, dest):
        return dest
    return None


def resolve_codex_frames(pack_dir: Path) -> dict[str, list[Path]] | None:
    """
    Map a Codex pet folder to py-shimeji animation groups.

    Frames are extracted from the spritesheet into ``.py-shimeji-cache/``.
    """
    from config import SPRITE_FILES

    info = codex_grid_for_pack(pack_dir)
    if info is None:
        return None

    spritesheet, grid = info
    image = load_codex_spritesheet(spritesheet)
    if image is None:
        return None

    resolved: dict[str, list[Path]] = {}
    for state, filenames in SPRITE_FILES.items():
        coords = STATE_ROW_FRAMES.get(state, ())
        limit = STATE_FRAME_LIMITS.get(state, len(filenames))
        paths: list[Path] = []

        for index in range(min(limit, len(filenames))):
            if index < len(coords):
                row, col = coords[index]
            elif coords:
                row, col = coords[-1]
            else:
                break
            path = _resolve_frame_path(
                pack_dir,
                spritesheet,
                image,
                grid,
                row,
                col,
                filenames[index],
            )
            if path is not None:
                paths.append(path)

        if state in {"idle", "walk"} and len(paths) == 1 and limit > 1:
            paths.append(paths[0])

        if paths:
            resolved[state] = paths

    return resolved or None


def convert_codex_pet(source_dir: Path, dest_dir: Path) -> bool:
    """
    Export a Codex pet pack to py-shimeji's native PNG filenames.

    Returns True when at least one frame was written.
    """
    from config import SPRITE_FILES

    info = codex_grid_for_pack(source_dir)
    if info is None:
        return False

    spritesheet, grid = info
    image = load_codex_spritesheet(spritesheet)
    if image is None:
        return False

    dest_dir.mkdir(parents=True, exist_ok=True)
    wrote = False
    for state, filenames in SPRITE_FILES.items():
        coords = STATE_ROW_FRAMES.get(state, ())
        limit = STATE_FRAME_LIMITS.get(state, len(filenames))
        for index, filename in enumerate(filenames):
            if index >= limit or index >= len(coords):
                continue
            row, col = coords[index]
            if _export_frame(image, grid, row, col, dest_dir / filename):
                wrote = True
    return wrote


def _load_pet_json_object(pack_dir: Path) -> dict | None:
    pet_json = find_pet_json(pack_dir)
    if pet_json is None:
        return None
    try:
        data = json.loads(pet_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _coords_from_row_spec(
    *,
    row: int,
    start_col: int = 0,
    count: int | None = None,
    cols: list[int] | None = None,
) -> list[tuple[int, int]]:
    if cols is not None:
        return [(row, int(col)) for col in cols if isinstance(col, int) and col >= 0]
    if count is None:
        count = ROW_FRAME_COUNTS.get(row, GRID_COLUMNS)
    count = max(1, min(int(count), GRID_COLUMNS - start_col))
    return [(row, start_col + offset) for offset in range(count)]


def _parse_animation_frames(raw: object) -> list[tuple[int, int]] | None:
    if not isinstance(raw, dict):
        return None

    if "frames" in raw:
        frames_raw = raw.get("frames")
        if not isinstance(frames_raw, list) or not frames_raw:
            return None
        frames: list[tuple[int, int]] = []
        for item in frames_raw:
            if (
                isinstance(item, (list, tuple))
                and len(item) == 2
                and isinstance(item[0], int)
                and isinstance(item[1], int)
            ):
                frames.append((item[0], item[1]))
        return frames or None

    row_raw = raw.get("row")
    if not isinstance(row_raw, int) or row_raw < 0:
        return None
    start_col = raw.get("start_col", 0)
    if not isinstance(start_col, int) or start_col < 0:
        start_col = 0
    count = raw.get("count")
    if count is not None and not isinstance(count, int):
        count = None
    cols = raw.get("cols")
    if cols is not None and not isinstance(cols, list):
        cols = None
    return _coords_from_row_spec(
        row=row_raw,
        start_col=start_col,
        count=count,
        cols=cols,
    )


def _parse_named_animation(name: str, raw: object) -> CodexNamedAnimation | None:
    if not isinstance(raw, dict):
        return None
    frames = _parse_animation_frames(raw)
    if not frames:
        return None
    frame_ms_raw = raw.get("frame_ms", DEFAULT_FRAME_MS)
    try:
        frame_ms = max(40, int(frame_ms_raw))
    except (TypeError, ValueError):
        frame_ms = DEFAULT_FRAME_MS
    loops_raw = raw.get("loops", 1)
    try:
        loops = max(1, min(8, int(loops_raw)))
    except (TypeError, ValueError):
        loops = 1
    expanded = tuple(frames * loops)
    return CodexNamedAnimation(name=name, frames=expanded, frame_ms=frame_ms)


def load_codex_animations(pack_dir: Path) -> dict[str, CodexNamedAnimation]:
    """
    Return named Codex performances for a pack.

    Pack ``animations`` in ``pet.json`` override built-in defaults for the same
    name. Packs without ``pet.json`` animations still get the official-row
    defaults so ecology can resolve ``wave`` / ``waiting`` / etc.
    """
    animations: dict[str, CodexNamedAnimation] = {}
    for name, spec in DEFAULT_CODEX_ANIMATIONS.items():
        parsed = _parse_named_animation(name, spec)
        if parsed is not None:
            animations[name] = parsed

    data = _load_pet_json_object(pack_dir)
    if data is None:
        return animations

    block = data.get("animations")
    if not isinstance(block, dict):
        return animations

    for name, spec in block.items():
        if not isinstance(name, str) or not name.strip():
            continue
        parsed = _parse_named_animation(name.strip(), spec)
        if parsed is not None:
            animations[name.strip()] = parsed
    return animations


def default_codex_idle_ecology_payload() -> dict[str, list[dict]]:
    """Built-in short/long ecology entries for Codex packs without a manifest."""
    return {
        "short": [dict(entry) for entry in DEFAULT_CODEX_IDLE_ECOLOGY["short"]],
        "long": [dict(entry) for entry in DEFAULT_CODEX_IDLE_ECOLOGY["long"]],
    }


def resolve_codex_named_animation(
    pack_dir: Path,
    action_names: tuple[str, ...] | list[str],
) -> "SpriteAnimation | None":
    """
    Resolve the first matching named Codex animation to extracted frame paths.

    Used by idle ecology when Shimeji ``actions.xml`` is absent.
    """
    from shimeji_pack import SpriteAnimation

    info = codex_grid_for_pack(pack_dir)
    if info is None:
        return None

    spritesheet, grid = info
    image = load_codex_spritesheet(spritesheet)
    if image is None:
        return None

    animations = load_codex_animations(pack_dir)
    for name in action_names:
        if not isinstance(name, str) or not name.strip():
            continue
        animation = animations.get(name.strip())
        if animation is None:
            continue
        paths: list[Path] = []
        durations_ms: list[int] = []
        safe = _SAFE_ANIM_NAME.sub("_", name.strip()) or "anim"
        for index, (row, col) in enumerate(animation.frames):
            filename = f"anim_{safe}_{index:02d}_r{row}c{col}.png"
            path = _resolve_frame_path(
                pack_dir,
                spritesheet,
                image,
                grid,
                row,
                col,
                filename,
            )
            if path is None:
                continue
            paths.append(path)
            durations_ms.append(animation.frame_ms)
        if paths:
            return SpriteAnimation(paths=paths, durations_ms=durations_ms)
    return None
