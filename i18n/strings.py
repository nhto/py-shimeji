"""Localized UI label dictionaries."""

from __future__ import annotations

CHAT_DEFAULT_LANGUAGE: str = "zh-Hant"

CHAT_LANGUAGES: list[tuple[str, str]] = [
    ("en", "English"),
    ("zh-Hans", "Simplified Chinese"),
    ("zh-Hant", "Traditional Chinese"),
]

CHAT_LANGUAGE_INSTRUCTIONS: dict[str, str] = {
    "en": "Always reply in English, regardless of the language the user writes in.",
    "zh-Hans": "Always reply in Simplified Chinese (简体中文), regardless of the language the user writes in.",
    "zh-Hant": "Always reply in Traditional Chinese (繁體中文), regardless of the language the user writes in.",
}

CHAT_GREETINGS: dict[str, str] = {
    "en": (
        "Hi! I'm {name}. Ask me anything — I'm happy to chat while I hang out on your desktop."
    ),
    "zh-Hans": "你好！我是 {name}。随便问我什么吧——我很乐意一边陪你逛桌面一边聊天。",
    "zh-Hant": "你好！我是 {name}。隨便問我什麼吧——我很樂意一邊陪你逛桌面一邊聊天。",
}

CHAT_NO_API_KEY_GREETINGS: dict[str, str] = {
    "en": (
        "Hi! I'm {name}. I'd love to chat, but no OpenRouter API key is set yet. "
        "Use Preference in the tray menu to add one."
    ),
    "zh-Hans": (
        "你好！我是 {name}。我很想聊天，但还没有配置 OpenRouter API 密钥。"
        "请在托盘菜单中选择「偏好设置」进行设置。"
    ),
    "zh-Hant": (
        "你好！我是 {name}。我很想聊天，但還沒有設定 OpenRouter API 金鑰。"
        "請在系統匣選單中選擇「偏好設定」進行設定。"
    ),
}

CHAT_NO_API_KEY_SEND_LABELS: dict[str, str] = {
    "en": "Add your OpenRouter API key from Preference in the tray menu to chat.",
    "zh-Hans": "请从托盘菜单的「偏好设置」设置 OpenRouter API 密钥后再聊天。",
    "zh-Hant": "請從系統匣選單的「偏好設定」設定 OpenRouter API 金鑰後再聊天。",
}

CHAT_STATUS_ONLINE_LABELS: dict[str, str] = {
    "en": "Online",
    "zh-Hans": "在线",
    "zh-Hant": "線上",
}

CHAT_STATUS_OFFLINE_LABELS: dict[str, str] = {
    "en": "No API key",
    "zh-Hans": "未配置密钥",
    "zh-Hant": "未設定金鑰",
}

CHAT_STATUS_TYPING_LABELS: dict[str, str] = {
    "en": "Typing...",
    "zh-Hans": "正在回复...",
    "zh-Hant": "正在回覆...",
}

CHAT_TYPING_PHRASE_LABELS: dict[str, str] = {
    "en": "{name} is thinking",
    "zh-Hans": "{name} 正在思考",
    "zh-Hant": "{name} 正在思考",
}

CHAT_TYPING_INTERVAL_MS: int = 380

TRAY_NO_API_KEY_TITLE_LABELS: dict[str, str] = {
    "en": "py-shimeji — chat unavailable",
    "zh-Hans": "py-shimeji — 无法聊天",
    "zh-Hant": "py-shimeji — 無法聊天",
}

TRAY_NO_API_KEY_MESSAGE_LABELS: dict[str, str] = {
    "en": (
        "Open Preference in the tray menu to add an OpenRouter API key and chat with {name}."
    ),
    "zh-Hans": "在托盘菜单中打开「偏好设置」以添加 OpenRouter API 密钥并与 {name} 聊天。",
    "zh-Hant": "在系統匣選單中開啟「偏好設定」以新增 OpenRouter API 金鑰並與 {name} 聊天。",
}

TRAY_API_KEY_SAVED_MESSAGE_LABELS: dict[str, str] = {
    "en": "OpenRouter API key saved. You can chat with {name} now.",
    "zh-Hans": "OpenRouter API 密钥已保存。现在可以与 {name} 聊天了。",
    "zh-Hant": "OpenRouter API 金鑰已儲存。現在可以與 {name} 聊天了。",
}

TRAY_API_KEY_CLEARED_MESSAGE_LABELS: dict[str, str] = {
    "en": "OpenRouter API key removed. Chat is disabled.",
    "zh-Hans": "OpenRouter API 密钥已移除。聊天功能已禁用。",
    "zh-Hant": "OpenRouter API 金鑰已移除。聊天功能已停用。",
}

TRAY_PREFERENCES_SAVED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Preferences saved.",
    "zh-Hans": "偏好设置已保存。",
    "zh-Hant": "偏好設定已儲存。",
}

TRAY_HIDE_PET_LABELS: dict[str, str] = {
    "en": "Hide Pet {index}",
    "zh-Hans": "隐藏宠物 {index}",
    "zh-Hant": "隱藏寵物 {index}",
}

TRAY_SHOW_PET_LABELS: dict[str, str] = {
    "en": "Show Pet {index}",
    "zh-Hans": "显示宠物 {index}",
    "zh-Hant": "顯示寵物 {index}",
}

TRAY_TOGGLE_ALL_PETS_TOOLTIP_LABELS: dict[str, str] = {
    "en": "The shortcut shows or hides all pets.",
    "zh-Hans": "该快捷键会显示或隐藏全部宠物。",
    "zh-Hant": "該快捷鍵會顯示或隱藏全部寵物。",
}

TRAY_CHANGE_SPRITES_LABELS: dict[str, str] = {
    "en": "Change Pet {index} sprites...",
    "zh-Hans": "更改宠物 {index} 形象...",
    "zh-Hant": "更改寵物 {index} 形象...",
}

TRAY_SELECT_SPRITES_TITLE_LABELS: dict[str, str] = {
    "en": "Select sprite folder for Pet {index}",
    "zh-Hans": "选择宠物 {index} 的形象文件夹",
    "zh-Hant": "選擇寵物 {index} 的形象資料夾",
}

SPRITE_PICKER_TITLE_LABELS: dict[str, str] = {
    "en": "Pet {index} appearance",
    "zh-Hans": "宠物 {index} 形象",
    "zh-Hant": "寵物 {index} 形象",
}

SPRITE_PICKER_INTRO_LABELS: dict[str, str] = {
    "en": "Choose a sprite set, or browse for a custom folder.",
    "zh-Hans": "选择一套形象，或浏览自定义文件夹。",
    "zh-Hant": "選擇一套形象，或瀏覽自訂資料夾。",
}

SPRITE_PICKER_SCALE_LABELS: dict[str, str] = {
    "en": "Sprite size: {value}%",
    "zh-Hans": "形象大小：{value}%",
    "zh-Hant": "形象大小：{value}%",
}

SPRITE_PICKER_SCALE_HINT_LABELS: dict[str, str] = {
    "en": "Some packs look too small or large at the default size. Adjust here.",
    "zh-Hans": "部分形象包在默认大小下会显得过小或过大，可在此调整。",
    "zh-Hant": "部分形象包在預設大小下會顯得過小或過大，可在此調整。",
}

SPRITE_PICKER_OPACITY_LABELS: dict[str, str] = {
    "en": "Opacity: {value}%",
    "zh-Hans": "透明度：{value}%",
    "zh-Hant": "透明度：{value}%",
}

SPRITE_PICKER_OPACITY_HINT_LABELS: dict[str, str] = {
    "en": "Window transparency for this pet (25–100%).",
    "zh-Hans": "该宠物的窗口透明度（25–100%）。",
    "zh-Hant": "該寵物的視窗透明度（25–100%）。",
}

SPRITE_PICKER_OPACITY_RESET_LABELS: dict[str, str] = {
    "en": "Reset opacity",
    "zh-Hans": "重置透明度",
    "zh-Hant": "重設透明度",
}

SPRITE_PICKER_SCALE_RESET_LABELS: dict[str, str] = {
    "en": "Reset to 100%",
    "zh-Hans": "重置为 100%",
    "zh-Hant": "重設為 100%",
}

SPRITE_PICKER_FILES_HEADING_LABELS: dict[str, str] = {
    "en": "PNG files in the folder",
    "zh-Hans": "文件夹中的 PNG 文件",
    "zh-Hant": "資料夾中的 PNG 檔案",
}

SPRITE_STATE_LABELS: dict[str, dict[str, str]] = {
    "idle": {"en": "Idle", "zh-Hans": "待机", "zh-Hant": "待機"},
    "walk": {"en": "Walk", "zh-Hans": "行走", "zh-Hant": "行走"},
    "climb": {"en": "Climb", "zh-Hans": "攀爬", "zh-Hant": "攀爬"},
    "sit": {"en": "Sit", "zh-Hans": "坐下", "zh-Hant": "坐下"},
    "fall": {"en": "Fall", "zh-Hans": "下落", "zh-Hant": "下落"},
    "drag": {"en": "Drag", "zh-Hans": "拖拽", "zh-Hant": "拖曳"},
}

SPRITE_PICKER_OPTIONAL_LABELS: dict[str, str] = {
    "en": "optional",
    "zh-Hans": "可选",
    "zh-Hant": "選用",
}

SPRITE_PICKER_BROWSE_LABELS: dict[str, str] = {
    "en": "Browse folder…",
    "zh-Hans": "浏览文件夹…",
    "zh-Hant": "瀏覽資料夾…",
}

SPRITE_PICKER_APPLY_LABELS: dict[str, str] = {
    "en": "Apply",
    "zh-Hans": "应用",
    "zh-Hant": "套用",
}

SPRITE_PICKER_CANCEL_LABELS: dict[str, str] = {
    "en": "Cancel",
    "zh-Hans": "取消",
    "zh-Hant": "取消",
}

SPRITE_PICKER_INVALID_FOLDER_LABELS: dict[str, str] = {
    "en": (
        "That folder does not contain py-shimeji PNGs (idle_1.png, …), "
        "a Shimeji pack (conf/actions.xml plus image files), "
        "or a Codex Pet pack (pet.json plus spritesheet.webp/png)."
    ),
    "zh-Hans": (
        "该文件夹不包含 py-shimeji 的 PNG（idle_1.png 等）、"
        "Shimeji 形象包（conf/actions.xml 与图片文件），"
        "或 Codex Pet 包（pet.json 与 spritesheet.webp/png）。"
    ),
    "zh-Hant": (
        "該資料夾不包含 py-shimeji 的 PNG（idle_1.png 等）、"
        "Shimeji 形象包（conf/actions.xml 與圖片檔案），"
        "或 Codex Pet 包（pet.json 與 spritesheet.webp/png）。"
    ),
}

SPRITE_PICKER_SHIMEJI_HINT_LABELS: dict[str, str] = {
    "en": "Shimeji pack detected — frames are mapped from actions.xml automatically.",
    "zh-Hans": "已识别 Shimeji 形象包 — 将自动从 actions.xml 映射帧。",
    "zh-Hant": "已識別 Shimeji 形象包 — 將自動從 actions.xml 對應幀。",
}

SPRITE_PICKER_CODEX_HINT_LABELS: dict[str, str] = {
    "en": "Codex Pet pack detected — frames are sliced from the spritesheet automatically.",
    "zh-Hans": "已识别 Codex Pet 包 — 将自动从 spritesheet 切片映射帧。",
    "zh-Hant": "已識別 Codex Pet 包 — 將自動從 spritesheet 切片對應幀。",
}

SPRITE_PICKER_IMPORT_LABELS: dict[str, str] = {
    "en": "Convert to py-shimeji PNGs…",
    "zh-Hans": "转换为 py-shimeji PNG…",
    "zh-Hant": "轉換為 py-shimeji PNG…",
}

SPRITE_PICKER_IMPORT_DONE_LABELS: dict[str, str] = {
    "en": "Converted sprite pack to:\n{path}",
    "zh-Hans": "已将形象包转换到：\n{path}",
    "zh-Hant": "已將形象包轉換到：\n{path}",
}

SPRITE_PICKER_IMPORT_FAILED_LABELS: dict[str, str] = {
    "en": "Could not convert that sprite pack.",
    "zh-Hans": "无法转换该形象包。",
    "zh-Hant": "無法轉換該形象包。",
}

TRAY_CHAT_LABELS: dict[str, str] = {
    "en": "Chat with {name}",
    "zh-Hans": "与 {name} 聊天",
    "zh-Hant": "與 {name} 聊天",
}

TRAY_CHANGE_PET_NAME_LABELS: dict[str, str] = {
    "en": "Change pet name...",
    "zh-Hans": "更改宠物名称...",
    "zh-Hant": "更改寵物名稱...",
}

TRAY_CHANGE_PET_NAME_FOR_LABELS: dict[str, str] = {
    "en": "Change {name}'s name...",
    "zh-Hans": "更改 {name} 的名称...",
    "zh-Hant": "更改 {name} 的名稱...",
}

TRAY_PET_NAME_SAVED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Pet name updated to {name}.",
    "zh-Hans": "宠物名称已更新为 {name}。",
    "zh-Hant": "寵物名稱已更新為 {name}。",
}

PET_NAME_DIALOG_TITLE_LABELS: dict[str, str] = {
    "en": "Pet name",
    "zh-Hans": "宠物名称",
    "zh-Hant": "寵物名稱",
}

PET_NAME_DIALOG_INTRO_LABELS: dict[str, str] = {
    "en": "Choose a display name for this pet. It appears in menus and speech bubbles.",
    "zh-Hans": "为这只宠物设置显示名称，会出现在菜单和气泡文字中。",
    "zh-Hant": "為這隻寵物設定顯示名稱，會出現在選單與氣泡文字中。",
}

PET_NAME_DIALOG_PERSONALITY_LABELS: dict[str, str] = {
    "en": "Personality (optional)",
    "zh-Hans": "性格（可选）",
    "zh-Hant": "性格（可選）",
}

PET_NAME_DIALOG_PERSONALITY_HINT_LABELS: dict[str, str] = {
    "en": "A short line added to the chat system prompt, e.g. tone, quirks, or backstory.",
    "zh-Hans": "一行简短描述，会加入聊天系统提示，例如语气、习惯或背景。",
    "zh-Hant": "一行簡短描述，會加入聊天系統提示，例如語氣、習慣或背景。",
}

PET_NAME_DIALOG_FIELD_LABELS: dict[str, str] = {
    "en": "Name",
    "zh-Hans": "名称",
    "zh-Hant": "名稱",
}

PET_NAME_DIALOG_SAVE_LABELS: dict[str, str] = {
    "en": "Save",
    "zh-Hans": "保存",
    "zh-Hant": "儲存",
}

PET_NAME_DIALOG_CANCEL_LABELS: dict[str, str] = {
    "en": "Cancel",
    "zh-Hans": "取消",
    "zh-Hant": "取消",
}

TRAY_PREFERENCE_LABELS: dict[str, str] = {
    "en": "Preference",
    "zh-Hans": "偏好设置",
    "zh-Hant": "偏好設定",
}

TRAY_BEHAVIOR_LABELS: dict[str, str] = {
    "en": "Pet behavior...",
    "zh-Hans": "宠物行为...",
    "zh-Hant": "寵物行為...",
}

TRAY_BEHAVIOR_SAVED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Pet behavior settings saved.",
    "zh-Hans": "宠物行为设置已保存。",
    "zh-Hant": "寵物行為設定已儲存。",
}

BEHAVIOR_DIALOG_TITLE_LABELS: dict[str, str] = {
    "en": "Pet behavior",
    "zh-Hans": "宠物行为",
    "zh-Hant": "寵物行為",
}

BEHAVIOR_DIALOG_INTRO_LABELS: dict[str, str] = {
    "en": "Adjust how pets move and interact on your desktop.",
    "zh-Hans": "调整宠物在桌面上的移动与互动方式。",
    "zh-Hant": "調整寵物在桌面上的移動與互動方式。",
}

BEHAVIOR_SPEED_LABELS: dict[str, str] = {
    "en": "Movement speed: {value}%",
    "zh-Hans": "移动速度：{value}%",
    "zh-Hant": "移動速度：{value}%",
}

BEHAVIOR_SPEED_HINT_LABELS: dict[str, str] = {
    "en": "Walk, climb, and fall speed.",
    "zh-Hans": "行走、攀爬与下落速度。",
    "zh-Hant": "行走、攀爬與下落速度。",
}

BEHAVIOR_CHASE_LABELS: dict[str, str] = {
    "en": "Cursor chase chance: {value}%",
    "zh-Hans": "追逐鼠标概率：{value}%",
    "zh-Hant": "追逐滑鼠機率：{value}%",
}

BEHAVIOR_CHASE_HINT_LABELS: dict[str, str] = {
    "en": "How often idle pets walk toward your cursor.",
    "zh-Hans": "待机宠物走向鼠标的频率。",
    "zh-Hant": "待機寵物走向滑鼠的頻率。",
}

BEHAVIOR_PET_COUNT_LABELS: dict[str, str] = {
    "en": "Number of pets",
    "zh-Hans": "宠物数量",
    "zh-Hant": "寵物數量",
}

BEHAVIOR_PET_COUNT_HINT_LABELS: dict[str, str] = {
    "en": "Between {min} and {max}. Extra pets appear immediately.",
    "zh-Hans": "范围 {min}–{max}。额外的宠物会立即出现。",
    "zh-Hant": "範圍 {min}–{max}。額外的寵物會立即出現。",
}

BEHAVIOR_AMBIENT_LABELS: dict[str, str] = {
    "en": "Ambient speech bubbles",
    "zh-Hans": "随机说话气泡",
    "zh-Hant": "隨機說話氣泡",
}

BEHAVIOR_AMBIENT_HINT_LABELS: dict[str, str] = {
    "en": "Pets occasionally say short phrases while wandering.",
    "zh-Hans": "宠物闲逛时会偶尔说些简短的话。",
    "zh-Hant": "寵物閒逛時會偶爾說些簡短的話。",
}

BEHAVIOR_TYPING_LABELS: dict[str, str] = {
    "en": "React to keyboard and mouse",
    "zh-Hans": "跟随键盘和鼠标做出反应",
    "zh-Hant": "跟隨鍵盤和滑鼠做出反應",
}

BEHAVIOR_TYPING_HINT_LABELS: dict[str, str] = {
    "en": "The nearest pet turns toward the cursor and moves in place when you type, click, or scroll. A long fast burst makes it huff. Keys and clicks are not recorded.",
    "zh-Hans": "离光标最近的宠物会转向光标，并在打字、点击或滚动时原地动一下。连续快速打字会让它喘口气。不会记录按键或点击内容。",
    "zh-Hant": "離游標最近的寵物會轉向游標，並在打字、點擊或捲動時原地動一下。連續快速打字會讓牠喘口氣。不會記錄按鍵或點擊內容。",
}

BEHAVIOR_NAP_LABELS: dict[str, str] = {
    "en": "Doze when the desk is idle",
    "zh-Hans": "长时间无操作时打盹",
    "zh-Hant": "長時間無操作時打盹",
}

BEHAVIOR_NAP_HINT_LABELS: dict[str, str] = {
    "en": "Pets sit with Zzz after 8 quiet minutes, or 2 minutes between 11pm and 5am. Mouse, typing, or a click wakes them.",
    "zh-Hans": "闲置 8 分钟后坐下打盹；晚上 11 点到凌晨 5 点只需 2 分钟。移动鼠标、打字或点击即可唤醒。",
    "zh-Hant": "閒置 8 分鐘後坐下打盹；晚上 11 點到凌晨 5 點只需 2 分鐘。移動滑鼠、打字或點擊即可喚醒。",
}

BEHAVIOR_DESK_REACT_LABELS: dict[str, str] = {
    "en": "Pause desk reactions (keep walking)",
    "zh-Hans": "暂停键盘/鼠标反应（仍可移动）",
    "zh-Hant": "暫停鍵盤/滑鼠反應（仍可移動）",
}

BEHAVIOR_DESK_REACT_HINT_LABELS: dict[str, str] = {
    "en": "Pets keep wandering but ignore global typing and mouse mirroring. Nap timing still uses desk idle.",
    "zh-Hans": "宠物继续活动，但不再跟随全局打字和鼠标。打盹仍按电脑闲置时间计算。",
    "zh-Hant": "寵物繼續活動，但不再跟隨全局打字和滑鼠。打盹仍按電腦閒置時間計算。",
}

BEHAVIOR_ECOLOGY_LABELS: dict[str, str] = {
    "en": "Idle ecology animations",
    "zh-Hans": "闲置小剧场",
    "zh-Hant": "閒置小劇場",
}

BEHAVIOR_ECOLOGY_HINT_LABELS: dict[str, str] = {
    "en": "Short breaks (tea, stretch…) while a pet rests; longer skits after 2 quiet minutes.",
    "zh-Hans": "宠物安静一会儿时随机喝茶、伸懒腰等；电脑闲置满 2 分钟播放较长待机动作。",
    "zh-Hant": "寵物安靜一會兒時隨機喝茶、伸懶腰等；電腦閒置滿 2 分鐘播放較長待機動作。",
}

BEHAVIOR_SHORT_IDLE_LABELS: dict[str, str] = {
    "en": "Short idle skits (25–45 s)",
    "zh-Hans": "短待机（约 25–45 秒）",
    "zh-Hant": "短待機（約 25–45 秒）",
}

BEHAVIOR_LONG_IDLE_LABELS: dict[str, str] = {
    "en": "Long idle skits (2 min desk idle)",
    "zh-Hans": "长待机（电脑闲置 2 分钟）",
    "zh-Hant": "長待機（電腦閒置 2 分鐘）",
}

BEHAVIOR_TYPING_SWEAT_LABELS: dict[str, str] = {
    "en": "Sweat drops when typing fast",
    "zh-Hans": "快速打字时冒汗",
    "zh-Hant": "快速打字時冒汗",
}

BEHAVIOR_PRESET_LABELS: dict[str, str] = {
    "en": "Preset",
    "zh-Hans": "预设",
    "zh-Hant": "預設",
}

BEHAVIOR_PRESET_CUSTOM_LABELS: dict[str, str] = {
    "en": "Custom",
    "zh-Hans": "自定义",
    "zh-Hant": "自訂",
}

BEHAVIOR_PRESET_CLASSIC_LABELS: dict[str, str] = {
    "en": "Classic Shimeji",
    "zh-Hans": "经典 Shimeji",
    "zh-Hant": "經典 Shimeji",
}

BEHAVIOR_PRESET_WORK_LABELS: dict[str, str] = {
    "en": "Work buddy",
    "zh-Hans": "上班搭子",
    "zh-Hant": "上班搭子",
}

BEHAVIOR_PRESET_CALM_LABELS: dict[str, str] = {
    "en": "Calm",
    "zh-Hans": "安静",
    "zh-Hant": "安靜",
}

BEHAVIOR_STARTUP_ENTRANCE_LABELS: dict[str, str] = {
    "en": "Walk-in entrance on startup",
    "zh-Hans": "启动时从边缘走入",
    "zh-Hant": "啟動時從邊緣走入",
}

BEHAVIOR_QUIT_FAREWELL_LABELS: dict[str, str] = {
    "en": "Farewell animation when quitting",
    "zh-Hans": "退出时告别动画",
    "zh-Hant": "退出時告別動畫",
}

BEHAVIOR_GAME_MODE_LABELS: dict[str, str] = {
    "en": "Game / fullscreen focus mode",
    "zh-Hans": "游戏 / 全屏专注模式",
    "zh-Hant": "遊戲 / 全螢幕專注模式",
}

BEHAVIOR_GAME_MODE_HINT_LABELS: dict[str, str] = {
    "en": (
        "When a fullscreen app is in the foreground (Windows), automatically pause "
        "desk keyboard/mouse reactions. Restores when you leave fullscreen."
    ),
    "zh-Hans": "当前台为全屏应用（Windows）时，自动暂停键盘/鼠标反应；退出全屏后恢复。",
    "zh-Hant": "當前台為全螢幕應用（Windows）時，自動暫停鍵盤/滑鼠反應；離開全螢幕後恢復。",
}

BEHAVIOR_GAME_MODE_CLICK_THROUGH_LABELS: dict[str, str] = {
    "en": "Also enable click-through during fullscreen",
    "zh-Hans": "全屏时同时启用点击穿透",
    "zh-Hant": "全螢幕時同時啟用點擊穿透",
}

TRAY_GAME_MODE_ENTERED_TITLE_LABELS: dict[str, str] = {
    "en": "Focus mode on",
    "zh-Hans": "专注模式已开启",
    "zh-Hant": "專注模式已開啟",
}

TRAY_GAME_MODE_ENTERED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Fullscreen detected — desk reactions paused.",
    "zh-Hans": "检测到全屏 — 已暂停键鼠反应。",
    "zh-Hant": "偵測到全螢幕 — 已暫停鍵鼠反應。",
}

TRAY_GAME_MODE_EXITED_TITLE_LABELS: dict[str, str] = {
    "en": "Focus mode off",
    "zh-Hans": "专注模式已关闭",
    "zh-Hant": "專注模式已關閉",
}

TRAY_GAME_MODE_EXITED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Your previous desk reaction settings were restored.",
    "zh-Hans": "已恢复此前的键鼠反应设置。",
    "zh-Hant": "已恢復先前的鍵鼠反應設定。",
}

PET_MENU_HIDE_LABELS: dict[str, str] = {
    "en": "Hide pet {index}",
    "zh-Hans": "隐藏宠物 {index}",
    "zh-Hant": "隱藏寵物 {index}",
}

PET_MENU_SHOW_LABELS: dict[str, str] = {
    "en": "Show pet {index}",
    "zh-Hans": "显示宠物 {index}",
    "zh-Hant": "顯示寵物 {index}",
}

PET_MENU_RESET_POSITION_LABELS: dict[str, str] = {
    "en": "Reset position",
    "zh-Hans": "重置位置",
    "zh-Hant": "重設位置",
}

PET_MENU_CHANGE_SPRITES_LABELS: dict[str, str] = {
    "en": "Change sprites…",
    "zh-Hans": "更换精灵…",
    "zh-Hant": "更換精靈…",
}

PET_MENU_BEHAVIOR_LABELS: dict[str, str] = {
    "en": "Pet behavior…",
    "zh-Hans": "宠物行为…",
    "zh-Hant": "寵物行為…",
}

PET_MENU_OPACITY_LABELS: dict[str, str] = {
    "en": "Opacity",
    "zh-Hans": "透明度",
    "zh-Hant": "透明度",
}

PET_MENU_OPACITY_VALUE_LABELS: dict[str, str] = {
    "en": "{value}%",
    "zh-Hans": "{value}%",
    "zh-Hant": "{value}%",
}

PET_MENU_DESK_REACT_LABELS: dict[str, str] = {
    "en": "Pause desk reactions",
    "zh-Hans": "暂停键盘/鼠标反应",
    "zh-Hant": "暫停鍵盤/滑鼠反應",
}

PET_MENU_CHAT_LABELS: dict[str, str] = {
    "en": "Chat with {name}",
    "zh-Hans": "与 {name} 聊天",
    "zh-Hant": "與 {name} 聊天",
}

BEHAVIOR_SAVE_LABELS: dict[str, str] = {
    "en": "Save",
    "zh-Hans": "保存",
    "zh-Hant": "儲存",
}

BEHAVIOR_CANCEL_LABELS: dict[str, str] = {
    "en": "Cancel",
    "zh-Hans": "取消",
    "zh-Hant": "取消",
}

TRAY_CLICK_THROUGH_LABELS: dict[str, str] = {
    "en": "Click-through (pass mouse clicks)",
    "zh-Hans": "穿透点击（鼠标穿透）",
    "zh-Hant": "穿透點擊（滑鼠穿透）",
}

TRAY_CLICK_THROUGH_TOOLTIP_LABELS: dict[str, str] = {
    "en": "When enabled, pets ignore the mouse. Disable to drag them.",
    "zh-Hans": "启用后宠物会忽略鼠标。关闭后可拖动。",
    "zh-Hant": "啟用後寵物會忽略滑鼠。關閉後可拖動。",
}

TRAY_RESET_POSITION_LABELS: dict[str, str] = {
    "en": "Reset position",
    "zh-Hans": "重置位置",
    "zh-Hant": "重置位置",
}

TRAY_RESET_POSITION_TOOLTIP_LABELS: dict[str, str] = {
    "en": "Move every pet to the lower-right of the main screen.",
    "zh-Hans": "把所有宠物移回主屏幕右下角。",
    "zh-Hant": "把所有寵物移回主畫面右下角。",
}

TRAY_PAUSE_PETS_LABELS: dict[str, str] = {
    "en": "Pause pets (reduce motion)",
    "zh-Hans": "暂停宠物（减少动画）",
    "zh-Hant": "暫停寵物（減少動畫）",
}

TRAY_PAUSE_PETS_TOOLTIP_LABELS: dict[str, str] = {
    "en": (
        "Pets stay still for meetings or accessibility. "
        "Disable click-through to drag them while paused."
    ),
    "zh-Hans": "宠物保持静止，适合开会或无障碍使用。关闭穿透点击后可拖动它们。",
    "zh-Hant": "寵物保持靜止，適合開會或無障礙使用。關閉穿透點擊後可拖動牠們。",
}

TRAY_DESK_REACT_LABELS: dict[str, str] = {
    "en": "Pause desk reactions",
    "zh-Hans": "暂停键盘/鼠标反应",
    "zh-Hant": "暫停鍵盤/滑鼠反應",
}

TRAY_DESK_REACT_TOOLTIP_LABELS: dict[str, str] = {
    "en": "Pets keep moving but ignore typing and mouse mirroring.",
    "zh-Hans": "宠物继续活动，但不再跟随打字和鼠标。",
    "zh-Hant": "寵物繼續活動，但不再跟隨打字和滑鼠。",
}

TRAY_START_WITH_WINDOWS_LABELS: dict[str, str] = {
    "en": "Start with Windows",
    "zh-Hans": "开机时启动",
    "zh-Hant": "開機時啟動",
}

TRAY_START_WITH_WINDOWS_TOOLTIP_LABELS: dict[str, str] = {
    "en": "Add py-shimeji to your Windows logon startup programs.",
    "zh-Hans": "将 py-shimeji 添加到 Windows 登录启动项。",
    "zh-Hant": "將 py-shimeji 加入 Windows 登入啟動項目。",
}

TRAY_LAUNCH_MINIMIZED_LABELS: dict[str, str] = {
    "en": "Launch minimized to tray",
    "zh-Hans": "启动时最小化到托盘",
    "zh-Hant": "啟動時最小化到系統匣",
}

TRAY_LAUNCH_MINIMIZED_TOOLTIP_LABELS: dict[str, str] = {
    "en": "Start with pets hidden. Show them from the tray menu when ready.",
    "zh-Hans": "启动时隐藏宠物。准备好后可通过托盘菜单显示。",
    "zh-Hant": "啟動時隱藏寵物。準備好後可從系統匣選單顯示。",
}

TRAY_QUIT_LABELS: dict[str, str] = {
    "en": "Quit",
    "zh-Hans": "退出",
    "zh-Hant": "退出",
}

TRAY_CHECK_UPDATES_LABELS: dict[str, str] = {
    "en": "Check for updates...",
    "zh-Hans": "检查更新...",
    "zh-Hant": "檢查更新...",
}

TRAY_CHECKING_UPDATES_LABELS: dict[str, str] = {
    "en": "Checking for updates...",
    "zh-Hans": "正在检查更新...",
    "zh-Hant": "正在檢查更新...",
}

TRAY_INSTALL_UPDATE_LABELS: dict[str, str] = {
    "en": "Install update v{version}...",
    "zh-Hans": "安装更新 v{version}...",
    "zh-Hant": "安裝更新 v{version}...",
}

TRAY_SKIP_UPDATE_LABELS: dict[str, str] = {
    "en": "Skip this version",
    "zh-Hans": "跳过此版本",
    "zh-Hant": "略過此版本",
}

TRAY_UPDATE_AVAILABLE_TITLE_LABELS: dict[str, str] = {
    "en": "py-shimeji — update available",
    "zh-Hans": "py-shimeji — 有可用更新",
    "zh-Hant": "py-shimeji — 有可用更新",
}

TRAY_UPDATE_AVAILABLE_MESSAGE_LABELS: dict[str, str] = {
    "en": "Version {version} is available. Use the tray menu to install it.",
    "zh-Hans": "版本 {version} 已发布。请从托盘菜单安装更新。",
    "zh-Hant": "版本 {version} 已發布。請從系統匣選單安裝更新。",
}

TRAY_UPDATE_UP_TO_DATE_TITLE_LABELS: dict[str, str] = {
    "en": "py-shimeji — up to date",
    "zh-Hans": "py-shimeji — 已是最新版本",
    "zh-Hant": "py-shimeji — 已是最新版本",
}

TRAY_UPDATE_UP_TO_DATE_MESSAGE_LABELS: dict[str, str] = {
    "en": "You are running version {version}.",
    "zh-Hans": "当前版本为 {version}。",
    "zh-Hant": "目前版本為 {version}。",
}

TRAY_UPDATE_CHECK_FAILED_TITLE_LABELS: dict[str, str] = {
    "en": "py-shimeji — update check failed",
    "zh-Hans": "py-shimeji — 检查更新失败",
    "zh-Hant": "py-shimeji — 檢查更新失敗",
}

TRAY_UPDATE_CHECK_FAILED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Could not reach GitHub Releases. Try again later.",
    "zh-Hans": "无法连接 GitHub Releases，请稍后再试。",
    "zh-Hant": "無法連線至 GitHub Releases，請稍後再試。",
}

TRAY_UPDATE_INSTALLING_MESSAGE_LABELS: dict[str, str] = {
    "en": "Downloading and installing the update. py-shimeji will restart.",
    "zh-Hans": "正在下载并安装更新，py-shimeji 将重新启动。",
    "zh-Hant": "正在下載並安裝更新，py-shimeji 將重新啟動。",
}

TRAY_UPDATE_INSTALL_FAILED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Could not install the update. Download the latest build from GitHub Releases.",
    "zh-Hans": "无法安装更新。请从 GitHub Releases 手动下载最新版本。",
    "zh-Hant": "無法安裝更新。請從 GitHub Releases 手動下載最新版本。",
}

TRAY_TOOLTIP_VERSION_LABELS: dict[str, str] = {
    "en": "py-shimeji v{version}",
    "zh-Hans": "py-shimeji v{version}",
    "zh-Hant": "py-shimeji v{version}",
}

TRAY_OUTLOOK_MENU_LABELS: dict[str, str] = {
    "en": "Outlook",
    "zh-Hans": "Outlook",
    "zh-Hant": "Outlook",
}

TRAY_OUTLOOK_CONNECT_LABELS: dict[str, str] = {
    "en": "Connect",
    "zh-Hans": "连接",
    "zh-Hant": "連接",
}

TRAY_OUTLOOK_DISCONNECT_LABELS: dict[str, str] = {
    "en": "Disconnect",
    "zh-Hans": "断开",
    "zh-Hant": "斷開",
}

TRAY_OUTLOOK_SETTINGS_LABELS: dict[str, str] = {
    "en": "Outlook settings...",
    "zh-Hans": "Outlook 设置...",
    "zh-Hant": "Outlook 設定...",
}

TRAY_OUTLOOK_CONNECTED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Connected to Outlook as {email}.",
    "zh-Hans": "已连接 Outlook：{email}",
    "zh-Hant": "已連接 Outlook：{email}",
}

TRAY_OUTLOOK_CONNECT_FAILED_TITLE_LABELS: dict[str, str] = {
    "en": "Outlook connection failed",
    "zh-Hans": "Outlook 连接失败",
    "zh-Hant": "Outlook 連線失敗",
}

TRAY_OUTLOOK_CONNECT_FAILED_MESSAGE_LABELS: dict[str, str] = {
    "en": (
        "Could not connect. For New Outlook, set AZURE_CLIENT_ID in .env and sign in when prompted. "
        "For classic Outlook, turn off the New Outlook toggle and try again."
    ),
    "zh-Hans": (
        "连接失败。新版 Outlook 请在 .env 设置 AZURE_CLIENT_ID 并按提示登录。"
        "经典 Outlook 请关闭“新版 Outlook”开关后重试。"
    ),
    "zh-Hant": (
        "連線失敗。新版 Outlook 請在 .env 設定 AZURE_CLIENT_ID 並依提示登入。"
        "傳統 Outlook 請關閉「新版 Outlook」開關後重試。"
    ),
}

TRAY_OUTLOOK_DISCONNECTED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Outlook disconnected.",
    "zh-Hans": "已断开 Outlook。",
    "zh-Hant": "已斷開 Outlook。",
}

TRAY_OUTLOOK_SETTINGS_SAVED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Outlook settings saved.",
    "zh-Hans": "Outlook 设置已保存。",
    "zh-Hant": "Outlook 設定已儲存。",
}

TRAY_TOOLTIP_OUTLOOK_UNREAD_LABELS: dict[str, str] = {
    "en": "py-shimeji · Outlook: {count} unread",
    "zh-Hans": "py-shimeji · Outlook：{count} 封未读",
    "zh-Hant": "py-shimeji · Outlook：{count} 封未讀",
}

TRAY_TOOLTIP_OUTLOOK_UNAVAILABLE_LABELS: dict[str, str] = {
    "en": "py-shimeji · Outlook: not available",
    "zh-Hans": "py-shimeji · Outlook：不可用",
    "zh-Hant": "py-shimeji · Outlook：不可用",
}

OUTLOOK_DIALOG_TITLE_LABELS: dict[str, str] = {
    "en": "Outlook settings",
    "zh-Hans": "Outlook 设置",
    "zh-Hant": "Outlook 設定",
}

OUTLOOK_DIALOG_INTRO_LABELS: dict[str, str] = {
    "en": (
        "Choose how py-shimeji reads your mailbox. "
        "New Outlook requires Microsoft 365 (Graph API). "
        "Classic Outlook desktop can use COM instead."
    ),
    "zh-Hans": (
        "选择 py-shimeji 读取邮箱的方式。"
        "新版 Outlook 需使用 Microsoft 365（Graph API）。"
        "经典 Outlook 桌面版可使用 COM。"
    ),
    "zh-Hant": (
        "選擇 py-shimeji 讀取信箱的方式。"
        "新版 Outlook 需使用 Microsoft 365（Graph API）。"
        "傳統 Outlook 桌面版可使用 COM。"
    ),
}

OUTLOOK_DIALOG_SOURCE_LABELS: dict[str, str] = {
    "en": "Connection type",
    "zh-Hans": "连接方式",
    "zh-Hant": "連線方式",
}

OUTLOOK_DIALOG_SOURCE_GRAPH_LABELS: dict[str, str] = {
    "en": "Microsoft 365 / New Outlook (Graph API)",
    "zh-Hans": "Microsoft 365 / 新版 Outlook（Graph API）",
    "zh-Hant": "Microsoft 365 / 新版 Outlook（Graph API）",
}

OUTLOOK_DIALOG_SOURCE_COM_LABELS: dict[str, str] = {
    "en": "Classic Outlook desktop (COM)",
    "zh-Hans": "经典 Outlook 桌面版（COM）",
    "zh-Hant": "傳統 Outlook 桌面版（COM）",
}

OUTLOOK_DIALOG_SOURCE_GRAPH_HINT_LABELS: dict[str, str] = {
    "en": "Works with New Outlook. Requires AZURE_CLIENT_ID in .env (one-time browser sign-in).",
    "zh-Hans": "适用于新版 Outlook。需在 .env 中配置 AZURE_CLIENT_ID（浏览器登录一次）。",
    "zh-Hant": "適用於新版 Outlook。需在 .env 中設定 AZURE_CLIENT_ID（瀏覽器登入一次）。",
}

OUTLOOK_DIALOG_SOURCE_COM_HINT_LABELS: dict[str, str] = {
    "en": "Windows only. Requires classic OUTLOOK.EXE — turn off the New Outlook toggle.",
    "zh-Hans": "仅 Windows。需经典 OUTLOOK.EXE — 请关闭“新版 Outlook”开关。",
    "zh-Hant": "僅 Windows。需傳統 OUTLOOK.EXE — 請關閉「新版 Outlook」開關。",
}

OUTLOOK_DIALOG_STATUS_NEEDS_CONFIG_LABELS: dict[str, str] = {
    "en": "Add AZURE_CLIENT_ID to .env to use New Outlook",
    "zh-Hans": "请在 .env 中添加 AZURE_CLIENT_ID 以使用新版 Outlook",
    "zh-Hant": "請在 .env 中新增 AZURE_CLIENT_ID 以使用新版 Outlook",
}

OUTLOOK_DIALOG_GRAPH_IT_BLOCKED_LABELS: dict[str, str] = {
    "en": (
        "Your organization may block Microsoft Graph for third-party apps. "
        "Use Classic Outlook (COM) instead, or ask IT to approve a Graph app."
    ),
    "zh-Hans": (
        "你的组织可能禁止第三方应用使用 Microsoft Graph。"
        "请改用经典 Outlook（COM），或联系 IT 审批 Graph 应用。"
    ),
    "zh-Hant": (
        "你的組織可能禁止第三方應用程式使用 Microsoft Graph。"
        "請改用傳統 Outlook（COM），或聯絡 IT 審批 Graph 應用。"
    ),
}

OUTLOOK_DIALOG_STATUS_CONNECTED_LABELS: dict[str, str] = {
    "en": "Connected as {email}",
    "zh-Hans": "已连接：{email}",
    "zh-Hant": "已連接：{email}",
}

OUTLOOK_DIALOG_STATUS_DISCONNECTED_LABELS: dict[str, str] = {
    "en": "Not connected",
    "zh-Hans": "未连接",
    "zh-Hant": "未連接",
}

OUTLOOK_DIALOG_STATUS_UNAVAILABLE_LABELS: dict[str, str] = {
    "en": "Outlook not running",
    "zh-Hans": "Outlook 未运行",
    "zh-Hant": "Outlook 未執行",
}

OUTLOOK_DIALOG_STATUS_BLOCKED_LABELS: dict[str, str] = {
    "en": "COM blocked or unavailable",
    "zh-Hans": "COM 被阻止或不可用",
    "zh-Hant": "COM 被阻擋或不可用",
}

OUTLOOK_DIALOG_STATUS_UNSUPPORTED_LABELS: dict[str, str] = {
    "en": "Outlook COM is Windows-only",
    "zh-Hans": "Outlook COM 仅支持 Windows",
    "zh-Hant": "Outlook COM 僅支援 Windows",
}

OUTLOOK_DIALOG_TEST_LABELS: dict[str, str] = {
    "en": "Test connection",
    "zh-Hans": "测试连接",
    "zh-Hant": "測試連線",
}

OUTLOOK_DIALOG_MAIL_LABELS: dict[str, str] = {
    "en": "Mail notifications",
    "zh-Hans": "邮件通知",
    "zh-Hant": "郵件通知",
}

OUTLOOK_DIALOG_CALENDAR_LABELS: dict[str, str] = {
    "en": "Calendar reminders",
    "zh-Hans": "日历提醒",
    "zh-Hant": "行事曆提醒",
}

OUTLOOK_DIALOG_MAIL_HINT_LABELS: dict[str, str] = {
    "en": "When enabled, new unread mail can trigger pet alerts.",
    "zh-Hans": "启用后，未读邮件可触发宠物提醒。",
    "zh-Hant": "啟用後，未讀郵件可觸發寵物提醒。",
}

OUTLOOK_DIALOG_MAIL_EVENTS_LABELS: dict[str, str] = {
    "en": "Real-time mail (classic Outlook COM)",
    "zh-Hans": "实时邮件（经典 Outlook COM）",
    "zh-Hant": "即時郵件（傳統 Outlook COM）",
}

OUTLOOK_DIALOG_MAIL_EVENTS_HINT_LABELS: dict[str, str] = {
    "en": "Instant inbox alerts via COM events. Falls back to polling if unavailable.",
    "zh-Hans": "通过 COM 事件即时提醒；不可用时回退到轮询。",
    "zh-Hant": "透過 COM 事件即時提醒；不可用時回退到輪詢。",
}

OUTLOOK_DIALOG_CALENDAR_HINT_LABELS: dict[str, str] = {
    "en": "When enabled, upcoming meetings trigger pet reminders before they start.",
    "zh-Hans": "启用后，会议开始前会触发宠物提醒。",
    "zh-Hant": "啟用後，會議開始前會觸發寵物提醒。",
}

OUTLOOK_DIALOG_SAVE_LABELS: dict[str, str] = {
    "en": "Save",
    "zh-Hans": "保存",
    "zh-Hant": "儲存",
}

OUTLOOK_DIALOG_CANCEL_LABELS: dict[str, str] = {
    "en": "Cancel",
    "zh-Hans": "取消",
    "zh-Hant": "取消",
}

OUTLOOK_DIALOG_TEST_OK_LABELS: dict[str, str] = {
    "en": "Connection OK — {email}",
    "zh-Hans": "连接成功 — {email}",
    "zh-Hant": "連線成功 — {email}",
}

OUTLOOK_DIALOG_TEST_FAIL_LABELS: dict[str, str] = {
    "en": "Connection failed — open classic Outlook and try again.",
    "zh-Hans": "连接失败 — 请打开经典 Outlook 后重试。",
    "zh-Hant": "連線失敗 — 請開啟傳統 Outlook 後重試。",
}

OUTLOOK_DIALOG_NOTIFY_PET_LABELS: dict[str, str] = {
    "en": "Notify pet",
    "zh-Hans": "通知宠物",
    "zh-Hant": "通知寵物",
}

OUTLOOK_DIALOG_NOTIFY_PET_FIRST_VISIBLE_LABELS: dict[str, str] = {
    "en": "First visible pet",
    "zh-Hans": "第一个可见宠物",
    "zh-Hant": "第一個可見寵物",
}

OUTLOOK_DIALOG_NOTIFY_PET_NUMBER_LABELS: dict[str, str] = {
    "en": "Pet {number}",
    "zh-Hans": "宠物 {number}",
    "zh-Hant": "寵物 {number}",
}

OUTLOOK_DIALOG_NOTIFY_PET_HINT_LABELS: dict[str, str] = {
    "en": "Which pet shows mail and calendar speech bubbles.",
    "zh-Hans": "由哪只宠物显示邮件和日历气泡。",
    "zh-Hant": "由哪隻寵物顯示郵件和行事曆氣泡。",
}

OUTLOOK_DIALOG_NOTIFY_WHEN_PAUSED_LABELS: dict[str, str] = {
    "en": "Show notifications while pets are paused",
    "zh-Hans": "宠物暂停时仍显示通知",
    "zh-Hant": "寵物暫停時仍顯示通知",
}

OUTLOOK_DIALOG_NOTIFY_WHEN_PAUSED_HINT_LABELS: dict[str, str] = {
    "en": "When off, paused pets use the system tray instead of speech bubbles.",
    "zh-Hans": "关闭后，暂停中的宠物改用系统托盘通知。",
    "zh-Hant": "關閉後，暫停中的寵物改用系統匣通知。",
}

OUTLOOK_DIALOG_SHARED_MAILBOXES_LABELS: dict[str, str] = {
    "en": "Include shared and additional mailboxes",
    "zh-Hans": "包含共享和其他邮箱",
    "zh-Hant": "包含共用和其他信箱",
}

OUTLOOK_DIALOG_SHARED_MAILBOXES_HINT_LABELS: dict[str, str] = {
    "en": "Classic COM only. Polls every inbox in your Outlook profile, not just the default.",
    "zh-Hans": "仅经典 COM。轮询 Outlook 配置中的所有收件箱，不仅是默认邮箱。",
    "zh-Hant": "僅傳統 COM。輪詢 Outlook 設定中的所有收件箱，不僅是預設信箱。",
}

PREFERENCES_TITLE_LABELS: dict[str, str] = {
    "en": "Preferences",
    "zh-Hans": "偏好设置",
    "zh-Hant": "偏好設定",
}

PREFERENCES_OPENROUTER_HEADING_LABELS: dict[str, str] = {
    "en": "OpenRouter configuration",
    "zh-Hans": "OpenRouter 配置",
    "zh-Hant": "OpenRouter 設定",
}

PREFERENCES_OPENROUTER_INTRO_LABELS: dict[str, str] = {
    "en": (
        "{name} uses OpenRouter for chat. Your key is stored locally in "
        "<b>.env</b> and is only sent to OpenRouter when you message {name}."
    ),
    "zh-Hans": (
        "{name} 使用 OpenRouter 进行聊天。你的密钥保存在本地 "
        "<b>.env</b> 文件中，仅在你向 {name} 发送消息时才会发送给 OpenRouter。"
    ),
    "zh-Hant": (
        "{name} 使用 OpenRouter 進行聊天。你的金鑰保存在本機 "
        "<b>.env</b> 檔案中，僅在你向 {name} 傳送訊息時才會傳送給 OpenRouter。"
    ),
}

PREFERENCES_API_KEY_LABELS: dict[str, str] = {
    "en": "API key",
    "zh-Hans": "API 密钥",
    "zh-Hant": "API 金鑰",
}

PREFERENCES_KEY_HINT_LABELS: dict[str, str] = {
    "en": "Leave blank and click Save to keep the current key.",
    "zh-Hans": "留空并点击保存以保留当前密钥。",
    "zh-Hant": "留空並點擊儲存以保留目前金鑰。",
}

PREFERENCES_KEY_LINK_LABELS: dict[str, str] = {
    "en": '<a href="https://openrouter.ai/keys">Get a key at openrouter.ai/keys</a>',
    "zh-Hans": '<a href="https://openrouter.ai/keys">在 openrouter.ai/keys 获取密钥</a>',
    "zh-Hant": '<a href="https://openrouter.ai/keys">在 openrouter.ai/keys 取得金鑰</a>',
}

PREFERENCES_LANGUAGE_HEADING_LABELS: dict[str, str] = {
    "en": "Language",
    "zh-Hans": "语言",
    "zh-Hant": "語言",
}

PREFERENCES_LANGUAGE_HINT_LABELS: dict[str, str] = {
    "en": "Choose the language used for menus, dialogs, and speech bubbles.",
    "zh-Hans": "选择菜单、对话框和气泡文字使用的语言。",
    "zh-Hant": "選擇選單、對話框與氣泡文字使用的語言。",
}

PREFERENCES_CLEAR_KEY_LABELS: dict[str, str] = {
    "en": "Clear key",
    "zh-Hans": "清除密钥",
    "zh-Hant": "清除金鑰",
}

PREFERENCES_SAVE_LABELS: dict[str, str] = {
    "en": "Save",
    "zh-Hans": "保存",
    "zh-Hant": "儲存",
}

PREFERENCES_CANCEL_LABELS: dict[str, str] = {
    "en": "Cancel",
    "zh-Hans": "取消",
    "zh-Hant": "取消",
}

PREFERENCES_STATUS_CONFIGURED_LABELS: dict[str, str] = {
    "en": "Status: configured ({masked})",
    "zh-Hans": "状态：已配置（{masked}）",
    "zh-Hant": "狀態：已設定（{masked}）",
}

PREFERENCES_STATUS_NOT_CONFIGURED_LABELS: dict[str, str] = {
    "en": "Status: not configured",
    "zh-Hans": "状态：未配置",
    "zh-Hant": "狀態：未設定",
}

PREFERENCES_STATUS_ENTER_KEY_LABELS: dict[str, str] = {
    "en": "Status: enter a key before saving.",
    "zh-Hans": "状态：保存前请输入密钥。",
    "zh-Hant": "狀態：儲存前請輸入金鑰。",
}

PREFERENCES_CONTEXT_HEADING_LABELS: dict[str, str] = {
    "en": "Chat context",
    "zh-Hans": "聊天上下文",
    "zh-Hant": "聊天上下文",
}

PREFERENCES_CONTEXT_HINT_LABELS: dict[str, str] = {
    "en": (
        "Time, power, and pet state are always included when you chat. "
        "Enable the options below only if you want the pet to see more."
    ),
    "zh-Hans": "聊天时会始终包含时间、电源和宠物状态。仅在需要时启用下方选项。",
    "zh-Hant": "聊天時會始終包含時間、電源和寵物狀態。僅在需要時啟用下方選項。",
}

PREFERENCES_CONTEXT_ACTIVE_WINDOW_LABELS: dict[str, str] = {
    "en": "Include active window title",
    "zh-Hans": "包含当前活动窗口标题",
    "zh-Hant": "包含目前使用中視窗標題",
}

PREFERENCES_CONTEXT_CLIPBOARD_LABELS: dict[str, str] = {
    "en": "Include clipboard text preview",
    "zh-Hans": "包含剪贴板文字预览",
    "zh-Hant": "包含剪貼簿文字預覽",
}

UI_LANGUAGE_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "en": "English",
        "zh-Hans": "Simplified Chinese",
        "zh-Hant": "Traditional Chinese",
    },
    "zh-Hans": {
        "en": "英语",
        "zh-Hans": "简体中文",
        "zh-Hant": "繁体中文",
    },
    "zh-Hant": {
        "en": "英語",
        "zh-Hans": "簡體中文",
        "zh-Hant": "繁體中文",
    },
}

CHAT_INPUT_PLACEHOLDERS: dict[str, str] = {
    "en": "Say something to {name}...",
    "zh-Hans": "跟 {name} 说点什么...",
    "zh-Hant": "跟 {name} 說點什麼...",
}

CHAT_WINDOW_TITLE_LABELS: dict[str, str] = {
    "en": "Chat with {name}",
    "zh-Hans": "与 {name} 聊天",
    "zh-Hant": "與 {name} 聊天",
}

CHAT_SEND_LABELS: dict[str, str] = {
    "en": "Send",
    "zh-Hans": "发送",
    "zh-Hant": "傳送",
}

CHAT_CLEAR_HISTORY_LABELS: dict[str, str] = {
    "en": "Clear history",
    "zh-Hans": "清空记录",
    "zh-Hant": "清空紀錄",
}

CHAT_ATTACH_IMAGE_LABELS: dict[str, str] = {
    "en": "Attach image",
    "zh-Hans": "附加图片",
    "zh-Hant": "附加圖片",
}

CHAT_IMAGE_ONLY_LABELS: dict[str, str] = {
    "en": "Image",
    "zh-Hans": "图片",
    "zh-Hant": "圖片",
}

CHAT_IMAGE_TOO_LARGE_LABELS: dict[str, str] = {
    "en": "Image must be 4 MB or smaller.",
    "zh-Hans": "图片不能超过 4 MB。",
    "zh-Hant": "圖片不能超過 4 MB。",
}

CHAT_IMAGE_UNSUPPORTED_LABELS: dict[str, str] = {
    "en": "Please choose a PNG, JPEG, GIF, or WebP image.",
    "zh-Hans": "请选择 PNG、JPEG、GIF 或 WebP 图片。",
    "zh-Hant": "請選擇 PNG、JPEG、GIF 或 WebP 圖片。",
}

CHAT_MAX_IMAGE_BYTES: int = 4 * 1024 * 1024

TRAY_WEATHER_MENU_LABELS: dict[str, str] = {
    "en": "Weather",
    "zh-Hans": "天气",
    "zh-Hant": "天氣",
}

TRAY_WEATHER_ENABLED_LABELS: dict[str, str] = {
    "en": "HKO weather notifications",
    "zh-Hans": "天文台天气通知",
    "zh-Hant": "天文台天氣通知",
}

TRAY_WEATHER_SETTINGS_LABELS: dict[str, str] = {
    "en": "Weather settings...",
    "zh-Hans": "天气设置...",
    "zh-Hant": "天氣設定...",
}

TRAY_WEATHER_SETTINGS_SAVED_MESSAGE_LABELS: dict[str, str] = {
    "en": "Weather settings saved.",
    "zh-Hans": "天气设置已保存。",
    "zh-Hant": "天氣設定已儲存。",
}

WEATHER_DIALOG_TITLE_LABELS: dict[str, str] = {
    "en": "Weather settings",
    "zh-Hans": "天气设置",
    "zh-Hant": "天氣設定",
}

WEATHER_DIALOG_INTRO_LABELS: dict[str, str] = {
    "en": (
        "Shows current Hong Kong weather on the hour and alerts for new "
        "HK Observatory warnings or special weather tips."
    ),
    "zh-Hans": (
        "每小时整点显示香港当前天气，并在香港天文台发布新警告或特别天气提示时提醒。"
    ),
    "zh-Hant": (
        "每小時整點顯示香港當前天氣，並在香港天文台發布新警告或特別天氣提示時提醒。"
    ),
}

WEATHER_DIALOG_ENABLED_LABELS: dict[str, str] = {
    "en": "Enable weather notifications",
    "zh-Hans": "启用天气通知",
    "zh-Hant": "啟用天氣通知",
}

WEATHER_DIALOG_ENABLED_HINT_LABELS: dict[str, str] = {
    "en": "Uses the free Hong Kong Observatory open data API.",
    "zh-Hans": "使用香港天文台免费开放数据 API。",
    "zh-Hant": "使用香港天文台免費開放數據 API。",
}

WEATHER_DIALOG_LOCATION_LABELS: dict[str, str] = {
    "en": "Observation location",
    "zh-Hans": "观测地点",
    "zh-Hant": "觀測地點",
}

WEATHER_DIALOG_LOCATION_HINT_LABELS: dict[str, str] = {
    "en": "Temperature and humidity are read for this HKO station.",
    "zh-Hans": "温度与湿度取自该天文台站点。",
    "zh-Hant": "溫度與濕度取自該天文台站點。",
}

WEATHER_DIALOG_WARNING_INTERVAL_LABELS: dict[str, str] = {
    "en": "Warning check interval",
    "zh-Hans": "警告检查间隔",
    "zh-Hant": "警告檢查間隔",
}

WEATHER_DIALOG_WARNING_INTERVAL_HINT_LABELS: dict[str, str] = {
    "en": "How often to check for new warnings (default: 600 s / 10 min).",
    "zh-Hans": "检查新警告的频率（默认 600 秒 / 10 分钟）。",
    "zh-Hant": "檢查新警告的頻率（預設 600 秒 / 10 分鐘）。",
}

WEATHER_DIALOG_NOTIFY_PET_LABELS: dict[str, str] = {
    "en": "Notify pet",
    "zh-Hans": "通知宠物",
    "zh-Hant": "通知寵物",
}

WEATHER_DIALOG_NOTIFY_PET_HINT_LABELS: dict[str, str] = {
    "en": "Which pet shows weather speech bubbles.",
    "zh-Hans": "由哪只宠物显示天气气泡。",
    "zh-Hant": "由哪隻寵物顯示天氣氣泡。",
}

WEATHER_DIALOG_NOTIFY_PET_FIRST_VISIBLE_LABELS: dict[str, str] = {
    "en": "First visible pet",
    "zh-Hans": "第一只可见宠物",
    "zh-Hant": "第一隻可見寵物",
}

WEATHER_DIALOG_NOTIFY_PET_NUMBER_LABELS: dict[str, str] = {
    "en": "Pet {index}",
    "zh-Hans": "宠物 {index}",
    "zh-Hant": "寵物 {index}",
}

WEATHER_DIALOG_NOTIFY_WHEN_PAUSED_LABELS: dict[str, str] = {
    "en": "Show notifications while pets are paused",
    "zh-Hans": "宠物暂停时仍显示通知",
    "zh-Hant": "寵物暫停時仍顯示通知",
}

WEATHER_DIALOG_NOTIFY_WHEN_PAUSED_HINT_LABELS: dict[str, str] = {
    "en": "When off, paused pets use the tray balloon instead of bubbles.",
    "zh-Hans": "关闭时，暂停的宠物改用托盘气泡通知。",
    "zh-Hant": "關閉時，暫停的寵物改用托盤氣泡通知。",
}

WEATHER_DIALOG_SAVE_LABELS: dict[str, str] = {
    "en": "Save",
    "zh-Hans": "保存",
    "zh-Hant": "儲存",
}

WEATHER_DIALOG_CANCEL_LABELS: dict[str, str] = {
    "en": "Cancel",
    "zh-Hans": "取消",
    "zh-Hant": "取消",
}

