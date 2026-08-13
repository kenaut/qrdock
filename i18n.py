"""多语言支持模块

语言代号使用国际标准（BCP 47）：
    zh-CN  简体中文
    zh-TW  繁体中文
    en     英语
    ja     日语
    ko     韩语
    es     西班牙语
    uk     乌克兰语
"""

# 默认语言
DEFAULT_LANGUAGE = "en"

# 支持的语言列表（代号 -> 语言名称，用于 -l 帮助信息）
SUPPORTED_LANGUAGES = {
    "zh-CN": "简体中文",
    "zh-TW": "繁體中文",
    "en": "English",
    "ja": "日本語",
    "ko": "한국어",
    "es": "Español",
    "uk": "Українська",
}

# 动作名称翻译表：{语言代号: {动作id: 翻译}}
TRANSLATIONS = {
    "zh-CN": {
        "shutdown": "关机",
        "reboot": "重启",
        "logout": "注销",
        "lock": "锁屏",
        "suspend": "睡眠",
    },
    "zh-TW": {
        "shutdown": "關機",
        "reboot": "重新啟動",
        "logout": "登出",
        "lock": "鎖定螢幕",
        "suspend": "睡眠",
    },
    "en": {
        "shutdown": "Shutdown",
        "reboot": "Reboot",
        "logout": "Log Out",
        "lock": "Lock",
        "suspend": "Suspend",
    },
    "ja": {
        "shutdown": "シャットダウン",
        "reboot": "再起動",
        "logout": "ログアウト",
        "lock": "画面ロック",
        "suspend": "スリープ",
    },
    "ko": {
        "shutdown": "종료",
        "reboot": "다시 시작",
        "logout": "로그아웃",
        "lock": "화면 잠금",
        "suspend": "절전",
    },
    "es": {
        "shutdown": "Apagar",
        "reboot": "Reiniciar",
        "logout": "Cerrar sesión",
        "lock": "Bloquear",
        "suspend": "Suspender",
    },
    "uk": {
        "shutdown": "Вимкнення",
        "reboot": "Перезавантаження",
        "logout": "Вихід",
        "lock": "Блокування",
        "suspend": "Сон",
    },
}


def normalize(language):
    """将语言代号归一化为连字符形式（BCP 47）

    配置里使用下划线代号（如 zh_CN），i18n 内部使用连字符代号（如 zh-CN）。
    此函数把下划线转换为连字符，便于统一处理。
    """

    if not language:
        return language
    return language.replace("_", "-")


def is_supported(language):
    """判断语言代号是否受支持（兼容下划线与连字符形式）"""

    return normalize(language) in SUPPORTED_LANGUAGES


def translate(language, action_id):
    """返回动作 id 在指定语言下的名称

    若语言不受支持或缺少翻译，回退到默认语言，再回退到动作 id 本身。
    """

    language = normalize(language)

    table = TRANSLATIONS.get(language)
    if table and action_id in table:
        return table[action_id]

    # 回退到默认语言
    fallback = TRANSLATIONS.get(DEFAULT_LANGUAGE, {})
    return fallback.get(action_id, action_id)
