"""Application-wide constants and paths for the Shimeji desktop pet.

This module re-exports the split settings and i18n packages so existing
``from config import …`` statements keep working.
"""

from __future__ import annotations

from i18n.locale import language_option_labels, localized, localized_with_pet, sprite_state_label
from i18n.strings import *  # noqa: F403
from settings.behavior import (
    AMBIENT_BUMP_PHRASES,
    AMBIENT_LAND_PHRASES,
    AMBIENT_SPEECH_PHRASES,
    get_ambient_phrase,
    get_ambient_speech_enabled,
    get_cursor_chase_chance,
    get_effective_climb_speed_px,
    get_effective_gravity_px,
    get_effective_walk_speed_px,
    get_move_tick_ms,
    get_desk_input_react_enabled,
    get_idle_ecology_enabled,
    get_long_idle_enabled,
    get_nap_enabled,
    get_quit_farewell_enabled,
    get_saved_behavior_preset,
    get_startup_entrance_enabled,
    apply_behavior_preset,
    behavior_preset_fields,
    BEHAVIOR_PRESET_CALM,
    BEHAVIOR_PRESET_CLASSIC,
    BEHAVIOR_PRESET_IDS,
    BEHAVIOR_PRESET_WORK_BUDDY,
    get_saved_pet_count,
    get_short_idle_enabled,
    get_speed_percent,
    get_typing_react_enabled,
    get_typing_sweat_enabled,
    get_game_mode_enabled,
    get_game_mode_auto_click_through,
    desk_reactions_enabled,
    set_behavior_settings,
    set_desk_input_react_enabled,
)
from settings.chat import (
    CHAT_MODELS,
    CHAT_MODEL_SUPPORTS_IMAGES,
    OPENROUTER_API_KEY,
    OPENROUTER_API_URL,
    build_chat_system_prompt,
    chat_model_supports_images,
    get_chat_context_include_active_window,
    get_chat_context_include_clipboard,
    get_chat_language,
    get_chat_model,
    get_openrouter_api_key,
    get_pet_name,
    get_pet_personality,
    has_openrouter_api_key,
    set_chat_language,
    set_chat_context_include_active_window,
    set_chat_context_include_clipboard,
    set_chat_model,
    set_openrouter_api_key,
    set_pet_name,
    set_pet_personality,
)
from settings.core import *  # noqa: F403
from settings.hotkeys import HOTKEY_ACTIONS, get_hotkey_binding, set_hotkey_binding
from settings.outlook import *  # noqa: F403
from settings.weather import *  # noqa: F403
from settings.paths import ASSETS_DIR, BUNDLE_ROOT, ENV_FILE_PATH, PROJECT_ROOT, SPRITES_ROOT
from settings.paths import SPRITE_FILES, SPRITE_OPTIONAL_STATES
from settings.startup import (
    ensure_startup_registry_matches_setting,
    get_launch_minimized,
    get_start_with_windows,
    set_launch_minimized,
    set_start_with_windows,
    should_launch_minimized,
    startup_ui_available,
)
from settings.update import get_skipped_version, get_update_check_enabled, set_skipped_version, set_update_check_enabled
from settings.persistence import (
    get_saved_pet_visible,
    get_saved_pet_sprites_dir,
    get_saved_pets_paused,
    set_saved_pet_sprites_dir,
    set_saved_pet_visible,
    set_saved_pets_paused,
)
from settings.sprites import (
    discover_sprite_packs,
    effective_pet_size,
    get_pet_opacity_percent,
    get_pet_sprites_dir,
    get_sprite_scale_percent,
    set_saved_pet_opacity_percent,
    iter_sprite_file_entries,
    pet_has_sprites,
    set_saved_pet_sprite_scale_percent,
    set_saved_pet_sprites_dir,
    sprite_pack_display_name,
)
from settings.core import format_speech_bubble_text  # noqa: F401 — re-export
from version import GITHUB_REPO, __version__

__all__ = [name for name in globals() if not name.startswith("_")]
