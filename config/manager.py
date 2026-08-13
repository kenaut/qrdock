"""配置管理器

负责定位用户配置目录、安全解析 Lua 配置、加载与保存配置。

配置格式（Lua）：
    return {
        language = "zh_CN",
        hotkeys = {
            lock = "L",
            suspend = "S",
            logout = "O",
            reboot = "R",
            shutdown = "Q",
        },
    }

说明：
    - language 使用下划线代号（如 zh_CN），与 i18n 模块的连字符代号（zh-CN）不同，
      通过 normalize_language / denormalize_language 相互转换。
    - hotkeys 是「动作 id -> 键」映射；Launcher 需要的是「键 -> 动作 id」，
      加载/保存时在两者之间转换。
"""

import os
import sys
from pathlib import Path

# 默认快捷键：动作 id -> 键
DEFAULT_HOTKEYS = {
    "lock": "L",
    "suspend": "S",
    "logout": "O",
    "reboot": "R",
    "shutdown": "Q",
}

# 默认语言（下划线代号）
DEFAULT_LANGUAGE = "en"

# 配置文件名
CONFIG_FILENAME = "config.lua"

# 配置目录名（位于用户配置根目录下）
CONFIG_DIRNAME = "qrdock"


def get_config_dir():
    """返回配置目录路径，并确保目录存在

    Linux   $XDG_CONFIG_HOME/qrdock，若未设置则 ~/.config/qrdock
    Windows %APPDATA%/qrdock
    其他平台回退到 ~/.config/qrdock
    """

    system = sys.platform

    if system == "win32":
        base = os.environ.get("APPDATA")
        if base:
            config_dir = Path(base) / CONFIG_DIRNAME
        else:
            # APPDATA 未设置时回退到用户主目录
            config_dir = Path.home() / ".config" / CONFIG_DIRNAME
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        if xdg:
            config_dir = Path(xdg) / CONFIG_DIRNAME
        else:
            config_dir = Path.home() / ".config" / CONFIG_DIRNAME

    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir


def get_config_file():
    """返回配置文件路径（config.lua）"""

    return get_config_dir() / CONFIG_FILENAME


def config_exists():
    """判断配置文件是否存在"""

    return get_config_file().is_file()


def normalize_language(language):
    """将配置里的下划线代号转换为 i18n 的连字符代号

    例如 zh_CN -> zh-CN。若已是连字符形式或不受支持，原样返回。
    """

    if not language:
        return language
    return language.replace("_", "-")


def denormalize_language(language):
    """将 i18n 的连字符代号转换为配置里的下划线代号

    例如 zh-CN -> zh_CN。若已是下划线形式，原样返回。
    """

    if not language:
        return language
    return language.replace("-", "_")


def _safe_lua_runtime():
    """创建受限的 Lua 运行时，仅允许解析纯数据表

    移除 os/io/package/require/dofile/loadfile/load/pcall 等危险全局，
    防止配置代码执行系统命令、访问文件系统或运行任意代码。
    """

    import lupa

    lua = lupa.LuaRuntime(unpack_returned_tuples=True)

    # 移除危险全局，只保留纯数据解析所需的最小集
    for name in (
        "os", "io", "package", "require",
        "dofile", "loadfile", "load", "loadstring",
        "pcall", "xpcall", "collectgarbage", "dofile",
        "print", "warn", "coroutine", "debug",
    ):
        try:
            lua.globals()[name] = None
        except Exception:
            pass

    return lua


def _parse_lua_config(content):
    """安全解析 Lua 配置内容，返回原始数据字典

    仅允许读取纯数据表，不执行任何系统命令或文件访问。
    解析失败时抛出异常，由调用方处理。
    """

    lua = _safe_lua_runtime()

    # 执行配置脚本，返回值为配置数据表
    raw = lua.execute(content) or {}

    result = {}
    for key, value in raw.items():
        # 嵌套表（如 hotkeys）是 lupa 的 _LuaTable，可转换为 dict
        if hasattr(value, "items"):
            result[str(key)] = {
                str(k): v for k, v in value.items()
            }
        else:
            result[str(key)] = value

    return result


def _default_config():
    """返回默认配置（含默认快捷键）"""

    return {
        "language": DEFAULT_LANGUAGE,
        "shortcuts": {
            key: action_id
            for action_id, key in DEFAULT_HOTKEYS.items()
        },
    }


def load_config():
    """加载配置，返回 {language, shortcuts}

    - language 为 i18n 连字符代号（如 zh-CN）
    - shortcuts 为「键 -> 动作 id」映射，供 Launcher 使用

    配置文件不存在时返回默认配置（视为首次启动）；
    格式错误时打印清晰错误信息并返回默认配置，不崩溃。
    """

    config = _default_config()

    config_file = get_config_file()

    if not config_file.is_file():
        return config

    try:
        content = config_file.read_text(encoding="utf-8")
    except OSError as e:
        print(
            f"Error: failed to read config file {config_file}: {e}",
            file=sys.stderr,
        )
        return config

    try:
        raw = _parse_lua_config(content)
    except Exception as e:
        print(
            f"Error: invalid config file {config_file}: {e}\n"
            "Using default configuration.",
            file=sys.stderr,
        )
        return config

    # 语言：下划线代号 -> 连字符代号
    language = raw.get("language")
    if language:
        config["language"] = normalize_language(str(language))

    # 快捷键：hotkeys（动作 id -> 键）-> shortcuts（键 -> 动作 id）
    # 未配置的动作使用默认快捷键补齐
    hotkeys = raw.get("hotkeys")
    if isinstance(hotkeys, dict):
        for action_id, key in hotkeys.items():
            if key:
                config["shortcuts"][str(key)] = str(action_id)

    return config


def save_config(config):
    """保存配置到 config.lua

    config 为 {language, shortcuts}：
        - language 为 i18n 连字符代号（如 zh-CN）
        - shortcuts 为「键 -> 动作 id」映射

    写入时转换为配置格式：language 用下划线代号，hotkeys 为「动作 id -> 键」。
    """

    language = config.get("language", DEFAULT_LANGUAGE)
    shortcuts = config.get("shortcuts", {})

    # 转换为配置格式：shortcuts（键 -> 动作）-> hotkeys（动作 -> 键）
    hotkeys = {}
    for key, action_id in shortcuts.items():
        hotkeys[action_id] = key

    # 确保默认动作都有快捷键
    for action_id, default_key in DEFAULT_HOTKEYS.items():
        hotkeys.setdefault(action_id, default_key)

    lines = ["return {"]
    lines.append(f'    language = "{denormalize_language(language)}",')
    lines.append("    hotkeys = {")
    for action_id, key in hotkeys.items():
        lines.append(f'        {action_id} = "{key}",')
    lines.append("    },")
    lines.append("}")

    content = "\n".join(lines) + "\n"

    config_file = get_config_file()
    config_file.write_text(content, encoding="utf-8")
