"""Linux 系统动作实现

自动探测当前桌面环境与窗口管理器，按优先级选择可用的系统动作方式：

  锁屏：Quickshell 壳命令（Noctalia Shell 的 lockScreen IPC）、
        桌面环境命令（GNOME / KDE / XFCE / MATE / Cinnamon）、
        窗口管理器命令（i3 / Sway / Hyprland / niri）、
        独立锁屏程序（swaylock / hyprlock / gtklock / i3lock / xsecurelock）、
        通用机制（loginctl / xdg-screensaver / 桌面屏保守护进程）
  休眠/关机/重启：Noctalia 先锁屏再休眠（lockOnSuspend 开启时）-> systemd ->
        logind -> 传统命令 / pm-utils
  注销：窗口管理器 / 桌面会话命令 -> logind 结束当前会话 -> 结束用户所有会话

候选命令按顺序尝试，某个命令不存在或执行失败时自动回退到下一个。
独立锁屏程序会在后台启动，避免阻塞界面。
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


ICON_DIR = Path(__file__).parent.parent / "assets" / "icons"

# 环境变量值的识别前缀（均为小写）
_GNOME = ("gnome", "ubuntu", "unity")
_KDE = ("kde", "plasma")
_XFCE = ("xfce",)
_MATE = ("mate",)
_CINNAMON = ("cinnamon", "x-cinnamon")
_I3 = ("i3",)
_SWAY = ("sway",)
_HYPRLAND = ("hyprland",)
_NIRI = ("niri",)


def _session_ids(env):
    """从环境变量推断当前桌面环境 / 窗口管理器标识集合"""

    ids = set()
    for var in ("XDG_CURRENT_DESKTOP", "XDG_SESSION_DESKTOP", "DESKTOP_SESSION"):
        for part in re.split(r"[:;]", env.get(var) or ""):
            part = part.strip().lower()
            if part:
                ids.add(part)

    # 合成器专用的 socket 环境变量，作为桌面环境变量缺失时的补充判断
    if env.get("SWAYSOCK"):
        ids.add("sway")
    if env.get("HYPRLAND_INSTANCE_SIGNATURE"):
        ids.add("hyprland")
    if env.get("NIRI_SOCKET"):
        ids.add("niri")
    if env.get("I3SOCK"):
        ids.add("i3")

    return ids


def _matches(ids, names):
    """判断会话标识中是否包含指定桌面环境 / 窗口管理器"""

    return any(value.startswith(name) for value in ids for name in names)


def _is_wayland(env):
    if env.get("WAYLAND_DISPLAY"):
        return True
    return (env.get("XDG_SESSION_TYPE") or "").lower() == "wayland"


def _noctalia_running(proc_root=None):
    """检测是否有以 noctalia-shell 配置运行的 Quickshell 实例"""

    proc = Path("/proc") if proc_root is None else Path(proc_root)

    try:
        entries = list(proc.iterdir())
    except OSError:
        return False

    for entry in entries:
        if not entry.name.isdigit():
            continue

        try:
            raw = (entry / "cmdline").read_bytes()
        except OSError:
            continue

        args = [
            part.decode("utf-8", "replace")
            for part in raw.split(b"\0")
            if part
        ]
        if not args:
            continue

        if Path(args[0]).name not in ("qs", "quickshell"):
            continue

        config = None
        for index, arg in enumerate(args[1:], start=1):
            if (
                arg in ("-c", "--config", "-p", "--path")
                and index + 1 < len(args)
            ):
                config = args[index + 1]
            elif arg.startswith("--config="):
                config = arg.split("=", 1)[1]
            elif arg.startswith("--path="):
                config = arg.split("=", 1)[1]

        if config and Path(config).name == "noctalia-shell":
            return True

    return False


def _config_home(env):
    xdg = env.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg)
    home = env.get("HOME")
    if home:
        return Path(home) / ".config"
    return Path.home() / ".config"


def _noctalia_lock_on_suspend(env):
    """读取 Noctalia 的 lockOnSuspend 设置，读取失败时按未启用处理"""

    config_file = _config_home(env) / "noctalia" / "settings.json"
    try:
        data = json.loads(config_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False

    general = data.get("general") if isinstance(data, dict) else None
    if isinstance(general, dict):
        return bool(general.get("lockOnSuspend", False))
    return False


def _noctalia_ipc(*args):
    """生成 Noctalia Shell 的 Quickshell IPC 候选命令"""

    return [
        (
            ("qs", "-c", "noctalia-shell", "ipc", "call", *args),
            False,
        ),
        (
            ("quickshell", "-c", "noctalia-shell", "ipc", "call", *args),
            False,
        ),
    ]


def _standalone_lockers(wayland):
    """独立锁屏程序（前台进程，需要后台启动）"""

    if wayland:
        return [
            ("swaylock", True),
            ("hyprlock", True),
            ("gtklock", True),
            ("i3lock", True),
            ("xsecurelock", True),
        ]
    return [
        ("i3lock", True),
        ("xsecurelock", True),
        ("gtklock", True),
        ("swaylock", True),
        ("hyprlock", True),
    ]


def _lock_candidates(ids, wayland, noctalia=False):
    """生成锁屏候选命令列表：[(argv, blocking), ...]"""

    candidates = []

    def add(*argv, blocking=False):
        candidates.append((tuple(argv), blocking))

    if noctalia:
        candidates.extend(_noctalia_ipc("lockScreen", "lock"))

    if _matches(ids, _GNOME):
        add(
            "gdbus", "call", "--session",
            "--dest", "org.gnome.ScreenSaver",
            "--object-path", "/org/gnome/ScreenSaver",
            "--method", "org.gnome.ScreenSaver.Lock",
        )
        add("loginctl", "lock-session")
    elif _matches(ids, _KDE):
        for qdbus in ("qdbus6", "qdbus", "qdbus-qt6"):
            add(qdbus, "org.kde.screensaver", "/ScreenSaver", "Lock")
        add("loginctl", "lock-session")
    elif _matches(ids, _XFCE):
        add("xfce4-screensaver-command", "-l")
        add("xflock4")
        add("light-locker-command", "-l")
        add("loginctl", "lock-session")
    elif _matches(ids, _MATE):
        add("mate-screensaver-command", "-l")
        add("loginctl", "lock-session")
    elif _matches(ids, _CINNAMON):
        add("cinnamon-screensaver-command", "-l")
        add("loginctl", "lock-session")
    elif _matches(ids, _I3):
        add("i3lock", blocking=True)
        add("xsecurelock", blocking=True)
        add("loginctl", "lock-session")
    elif _matches(ids, _SWAY):
        add("swaylock", blocking=True)
        add("gtklock", blocking=True)
        add("loginctl", "lock-session")
    elif _matches(ids, _HYPRLAND):
        add("hyprlock", blocking=True)
        add("swaylock", blocking=True)
        add("gtklock", blocking=True)
        add("loginctl", "lock-session")
    elif _matches(ids, _NIRI):
        add("swaylock", blocking=True)
        add("gtklock", blocking=True)
        add("loginctl", "lock-session")
    else:
        for name, blocking in _standalone_lockers(wayland):
            add(name, blocking=blocking)

    # 通用兜底：logind -> xdg-screensaver -> 桌面屏保守护进程 -> 独立锁屏程序
    add("loginctl", "lock-session")
    add("xdg-screensaver", "lock")
    add("dm-tool", "lock")
    add("light-locker-command", "-l")
    add("xfce4-screensaver-command", "-l")
    add("mate-screensaver-command", "-l")
    add("cinnamon-screensaver-command", "-l")
    add("gnome-screensaver-command", "-l")
    add("xscreensaver-command", "-lock")
    add("xflock4")
    for name, blocking in _standalone_lockers(wayland):
        add(name, blocking=blocking)

    return candidates


def _suspend_candidates(noctalia=False, lock_on_suspend=False):
    candidates = []

    if noctalia and lock_on_suspend:
        candidates.extend(
            _noctalia_ipc("sessionMenu", "lockAndSuspend")
        )

    candidates.extend([
        (("systemctl", "--no-block", "suspend"), False),
        (("loginctl", "suspend"), False),
        (
            (
                "dbus-send", "--system", "--print-reply",
                "--dest=org.freedesktop.login1",
                "/org/freedesktop/login1",
                "org.freedesktop.login1.Manager.Suspend",
                "boolean:true",
            ),
            False,
        ),
        (("pm-suspend",), False),
        (("zzz",), False),
        (("acpitool", "-s"), False),
    ])
    return candidates


def _poweroff_candidates():
    return [
        (("systemctl", "--no-block", "poweroff"), False),
        (("loginctl", "poweroff"), False),
        (("shutdown", "-h", "now"), False),
        (("poweroff",), False),
    ]


def _reboot_candidates():
    return [
        (("systemctl", "--no-block", "reboot"), False),
        (("loginctl", "reboot"), False),
        (("shutdown", "-r", "now"), False),
        (("reboot",), False),
    ]


def _current_user(env):
    user = env.get("USER") or env.get("LOGNAME")
    if user:
        return user
    try:
        import pwd

        return pwd.getpwuid(os.getuid()).pw_name
    except (ImportError, KeyError):
        return ""


def _logout_candidates(ids, env):
    candidates = []

    def add(*argv):
        candidates.append((tuple(argv), False))

    if _matches(ids, _GNOME):
        add("gnome-session-quit", "--logout", "--no-prompt")
    elif _matches(ids, _KDE):
        for qdbus in ("qdbus6", "qdbus", "qdbus-qt6"):
            add(qdbus, "org.kde.Shutdown", "/Shutdown", "logout")
            add(qdbus, "org.kde.ksmserver", "/KSMServer", "logout", "0", "0", "0")
    elif _matches(ids, _XFCE):
        add("xfce4-session-logout", "--logout")
    elif _matches(ids, _MATE):
        add("mate-session-save", "--force-logout")
    elif _matches(ids, _CINNAMON):
        add("cinnamon-session-quit", "--logout", "--no-prompt")
    elif _matches(ids, _I3):
        add("i3-msg", "exit")
    elif _matches(ids, _SWAY):
        add("swaymsg", "exit")
    elif _matches(ids, _HYPRLAND):
        add("hyprctl", "dispatch", "exit")
    elif _matches(ids, _NIRI):
        add("niri", "msg", "action", "quit", "--skip-confirmation")
        add("niri", "msg", "action", "quit")

    # 未识别环境或上面的命令不可用时，尝试各桌面会话的通用退出命令
    add("gnome-session-quit", "--logout", "--no-prompt")
    add("xfce4-session-logout", "--logout")
    add("mate-session-save", "--force-logout")
    add("cinnamon-session-quit", "--logout", "--no-prompt")
    for qdbus in ("qdbus6", "qdbus", "qdbus-qt6"):
        add(qdbus, "org.kde.Shutdown", "/Shutdown", "logout")
        add(qdbus, "org.kde.ksmserver", "/KSMServer", "logout", "0", "0", "0")

    # logind：优先只结束当前会话，最后才结束该用户的所有会话
    session_id = env.get("XDG_SESSION_ID")
    if session_id:
        add("loginctl", "terminate-session", session_id)
    user = _current_user(env)
    if user:
        add("loginctl", "terminate-user", user)

    return candidates


def _candidates_for(action, env):
    """返回指定动作的候选命令列表，已按优先级排序并去重"""

    ids = _session_ids(env)
    wayland = _is_wayland(env)
    noctalia = action in ("lock", "suspend") and _noctalia_running()

    if action == "lock":
        candidates = _lock_candidates(ids, wayland, noctalia)
    elif action == "suspend":
        candidates = _suspend_candidates(
            noctalia,
            _noctalia_lock_on_suspend(env) if noctalia else False,
        )
    elif action == "shutdown":
        candidates = _poweroff_candidates()
    elif action == "reboot":
        candidates = _reboot_candidates()
    elif action == "logout":
        candidates = _logout_candidates(ids, env)
    else:
        raise ValueError(f"unknown action: {action}")

    seen = set()
    result = []
    for argv, blocking in candidates:
        key = tuple(argv)
        if key not in seen:
            seen.add(key)
            result.append((key, blocking))
    return result


def _run_command(argv, blocking):
    """执行单个候选命令，成功返回 True

    blocking=True 表示该程序会前台运行（如 swaylock / i3lock），
    在后台启动并短暂等待：进程仍在运行视为已开始锁屏；立即异常退出则视为失败。
    """

    try:
        if blocking:
            process = subprocess.Popen(
                list(argv),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            try:
                return process.wait(timeout=0.5) == 0
            except subprocess.TimeoutExpired:
                return True

        result = subprocess.run(
            list(argv),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        return result.returncode == 0
    except OSError:
        return False


def execute(action, env=None, which=shutil.which, runner=_run_command):
    """按优先级尝试动作的所有候选方式，任一成功即返回 True"""

    if env is None:
        env = os.environ

    candidates = _candidates_for(action, env)
    available = [
        (argv, blocking)
        for argv, blocking in candidates
        if which(argv[0])
    ]

    if not available:
        print(
            f"qrdock: no available method for '{action}'",
            file=sys.stderr,
        )
        return False

    tried = []
    for argv, blocking in available:
        if runner(argv, blocking):
            return True
        tried.append(" ".join(argv))

    print(
        f"qrdock: failed to execute '{action}'; tried: "
        + ", ".join(tried),
        file=sys.stderr,
    )
    return False


def lock():
    return execute("lock")


def suspend():
    return execute("suspend")


def reboot():
    return execute("reboot")


def shutdown():
    return execute("shutdown")


def logout():
    return execute("logout")


# 动作列表：id 用于配置引用，name 用于 UI 展示，icon 为图标路径，func 为对应执行函数
ACTIONS = [
    {"id": "shutdown", "name": "关机", "icon": ICON_DIR / "power.svg", "func": shutdown},
    {"id": "reboot", "name": "重启", "icon": ICON_DIR / "refresh.svg", "func": reboot},
    {"id": "logout", "name": "注销", "icon": ICON_DIR / "logout.svg", "func": logout},
    {"id": "lock", "name": "锁屏", "icon": ICON_DIR / "lock.svg", "func": lock},
    {"id": "suspend", "name": "睡眠", "icon": ICON_DIR / "moon.svg", "func": suspend},
]
