"""User-tunable pet behavior settings and ambient speech phrases."""

from __future__ import annotations

import random

from settings.chat import get_chat_language
from settings.core import (
    AMBIENT_SPEECH_ENABLED_DEFAULT,
    BEHAVIOR_CURSOR_CHASE_DEFAULT,
    BEHAVIOR_CURSOR_CHASE_MAX,
    BEHAVIOR_CURSOR_CHASE_MIN,
    BEHAVIOR_SPEED_PERCENT_DEFAULT,
    BEHAVIOR_SPEED_PERCENT_MAX,
    BEHAVIOR_SPEED_PERCENT_MIN,
    CLIMB_SPEED_PX,
    FALL_TICK_MS,
    GRAVITY_PX,
    MAX_PETS,
    MAX_PET_COUNT,
    MIN_PET_COUNT,
    WALK_SPEED_PX,
)
from settings.persistence import clamp_float, clamp_int, load_app_settings, save_app_settings

AMBIENT_SPEECH_PHRASES: dict[str, list[str]] = {
    "en": [
        "*yawn*",
        "Hello~",
        "Hi there!",
        "Nice day!",
        "Hmm…",
        "La la la~",
        "I'm bored.",
        "Still here!",
        "Zzz… just kidding.",
        "What are you up to?",
        "Don't forget to stretch!",
        "Need a break?",
        "I'm keeping you company~",
        "So quiet today.",
        "This spot is comfy.",
        "I could use a snack…",
        "You're doing great!",
        "Take it easy~",
        "Just wandering~",
        "Peek-a-boo!",
        "Is it snack time yet?",
        "The desktop is my playground.",
        "I like hanging out here.",
        "Any plans today?",
        "Stay hydrated!",
        "You got this!",
        "I'm not sleepy… zzz",
        "Boing boing~",
        "Life is good~",
    ],
    "zh-Hans": [
        "*打哈欠*",
        "你好呀~",
        "嗨嗨！",
        "今天天气不错！",
        "嗯……",
        "啦啦啦~",
        "有点无聊。",
        "我还在哦！",
        "zzz…开玩笑的。",
        "你在忙什么呀？",
        "记得伸个懒腰！",
        "要不要休息一下？",
        "我陪你呢~",
        "今天好安静。",
        "这里待着挺舒服。",
        "有点想吃点东西…",
        "你很棒哦！",
        "慢慢来~",
        "随便逛逛~",
        "躲猫猫！",
        "到零食时间了吗？",
        "桌面是我的游乐场。",
        "我喜欢待在这里。",
        "今天有什么计划？",
        "记得喝水！",
        "加油！",
        "我不困…zzz",
        "蹦蹦跳跳~",
        "生活真美好~",
    ],
    "zh-Hant": [
        "*打哈欠*",
        "你好呀~",
        "嗨嗨！",
        "今天天氣不錯！",
        "嗯……",
        "啦啦啦~",
        "有點無聊。",
        "我還在哦！",
        "zzz…開玩笑的。",
        "你在忙什麼呀？",
        "記得伸個懶腰！",
        "要不要休息一下？",
        "我陪你呢~",
        "今天好安靜。",
        "這裡待著挺舒服。",
        "有點想吃點東西…",
        "你很棒哦！",
        "慢慢來~",
        "隨便逛逛~",
        "躲貓貓！",
        "到零食時間了嗎？",
        "桌面是我的遊樂場。",
        "我喜歡待在這裡。",
        "今天有什麼計劃？",
        "記得喝水！",
        "加油！",
        "我不困…zzz",
        "蹦蹦跳跳~",
        "生活真美好~",
    ],
}

AMBIENT_BUMP_PHRASES: dict[str, list[str]] = {
    "en": [
        "Oof!",
        "Hey!",
        "Watch it!",
        "Boop.",
        "Excuse me!",
        "Personal space!",
        "Bump!",
        "Whoa there!",
        "Careful~",
        "That was close.",
        "Hey, I'm walking here!",
        "Oopsie!",
    ],
    "zh-Hans": [
        "哎呀！",
        "嘿！",
        "看着点！",
        "咚。",
        "借过借过！",
        "注意点啦！",
        "撞到了！",
        "哇！",
        "小心~",
        "好险。",
        "让一让嘛！",
        "不好意思！",
    ],
    "zh-Hant": [
        "哎呀！",
        "嘿！",
        "看著點！",
        "咚。",
        "借過借過！",
        "注意點啦！",
        "撞到了！",
        "哇！",
        "小心~",
        "好險。",
        "讓一讓嘛！",
        "不好意思！",
    ],
}

AMBIENT_LAND_PHRASES: dict[str, list[str]] = {
    "en": [
        "Safe!",
        "That was a drop.",
        "Whew.",
        "Landed~",
        "Made it!",
        "Gravity wins again.",
        "Soft landing~",
        "I'm okay!",
        "That was scary…",
        "Back on solid ground.",
        "Phew~",
        "Ten points!",
    ],
    "zh-Hans": [
        "安全落地！",
        "好险。",
        "呼~",
        "着陆~",
        "成功！",
        "重力又赢了。",
        "软着陆~",
        "我没事！",
        "吓死我了…",
        "回到地面了。",
        "呼~",
        "满分落地！",
    ],
    "zh-Hant": [
        "安全落地！",
        "好險。",
        "呼~",
        "著陸~",
        "成功！",
        "重力又贏了。",
        "軟著陸~",
        "我沒事！",
        "嚇死我了…",
        "回到地面了。",
        "呼~",
        "滿分落地！",
    ],
}

AMBIENT_POKE_PHRASES: dict[str, list[str]] = {
    "en": [
        "Hey!",
        "Poke!",
        "*boop*",
        "That tickles~",
        "Again?",
        "Hi there!",
        "Mmh?",
        "Stop it~",
        "Hehe!",
        "You found me!",
        "What is it?",
        "I'm shy…",
        "More pokes!",
        "That feels nice~",
        "Hello hello!",
    ],
    "zh-Hans": [
        "嘿！",
        "戳戳！",
        "*啵*",
        "好痒~",
        "又来？",
        "你好呀！",
        "嗯？",
        "别戳啦~",
        "嘿嘿！",
        "找到我啦！",
        "怎么了？",
        "好害羞…",
        "再戳一下！",
        "好舒服~",
        "你好你好！",
    ],
    "zh-Hant": [
        "嘿！",
        "戳戳！",
        "*啵*",
        "好癢~",
        "又來？",
        "你好呀！",
        "嗯？",
        "別戳啦~",
        "嘿嘿！",
        "找到我啦！",
        "怎麼了？",
        "好害羞…",
        "再戳一下！",
        "好舒服~",
        "你好你好！",
    ],
}

AMBIENT_TYPING_PHRASES: dict[str, list[str]] = {
    "en": [
        "*huff*",
        "So many keys…",
        "Working hard!",
        "*sweat*",
        "Whoa, speedy!",
        "I'll keep up!",
        "That's a lot of typing.",
        "You got this!",
    ],
    "zh-Hans": [
        "*呼*",
        "敲得好快…",
        "努力中！",
        "*冒汗*",
        "手速好快！",
        "我跟上了！",
        "打了好多字。",
        "加油！",
    ],
    "zh-Hant": [
        "*呼*",
        "敲得好快…",
        "努力中！",
        "*冒汗*",
        "手速好快！",
        "我跟上了！",
        "打了好多字。",
        "加油！",
    ],
}

AMBIENT_CHEEK_PHRASES: dict[str, list[str]] = {
    "en": [
        "*blush*",
        "Cheek rub~",
        "Eep!",
        "So ticklish~",
    ],
    "zh-Hans": [
        "*脸红*",
        "揉脸脸~",
        "呀！",
        "好痒痒~",
    ],
    "zh-Hant": [
        "*臉紅*",
        "揉臉臉~",
        "呀！",
        "好癢癢~",
    ],
}

AMBIENT_GREETING_PHRASES: dict[str, list[str]] = {
    "en": ["Hi hi!", "We're a team~", "Nice to see you!", "Hello there~"],
    "zh-Hans": ["嗨嗨！", "我们一起加油~", "见到你啦！", "你好呀~"],
    "zh-Hant": ["嗨嗨！", "我們一起加油~", "見到你啦！", "你好呀~"],
}

AMBIENT_NUDGE_REST_PHRASES: dict[str, list[str]] = {
    "en": ["Stretch a bit?", "Eyes off the screen~", "Breathe~"],
    "zh-Hans": ["伸个懒腰？", "眼睛休息一下~", "深呼吸~"],
    "zh-Hant": ["伸個懶腰？", "眼睛休息一下~", "深呼吸~"],
}

AMBIENT_NUDGE_BREAK_PHRASES: dict[str, list[str]] = {
    "en": ["Break time?", "You've been still a while~", "Want some water?"],
    "zh-Hans": ["休息一下？", "坐了好久啦~", "喝点水吗？"],
    "zh-Hant": ["休息一下？", "坐了好久啦~", "喝點水嗎？"],
}

NUDGE_COOLDOWN_MS: int = 5 * 60_000

AMBIENT_PAT_PHRASES: dict[str, list[str]] = {
    "en": [
        "Hehe~",
        "That feels nice~",
        "More pats!",
        "Mmm~",
        "*happy*",
        "Don't stop~",
    ],
    "zh-Hans": [
        "嘿嘿~",
        "好舒服~",
        "再摸摸！",
        "嗯~",
        "*开心*",
        "别停~",
    ],
    "zh-Hant": [
        "嘿嘿~",
        "好舒服~",
        "再摸摸！",
        "嗯~",
        "*開心*",
        "別停~",
    ],
}

AMBIENT_ECOLOGY_PHRASES: dict[str, dict[str, list[str]]] = {
    "drink": {
        "en": ["*sip*", "Cheers~", "Ahh, nice."],
        "zh-Hans": ["*喝一口*", "干杯~", "嗯，不错。"],
        "zh-Hant": ["*喝一口*", "乾杯~", "嗯，不錯。"],
    },
    "stretch": {
        "en": ["*stretch*", "So stiff…", "Yaaawn~"],
        "zh-Hans": ["*伸懒腰*", "好僵…", "哈啊~"],
        "zh-Hant": ["*伸懶腰*", "好僵…", "哈啊~"],
    },
    "stretch_long": {
        "en": ["…just resting.", "*lean back*", "Taking it easy."],
        "zh-Hans": ["…休息一下。", "*往后靠*", "摸会儿鱼~"],
        "zh-Hant": ["…休息一下。", "*往後靠*", "摸會兒魚~"],
    },
    "phone": {
        "en": ["*scroll scroll*", "One sec…", "Looking at my phone."],
        "zh-Hans": ["*刷刷*", "等一下…", "看手机呢。"],
        "zh-Hant": ["*刷刷*", "等一下…", "看手機呢。"],
    },
    "tea": {
        "en": ["*sip*", "Tea break~", "Ahh, nice."],
        "zh-Hans": ["*喝一口*", "喝茶时间~", "嗯，不错。"],
        "zh-Hant": ["*喝一口*", "喝茶時間~", "嗯，不錯。"],
    },
    # Pose-matched Codex / pack ecology phrases
    "wave": {
        "en": ["Hi hi~", "*wave*", "Hello!"],
        "zh-Hans": ["嗨嗨~", "*挥手*", "你好呀！"],
        "zh-Hant": ["嗨嗨~", "*揮手*", "你好呀！"],
    },
    "cheer": {
        "en": ["Yay!", "*clap*", "Feeling good~"],
        "zh-Hans": ["耶！", "*拍手*", "好开心~"],
        "zh-Hant": ["耶！", "*拍手*", "好開心~"],
    },
    "bounce": {
        "en": ["Boing~", "*hop hop*", "Bounce!"],
        "zh-Hans": ["蹦蹦~", "*跳跳*", "弹起来！"],
        "zh-Hant": ["蹦蹦~", "*跳跳*", "彈起來！"],
    },
    "think": {
        "en": ["Hmm…", "*ponder*", "Let me think."],
        "zh-Hans": ["嗯…", "*思考*", "让我想想。"],
        "zh-Hant": ["嗯…", "*思考*", "讓我想想。"],
    },
    "rest": {
        "en": ["*flop*", "Nap-ish…", "Lying down a bit."],
        "zh-Hans": ["*趴下*", "有点困…", "躺一会儿。"],
        "zh-Hant": ["*趴下*", "有點困…", "躺一會兒。"],
    },
    "cool": {
        "en": ["Looking cool.", "*adjust glasses*", "Too cool for work."],
        "zh-Hans": ["很酷吧。", "*扶眼镜*", "酷到不想上班。"],
        "zh-Hant": ["很酷吧。", "*扶眼鏡*", "酷到不想上班。"],
    },
    "rocking_horse": {
        "en": ["*rock rock*", "Horsey go!", "Whee~"],
        "zh-Hans": ["*摇摇*", "木马出发！", "欸嘿~"],
        "zh-Hant": ["*搖搖*", "木馬出發！", "欸嘿~"],
    },
    "shy": {
        "en": ["So shy…", "*blush*", "Don't look at me~"],
        "zh-Hans": ["好不好意思…", "*脸红*", "好害羞~"],
        "zh-Hant": ["有點不好意思…", "*臉紅*", "好害羞~"],
    },
    "play": {
        "en": ["Pew pew!", "*toy blaster*", "Taking cover~"],
        "zh-Hans": ["砰砰！", "*玩具枪*", "躲着射击~"],
        "zh-Hant": ["砰砰！", "*玩具槍*", "躲著射擊~"],
    },
    "phone_bath": {
        "en": ["Soaking + scrolling~", "Feet in the tub, phone out.", "Warm toes~"],
        "zh-Hans": ["泡脚刷手机~", "木桶泡脚，刷手机。", "脚暖暖~"],
        "zh-Hant": ["泡腳刷手機~", "木桶泡腳，刷手機。", "腳暖暖~"],
    },
    "toilet": {
        "en": ["…occupied.", "*holding TP*", "Privacy, please."],
        "zh-Hans": ["…占用中。", "*抱着纸*", "请稍等一下。"],
        "zh-Hant": ["…占用中。", "*抱著紙*", "請稍等一下。"],
    },
    "ledge_peek": {
        "en": ["*peek*", "What's down there?", "Just looking."],
        "zh-Hans": ["*探头*", "下面有什么？", "看看而已。"],
        "zh-Hant": ["*探頭*", "下面有什麼？", "看看而已。"],
    },
    "hug": {
        "en": ["*squeeze*", "Group hug~", "Warm~"],
        "zh-Hans": ["*抱抱*", "贴贴~", "好温暖~"],
        "zh-Hant": ["*抱抱*", "貼貼~", "好溫暖~"],
    },
    "pair_trot": {
        "en": ["*trot trot*", "Let's go together!", "Side by side~"],
        "zh-Hans": ["*小跑*", "一起走！", "肩并肩~"],
        "zh-Hant": ["*小跑*", "一起走！", "肩並肩~"],
    },
    "sleep": {
        "en": ["Zzz… almost.", "*sploot*", "Deep rest."],
        "zh-Hans": ["差点睡着…", "*趴平*", "好好休息。"],
        "zh-Hant": ["差點睡著…", "*趴平*", "好好休息。"],
    },
    "comfort": {
        "en": ["There there.", "*pat*", "You're okay."],
        "zh-Hans": ["没事没事。", "*安慰*", "有我在。"],
        "zh-Hant": ["沒事沒事。", "*安慰*", "有我在。"],
    },
    "blanket": {
        "en": ["Cozy…", "*burrito*", "Blanket mode."],
        "zh-Hans": ["好暖和…", "*卷成卷*", "小被子模式。"],
        "zh-Hant": ["好暖和…", "*捲成捲*", "小被子模式。"],
    },
    "nap": {
        "en": ["Napping…", "*doze*", "Quiet please."],
        "zh-Hans": ["小憩中…", "*打盹*", "嘘，安静。"],
        "zh-Hant": ["小憩中…", "*打盹*", "噓，安靜。"],
    },
    "sway": {
        "en": ["*sway*", "La la~", "Just vibing."],
        "zh-Hans": ["*摇摆*", "啦啦~", "发发呆。"],
        "zh-Hant": ["*搖擺*", "啦啦~", "發發呆。"],
    },
    "emote": {
        "en": ["Hmm?!", "*express*", "Mood swing~"],
        "zh-Hans": ["嗯？！", "*表情包*", "心情波动~"],
        "zh-Hant": ["嗯？！", "*表情包*", "心情波動~"],
    },
    "working": {
        "en": ["Hard at work!", "*focus*", "Busy busy."],
        "zh-Hans": ["认真工作中！", "*专注*", "忙忙忙。"],
        "zh-Hant": ["認真工作中！", "*專注*", "忙忙忙。"],
    },
    "waiting": {
        "en": ["Still waiting…", "*patient*", "Any update?"],
        "zh-Hans": ["还在等…", "*耐心*", "有消息吗？"],
        "zh-Hant": ["還在等…", "*耐心*", "有消息嗎？"],
    },
    "failed": {
        "en": ["Aww…", "*deflate*", "That didn't work."],
        "zh-Hans": ["呜…", "*泄气*", "没成功呢。"],
        "zh-Hant": ["嗚…", "*洩氣*", "沒成功呢。"],
    },
    "review": {
        "en": ["Checking…", "*inspect*", "Looks okay?"],
        "zh-Hans": ["检查中…", "*端详*", "看起来可以？"],
        "zh-Hant": ["檢查中…", "*端詳*", "看起來可以？"],
    },
}

AMBIENT_FAREWELL_PHRASES: dict[str, list[str]] = {
    "en": ["Bye bye~", "See you!", "Off I go~", "Take care!"],
    "zh-Hans": ["拜拜~", "再见！", "我走啦~", "保重！"],
    "zh-Hant": ["拜拜~", "再見！", "我走啦~", "保重！"],
}

NAP_PHRASE = "Zzz…"

BEHAVIOR_PRESET_CLASSIC = "classic"
BEHAVIOR_PRESET_WORK_BUDDY = "work_buddy"
BEHAVIOR_PRESET_CALM = "calm"
BEHAVIOR_PRESET_IDS: tuple[str, ...] = (
    BEHAVIOR_PRESET_CLASSIC,
    BEHAVIOR_PRESET_WORK_BUDDY,
    BEHAVIOR_PRESET_CALM,
)
PRESET_CURSOR_CHASE_WORK: float = 0.25
PRESET_CURSOR_CHASE_CALM: float = 0.0

STARTUP_ENTRANCE_ENABLED_DEFAULT = False
QUIT_FAREWELL_ENABLED_DEFAULT = False

TYPING_REACT_ENABLED_DEFAULT = True
NAP_ENABLED_DEFAULT = True
DESK_INPUT_REACT_ENABLED_DEFAULT = True
IDLE_ECOLOGY_ENABLED_DEFAULT = True
SHORT_IDLE_ENABLED_DEFAULT = True
LONG_IDLE_ENABLED_DEFAULT = True
TYPING_SWEAT_ENABLED_DEFAULT = True
GAME_MODE_ENABLED_DEFAULT = False
GAME_MODE_AUTO_CLICK_THROUGH_DEFAULT = False


def _behavior_settings() -> dict:
    behavior = load_app_settings().get("behavior", {})
    return behavior if isinstance(behavior, dict) else {}


def get_speed_percent() -> int:
    """Return the user movement speed as a percentage of the base speed."""
    raw = _behavior_settings().get("speed_percent", BEHAVIOR_SPEED_PERCENT_DEFAULT)
    return clamp_int(
        raw,
        BEHAVIOR_SPEED_PERCENT_MIN,
        BEHAVIOR_SPEED_PERCENT_MAX,
        BEHAVIOR_SPEED_PERCENT_DEFAULT,
    )


def get_cursor_chase_chance() -> float:
    """Return the probability (0–1) that an idle pet starts chasing the cursor."""
    raw = _behavior_settings().get("cursor_chase_chance", BEHAVIOR_CURSOR_CHASE_DEFAULT)
    return clamp_float(
        raw,
        BEHAVIOR_CURSOR_CHASE_MIN,
        BEHAVIOR_CURSOR_CHASE_MAX,
        BEHAVIOR_CURSOR_CHASE_DEFAULT,
    )


def get_saved_pet_count() -> int:
    """Return how many pets to spawn (persisted, or MAX_PETS by default)."""
    raw = _behavior_settings().get("pet_count", MAX_PETS)
    return clamp_int(raw, MIN_PET_COUNT, MAX_PET_COUNT, MAX_PETS)


def get_ambient_speech_enabled() -> bool:
    """Return whether pets should show ambient speech bubbles."""
    raw = _behavior_settings().get("ambient_speech_enabled", AMBIENT_SPEECH_ENABLED_DEFAULT)
    if isinstance(raw, bool):
        return raw
    return AMBIENT_SPEECH_ENABLED_DEFAULT


def _behavior_bool(key: str, default: bool) -> bool:
    raw = _behavior_settings().get(key, default)
    if isinstance(raw, bool):
        return raw
    return default


def get_typing_react_enabled() -> bool:
    """Return whether a pet reacts when the user types quickly."""
    return _behavior_bool("typing_react_enabled", TYPING_REACT_ENABLED_DEFAULT)


def get_nap_enabled() -> bool:
    """Return whether pets doze after the desk stays idle."""
    return _behavior_bool("nap_enabled", NAP_ENABLED_DEFAULT)


def get_desk_input_react_enabled() -> bool:
    """Return whether pets mirror desk keyboard/mouse activity."""
    return _behavior_bool("desk_input_react_enabled", DESK_INPUT_REACT_ENABLED_DEFAULT)


def get_idle_ecology_enabled() -> bool:
    return _behavior_bool("idle_ecology_enabled", IDLE_ECOLOGY_ENABLED_DEFAULT)


def get_short_idle_enabled() -> bool:
    if not get_idle_ecology_enabled():
        return False
    return _behavior_bool("short_idle_enabled", SHORT_IDLE_ENABLED_DEFAULT)


def get_long_idle_enabled() -> bool:
    if not get_idle_ecology_enabled():
        return False
    return _behavior_bool("long_idle_enabled", LONG_IDLE_ENABLED_DEFAULT)


def get_typing_sweat_enabled() -> bool:
    return _behavior_bool("typing_sweat_enabled", TYPING_SWEAT_ENABLED_DEFAULT)


def get_game_mode_enabled() -> bool:
    return _behavior_bool("game_mode_enabled", GAME_MODE_ENABLED_DEFAULT)


def get_game_mode_auto_click_through() -> bool:
    return _behavior_bool(
        "game_mode_auto_click_through",
        GAME_MODE_AUTO_CLICK_THROUGH_DEFAULT,
    )


def desk_reactions_enabled() -> bool:
    """Typing/mouse reactions require both master toggles."""
    return get_typing_react_enabled() and get_desk_input_react_enabled()


def get_startup_entrance_enabled() -> bool:
    return _behavior_bool("startup_entrance_enabled", STARTUP_ENTRANCE_ENABLED_DEFAULT)


def get_quit_farewell_enabled() -> bool:
    return _behavior_bool("quit_farewell_enabled", QUIT_FAREWELL_ENABLED_DEFAULT)


def get_saved_behavior_preset() -> str | None:
    raw = _behavior_settings().get("behavior_preset")
    if isinstance(raw, str) and raw in BEHAVIOR_PRESET_IDS:
        return raw
    return None


def behavior_preset_fields(name: str) -> dict[str, bool | float]:
    """Return ecology/typing/chase/ambient fields for a named preset."""
    if name == BEHAVIOR_PRESET_CLASSIC:
        return {
            "idle_ecology_enabled": False,
            "short_idle_enabled": False,
            "long_idle_enabled": False,
            "typing_react_enabled": False,
            "typing_sweat_enabled": False,
            "cursor_chase_chance": BEHAVIOR_CURSOR_CHASE_DEFAULT,
            "ambient_speech_enabled": AMBIENT_SPEECH_ENABLED_DEFAULT,
        }
    if name == BEHAVIOR_PRESET_WORK_BUDDY:
        return {
            "idle_ecology_enabled": True,
            "short_idle_enabled": True,
            "long_idle_enabled": True,
            "typing_react_enabled": True,
            "typing_sweat_enabled": True,
            "cursor_chase_chance": PRESET_CURSOR_CHASE_WORK,
            "ambient_speech_enabled": True,
        }
    if name == BEHAVIOR_PRESET_CALM:
        return {
            "idle_ecology_enabled": True,
            "short_idle_enabled": True,
            "long_idle_enabled": False,
            "typing_react_enabled": True,
            "typing_sweat_enabled": False,
            "cursor_chase_chance": PRESET_CURSOR_CHASE_CALM,
            "ambient_speech_enabled": False,
        }
    raise ValueError(f"unknown behavior preset: {name}")


def apply_behavior_preset(name: str) -> None:
    """Persist a behavior preset while keeping speed, pet count, and nap toggles."""
    if name not in BEHAVIOR_PRESET_IDS:
        raise ValueError(f"unknown behavior preset: {name}")
    fields = behavior_preset_fields(name)
    set_behavior_settings(
        speed_percent=get_speed_percent(),
        cursor_chase_chance=float(fields["cursor_chase_chance"]),
        pet_count=get_saved_pet_count(),
        ambient_speech_enabled=bool(fields["ambient_speech_enabled"]),
        typing_react_enabled=bool(fields["typing_react_enabled"]),
        nap_enabled=get_nap_enabled(),
        desk_input_react_enabled=get_desk_input_react_enabled(),
        idle_ecology_enabled=bool(fields["idle_ecology_enabled"]),
        short_idle_enabled=bool(fields["short_idle_enabled"]),
        long_idle_enabled=bool(fields["long_idle_enabled"]),
        typing_sweat_enabled=bool(fields["typing_sweat_enabled"]),
        behavior_preset=name,
    )


def get_effective_walk_speed_px() -> int:
    return max(1, round(WALK_SPEED_PX * get_speed_percent() / 100))


def get_effective_climb_speed_px() -> int:
    return max(1, round(CLIMB_SPEED_PX * get_speed_percent() / 100))


def get_effective_gravity_px() -> int:
    return max(1, round(GRAVITY_PX * get_speed_percent() / 100))


def get_move_tick_ms() -> int:
    """Movement timer interval; shorter when speed percent is higher."""
    return max(1, round(FALL_TICK_MS * 100 / get_speed_percent()))


def set_desk_input_react_enabled(enabled: bool) -> None:
    """Persist desk-input reaction toggle (tray shortcut)."""
    data = load_app_settings()
    behavior = data.get("behavior", {})
    if not isinstance(behavior, dict):
        behavior = {}
    behavior["desk_input_react_enabled"] = bool(enabled)
    data["behavior"] = behavior
    save_app_settings(data)


def set_behavior_settings(
    *,
    speed_percent: int,
    cursor_chase_chance: float,
    pet_count: int,
    ambient_speech_enabled: bool,
    typing_react_enabled: bool = True,
    nap_enabled: bool = True,
    desk_input_react_enabled: bool | None = None,
    idle_ecology_enabled: bool | None = None,
    short_idle_enabled: bool | None = None,
    long_idle_enabled: bool | None = None,
    typing_sweat_enabled: bool | None = None,
    startup_entrance_enabled: bool | None = None,
    quit_farewell_enabled: bool | None = None,
    game_mode_enabled: bool | None = None,
    game_mode_auto_click_through: bool | None = None,
    behavior_preset: str | None = None,
    clear_behavior_preset: bool = False,
) -> None:
    """Persist pet behavior settings."""
    data = load_app_settings()
    behavior = data.get("behavior", {})
    if not isinstance(behavior, dict):
        behavior = {}
    behavior.update(
        {
            "speed_percent": clamp_int(
                speed_percent,
                BEHAVIOR_SPEED_PERCENT_MIN,
                BEHAVIOR_SPEED_PERCENT_MAX,
                BEHAVIOR_SPEED_PERCENT_DEFAULT,
            ),
            "cursor_chase_chance": clamp_float(
                cursor_chase_chance,
                BEHAVIOR_CURSOR_CHASE_MIN,
                BEHAVIOR_CURSOR_CHASE_MAX,
                BEHAVIOR_CURSOR_CHASE_DEFAULT,
            ),
            "pet_count": clamp_int(pet_count, MIN_PET_COUNT, MAX_PET_COUNT, MAX_PETS),
            "ambient_speech_enabled": bool(ambient_speech_enabled),
            "typing_react_enabled": bool(typing_react_enabled),
            "nap_enabled": bool(nap_enabled),
        }
    )
    if desk_input_react_enabled is not None:
        behavior["desk_input_react_enabled"] = bool(desk_input_react_enabled)
    if idle_ecology_enabled is not None:
        behavior["idle_ecology_enabled"] = bool(idle_ecology_enabled)
    if short_idle_enabled is not None:
        behavior["short_idle_enabled"] = bool(short_idle_enabled)
    if long_idle_enabled is not None:
        behavior["long_idle_enabled"] = bool(long_idle_enabled)
    if typing_sweat_enabled is not None:
        behavior["typing_sweat_enabled"] = bool(typing_sweat_enabled)
    if startup_entrance_enabled is not None:
        behavior["startup_entrance_enabled"] = bool(startup_entrance_enabled)
    if quit_farewell_enabled is not None:
        behavior["quit_farewell_enabled"] = bool(quit_farewell_enabled)
    if game_mode_enabled is not None:
        behavior["game_mode_enabled"] = bool(game_mode_enabled)
    if game_mode_auto_click_through is not None:
        behavior["game_mode_auto_click_through"] = bool(game_mode_auto_click_through)
    if behavior_preset is not None:
        behavior["behavior_preset"] = behavior_preset
    elif clear_behavior_preset and "behavior_preset" in behavior:
        del behavior["behavior_preset"]
    data["behavior"] = behavior
    save_app_settings(data)


def get_ambient_phrase(event: str | None = None) -> str | None:
    """Return a short ambient phrase for the current UI language."""
    language = get_chat_language()
    if event == "bump":
        phrases = AMBIENT_BUMP_PHRASES.get(language, AMBIENT_BUMP_PHRASES["en"])
    elif event == "land":
        phrases = AMBIENT_LAND_PHRASES.get(language, AMBIENT_LAND_PHRASES["en"])
    elif event == "poke":
        phrases = AMBIENT_POKE_PHRASES.get(language, AMBIENT_POKE_PHRASES["en"])
    elif event == "typing":
        phrases = AMBIENT_TYPING_PHRASES.get(language, AMBIENT_TYPING_PHRASES["en"])
    elif event == "pat":
        phrases = AMBIENT_PAT_PHRASES.get(language, AMBIENT_PAT_PHRASES["en"])
    elif event == "cheek":
        phrases = AMBIENT_CHEEK_PHRASES.get(language, AMBIENT_CHEEK_PHRASES["en"])
    elif event == "greeting":
        phrases = AMBIENT_GREETING_PHRASES.get(language, AMBIENT_GREETING_PHRASES["en"])
    elif event == "nudge_rest":
        phrases = AMBIENT_NUDGE_REST_PHRASES.get(language, AMBIENT_NUDGE_REST_PHRASES["en"])
    elif event == "nudge_break":
        phrases = AMBIENT_NUDGE_BREAK_PHRASES.get(language, AMBIENT_NUDGE_BREAK_PHRASES["en"])
    elif event == "nap":
        return NAP_PHRASE
    elif event == "farewell":
        phrases = AMBIENT_FAREWELL_PHRASES.get(language, AMBIENT_FAREWELL_PHRASES["en"])
        if not phrases:
            return None
        return random.choice(phrases)
    elif event and event.startswith("ecology_"):
        kind = event.removeprefix("ecology_")
        by_kind = AMBIENT_ECOLOGY_PHRASES.get(kind, {})
        phrases = by_kind.get(language, by_kind.get("en", []))
        if not phrases:
            return None
        return random.choice(phrases)
    else:
        phrases = AMBIENT_SPEECH_PHRASES.get(language, AMBIENT_SPEECH_PHRASES["en"])
    if not phrases:
        return None
    return random.choice(phrases)
