# py-shimeji enhancement development plan

**Status:** Phase 1–3 implemented (in tree)  
**Last updated:** 2025-12-09  
**Inspiration:** [YIERBUBU](https://github.com/) (一二和布布) — fixed-scene typing desk pet (Tauri + Canvas). This document adapts *ideas* from that project to py-shimeji’s **multi-pet Shimeji** model without reimplementing a keyboard canvas scene.

**Related code today**

| Area | Modules |
|------|---------|
| Desk activity (Windows hooks, timestamps only) | `desk_activity.py` |
| Nap + typing burst logic | `pet_life.py`, `tests/test_pet_life.py` |
| Applies reactions to nearest pet | `pet_life_controller.py` |
| Pet FSM, head pat, nap, typing huff | `pet_window.py`, `states.py` |
| Behavior persistence | `settings/behavior.py`, `.app_settings.json` → `behavior` |
| Per-pet sprites / scale | `settings/persistence.py` (`pets.N.sprite_scale_percent`), `sprite_picker_dialog.py` |
| Shimeji / Codex animations | `shimeji_pack.py`, `codex_pet.py` |
| Tray + global hotkeys | `tray.py`, `hotkeys.py` |
| Productivity integrations (differentiator) | `weather_*`, `outlook_*`, `chat_*` |

---

## Goals

1. **Delight:** richer idle “ecology,” clearer typing/activity feedback, optional startup/quit rituals.
2. **Control:** separate *motion pause* vs *desk-input reactions*; behavior presets; pet-local menus.
3. **Extensibility:** pack authors can declare idle actions without forking the app.
4. **Privacy:** preserve the existing contract — no key codes, coordinates, or mail bodies in logs; only timings/counts for desk activity.

## Non-goals

- Full **keyboard + chair canvas** scene or global key projection (YIERBUBU-specific art/layout).
- Recording or uploading keystroke content.
- Replacing PyQt6 with Tauri/Electron for this roadmap.
- Linux/macOS feature parity for low-level hooks in Phase 1–2 (document gaps; implement later).

---

## Phased roadmap

| Phase | Theme | Target outcome |
|-------|--------|----------------|
| **1** | Desk buddy polish | Tiered idle animations, typing sweat, pause input reactions |
| **2** | UX + per-pet tuning | Context menu, opacity, startup/quit micro-animations, behavior presets |
| **3** | Extensibility + focus mode | Pack metadata for idle actions, game/fullscreen heuristics, template nudges |

Dependencies: Phase 1 should land before Phase 3 pack metadata (metadata selects actions consumed by Phase 1 idle engine).

---

## Phase 1 — Desk buddy polish

### 1.1 Tiered idle animations (“ecology”)

**Problem:** Pets only show long idle via **nap** (`begin_nap` / `Zzz`) and random **ambient speech**. YIERBUBU-style short/long idle *performances* are missing.

**Behavior (proposed defaults, aligned with YIERBUBU where sensible)**

| Tier | Trigger | Cooldown / notes |
|------|---------|------------------|
| **Short idle** | Pet has been in `IDLE` or `SIT` on a ledge for **25–45 s** (random threshold per attempt) | **35%** roll; **3 min** cooldown per pet after a short idle plays |
| **Long idle** | Desk idle (from `DeskActivity`) **≥ 2 min**, pet not dragged/nap | Rotates between two action slots (e.g. “stretch” / “phone-like sit”); **does not** replace global nap (8 min / 2 min night) |
| **Nap (existing)** | Unchanged: `should_nap` in `pet_life.py` | Short/long idle **yield** when nap triggers |

**Implementation sketch**

1. **`pet_idle_ecology.py`** (new)  
   - Pure functions: thresholds, weighted pick, cooldown timestamps, tier state machine.  
   - Unit tests mirroring `tests/test_pet_life.py` style.

2. **`PetWindow`**  
   - New mode flag: `_ecology_playback` (or reuse temporary animation override).  
   - `play_ecology_action(kind: str) -> bool`: resolve animation, force `SIT` or “hold state” for duration, then restore FSM.  
   - Must respect: `_motion_paused`, `_napping`, `DRAGGED`, `FALLING`, `CLIMBING`.

3. **Animation resolution** (`shimeji_pack.py` / `codex_pet.py`)  
   - Add `resolve_named_actions(pack_root, names: tuple[str, ...]) -> SpriteAnimation | None` using existing XML parse path.  
   - Fallback order: named action → `sit` group → single-frame sit → skip ecology for this tick.  
   - Phase 1 hardcoded name lists (see table below). Phase 3 reads pack metadata.

**Phase 1 default Shimeji action name lists** (first match per action via existing priority helper)

| Ecology kind | Candidate `actions.xml` names |
|--------------|-----------------------------|
| `tea` / `drink` | `EatHoney`, `Drink`, `SitAndEat` |
| `stretch` | `SitAndReach`, `SitAndLookUp`, `Sprawl` |
| `stretch_long` | `SitWhileDanglingLegs`, `Sprawl`, `Sleep` (non-nap context) |
| `phone` | `SitAndLookAtMouse`, `Sit`, `SitWithLegsDown` |

Codex: map ecology kinds to **row indices** via `pet.json` `animations` + `idle_ecology` (defaults to official rows when `idle_ecology` is absent).

4. **`PetLifeController._tick`**  
   - After nap/typing logic, for each visible non-paused pet: evaluate ecology timers using **per-pet** last-motion time (pet FSM idle time + global desk idle for long tier).  
   - Only one pet should play **long idle** at a time (closest to cursor or round-robin).

**Settings** (`.app_settings.json` → `behavior`)

```json
{
  "behavior": {
    "idle_ecology_enabled": true,
    "short_idle_enabled": true,
    "long_idle_enabled": true
  }
}
```

**UI:** three checkboxes under **Pet behavior…** (`behavior_settings_dialog.py`), with hint text. i18n keys in `i18n/strings.py` (en / zh-Hans / zh-Hant).

**Acceptance criteria**

- [x] Short idle fires only within configured window and respects cooldown.  
- [x] Long idle fires at 2 min desk idle; waking desk resets long-idle scheduling.  
- [x] Nap still wins at 8 min / 2 min night.  
- [x] Ecology disabled → no regression vs current build.  
- [x] `pytest tests/` green; new `tests/test_idle_ecology.py`.

---

### 1.2 Typing “sweat” / effort visual

**Problem:** `react_to_typing()` shows phrase + brief sit only; YIERBUBU adds sustained **sweat** overlay.

**Behavior**

- When `is_typing_burst` fires (existing 3 s window in `pet_life.py`), start **effort state** for **~4 s** or until burst ends + fade.  
- Optional: re-trigger fade extension if a new burst starts while active.  
- Visual options (implement **A** first):  
  - **A.** Speech bubble tail + sweat phrase from `AMBIENT_SPEECH_PHRASES` category `typing_effort`  
  - **B.** Small pixmap overlay drawn in `paintEvent` (2–3 frames cycle)  
  - **C.** Prefer `actions.xml` action named `Sweat` / `SitAndSweat` if pack provides it  

**Implementation**

- `PetWindow`: `_effort_until_ms`, `_effort_fade`; hook in `react_to_typing` and `paintEvent`.  
- `settings/behavior.py`: `typing_sweat_enabled` (default `true` when `typing_react_enabled`).

**Acceptance criteria**

- [x] Burst detection unchanged (`tests/test_pet_life.py` still pass).  
- [x] Effort visible only when typing react enabled and pet `can_react_to_typing()`.  
- [x] No extra data collected beyond existing key timestamps.

---

### 1.3 Pause desk-input reactions (not motion)

**Problem:** **Pause pets** stops all motion; users want pets visible but **not** reacting to hooks during meetings (YIERBUBU: pause 键鼠响应).

**Behavior**

| Setting | Motion | Desk hooks reactions | Chase / walk |
|---------|--------|----------------------|--------------|
| Pause pets (existing) | Frozen sit | Off (implicit) | Off |
| **Input react pause (new)** | Normal | Off | Normal |

**Implementation**

- `settings/behavior.py`: `desk_input_react_enabled` (default `true`) or inverse `desk_input_paused`.  
- `PetLifeController._tick`: gate typing/look/notice_action paths on this flag; **still** run nap logic if desired (product decision: **default nap uses desk idle even when reactions paused** — document in UI).  
- Tray: toggle **Pause desk reactions** near **Pause pets**; optional hotkey in `settings/hotkeys.py`.  
- `get_typing_react_enabled()` effective = `typing_react_enabled && desk_input_react_enabled`.

**Acceptance criteria**

- [x] Motion pause unchanged.  
- [x] With reactions paused, pets do not call `look_toward` / `notice_action` / `react_to_typing`.  
- [x] Setting persists and applies without restart.

---

### 1.4 “Look-at” polish (lightweight)

**Problem:** `look_toward` only flips facing; optional subtle attention cue.

**Scope (Phase 1 minimal)**

- On `notice_action("key"|"click")`, if pet is `IDLE`/`SIT`, play **one cycle** of idle animation or 200 ms scale squash (1.0 → 1.02 → 1.0) without new assets.

**Acceptance criteria**

- [x] No per-key layout or key identity used.  
- [x] Does not interrupt ecology or nap playback.

---

## Phase 2 — UX and per-pet tuning

### 2.1 Pet context menu (right-click)

**Problem:** Right-click opens **tray menu at pet** today; expand pet-specific actions.

**Menu items (proposed)**

- Hide this pet / Show this pet  
- Reset this pet position  
- Change sprites… (opens picker for `pet_index`)  
- Pet behavior… (global dialog, optionally anchored to pet — existing pattern)  
- Separator  
- Submenu: **Pause desk reactions** (global toggle)  
- Open chat with {name}  

**Implementation:** `pet_window.py` `contextMenuEvent` or refactor shared builder in `tray.py` (`build_pet_context_menu(pet_index) -> QMenu`).

**Acceptance criteria**

- [x] Click-through still blocks drag; menu works when click-through off.  
- [x] Labels respect UI language.

---

### 2.2 Per-pet opacity

**Problem:** Scale exists (`sprite_scale_percent` in sprite picker); opacity helps multi-pet layouts.

**Settings:** `pets."N".opacity_percent` (25–100, default 100).

**Implementation:** `PetWindow` set `setWindowOpacity` on change; slider in sprite picker or pet context menu.

**Acceptance criteria**

- [x] Persisted in `.app_settings.json`.  
- [x] Survives reload sprites / behavior apply.

---

### 2.3 Startup and quit micro-animations

**Problem:** YIERBUBU entrance/exit rituals; py-shimeji should stay lightweight.

**Startup (optional)**

- Settings: `behavior.startup_entrance_enabled` (default `false` for backwards compatibility).  
- On first `show()` after launch: pet walks from off-screen edge to saved/initial ledge over ~1.5 s (`WALKING`), then normal FSM.

**Quit (optional)**

- Tray **Quit**: if `behavior.quit_farewell_enabled`, play **walk toward bottom** or `Sit` + bubble (`get_ambient_phrase("farewell")`), then `QTimer.singleShot` → quit. Max **2.5 s** timeout force quit.

**Acceptance criteria**

- [x] Disabled → immediate quit/show as today.  
- [x] Does not block force-kill or updater restart.

---

### 2.4 Behavior presets

**UI:** dropdown in **Pet behavior…**: `Classic Shimeji`, `Work buddy`, `Calm`.

| Preset | Ecology | Typing react | Sweat | Chase | Ambient speech |
|--------|-----------|--------------|-------|-------|----------------|
| Classic | off | off | off | default | default |
| Work buddy | on | on | on | lower | on |
| Calm | short only | on | off | min | off |

**Implementation:** `apply_behavior_preset(name)` writes batch to `set_behavior_settings`; user edits after apply do not overwrite preset name until they pick another preset.

---

### 2.5 Per-pet scale in behavior UI (optional)

Scale already in **Change sprites** flow. If users miss it: show read-only label in behavior dialog linking to sprite picker — avoid duplicate sliders unless UX testing asks for it.

---

## Phase 3 — Extensibility and focus mode

### 3.1 Pack metadata: `idle_ecology`

**Files:** optional `ecology.json` or `pet.json` extension (Codex).

```json
{
  "idle_ecology": {
    "short": [
      { "id": "tea", "actions": ["EatHoney"], "weight": 2, "duration_ms": 5350 },
      { "id": "stretch", "actions": ["SitAndReach"], "weight": 2 }
    ],
    "long": [
      { "id": "fishing", "actions": ["SitWhileDanglingLegs"], "weight": 1 },
      { "id": "phone", "actions": ["SitAndLookAtMouse"], "weight": 1 }
    ],
    "character_filter": {
      "makeup": { "actions": ["…"], "pack_tag": "yier_only" }
    }
  }
}
```

**Implementation**

- `shimeji_pack.load_ecology_manifest(pack_root) -> EcologyManifest | None`  
- `pet_idle_ecology.pick_short(manifest, pet_index)` replaces hardcoded lists.  
- Document in `README.md` § Sprites (author-facing).

**Acceptance criteria**

- [x] Packs without manifest use Phase 1 defaults.  
- [x] Invalid action names skipped without crash.

---

### 3.2 Multi-pet “greeting” / handoff

**Trigger ideas**

- User changes **visible** pet count or completes sprite reload.  
- Two pets within **N px** on same ledge: low-rate `notice_action` → brief bump (existing peer collision).

**Scope:** reuse nudge physics in `pet_window.py`; optional 1 s synchronized `walk` toward each other — no cinematic switch.

---

### 3.3 Cheek / body hit zones

Extend head pat (`HEAD_PAT_ZONE_RATIO`):

| Zone | Y fraction | Gesture | Result |
|------|------------|---------|--------|
| Head | top 25% | short drag | pat (existing) |
| Cheek | 25–45% | short drag | cheek phrase + squash |
| Body | below 45% | drag | pick up (existing) |

Constants in `settings/core.py`; tests for zone math only.

---

### 3.4 Game / fullscreen focus mode

**Behavior:** When foreground window is fullscreen (`Win32` heuristic: monitor size + borderless), optionally auto-enable:

- `desk_input_paused`  
- click-through (if user enabled “game mode auto click-through”)  

**Settings:** `behavior.game_mode_enabled`, `behavior.game_mode_auto_click_through`.

**Risks:** false positives on media apps. Mitigation: tray toggle + 5 s undo toast.

**Platform:** Windows first; stub no-op on other OS with tray note “Windows only”.

---

### 3.5 Contextual chat nudges (differentiator)

**Not** YIERBUBU scope — leverage existing monitors:

| Signal | Local rule | Pet surface |
|--------|------------|-------------|
| Typing burst ended | idle 30 s after effort | optional one-shot bubble (no LLM) |
| HKO warning new | `weather_monitor` | bubble + existing actions |
| Outlook meeting ≤ 5 min | `outlook_poll_worker` | bubble on chosen pet |
| Long desk idle 2 min | ecology or template | “Break?” phrase |

**Guardrails:** respect `ambient_speech_enabled`, do not spam (cooldowns). LLM optional later; Phase 3 = template strings only.

---

## Cross-cutting concerns

### Privacy and security

- Desk activity: keep `ActivitySnapshot` free of VK codes and coordinates in exported snapshots.  
- Ecology and sweat: no new network calls.  
- Chat nudges: if LLM added later, reuse existing OpenRouter path only on user-initiated chat.  
- Update README **Privacy** table when new settings store user choices (no new secret fields).

### Internationalization

All new tray, dialog, and bubble strings need **en**, **zh-Hans**, **zh-Hant** entries in `i18n/strings.py`. Behavior hints should explain desk-input pause vs motion pause clearly.

### Performance

- Ecology timers tick at existing `PetLifeController` **200 ms**; avoid per-frame work.  
- Named action resolution: cache `EcologyManifest` per `sprites_dir` on load.

### Testing strategy

| Layer | Tests |
|-------|--------|
| Pure logic | `pet_idle_ecology.py`, preset mapping |
| Regression | `test_pet_life.py`, `test_states.py` |
| Pack parse | `test_shimeji_pack.py` — manifest + unknown actions |
| Manual | Windows: typing burst, nap vs short idle, tray toggles, 2–4 pets, click-through |

### Documentation updates (on implementation)

- `README.md`: Controls, Pet behavior settings, Sprites (ecology manifest).  
- This file: checkboxes and phase status.

---

## Suggested implementation order (tickets)

1. **DESK-1** — `desk_input_react_enabled` + tray toggle + tests. ✅  
2. **DESK-2** — `pet_idle_ecology.py` + Shimeji action resolution + PetWindow playback. ✅  
3. **DESK-3** — Behavior UI toggles + i18n for ecology. ✅  
4. **DESK-4** — Typing sweat / effort visual. ✅  
5. **UX-1** — Pet context menu refactor. ✅  
6. **UX-2** — Opacity per pet. ✅  
7. **UX-3** — Startup / quit rituals + presets. ✅  
8. **EXT-1** — `idle_ecology` manifest + docs. ✅  
9. **EXT-2** — Game mode heuristic (Windows). ✅  
10. **EXT-3** — Template contextual nudges (weather/outlook/typing). ✅

---

## Out of scope backlog (explicit)

- Canvas keyboard scene, key projection, character-exclusive 4.7 s switch cinematic.  
- macOS Input Monitoring UX parity with YIERBUBU.  
- Wayland global input on Linux.  
- Bundled IP characters (一二 / 布布); community packs only.

---

## Revision log

| Date | Change |
|------|--------|
| 2025-12-09 | Initial draft from YIERBUBU feature review |