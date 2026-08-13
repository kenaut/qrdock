import os
import subprocess
from pathlib import Path


ICON_DIR = Path(__file__).parent.parent / "assets" / "icons"


def lock():
    subprocess.run(["loginctl", "lock-session"])


def suspend():
    subprocess.run(["systemctl", "suspend"])


def reboot():
    subprocess.run(["systemctl", "reboot"])


def shutdown():
    subprocess.run(["systemctl", "poweroff"])


def logout():
    # terminate-session 需要会话 ID，改用 terminate-user 终止当前用户所有会话
    subprocess.run(["loginctl", "terminate-user", os.environ.get("USER", "")])


# 动作列表：id 用于配置引用，name 用于 UI 展示，icon 为图标路径，func 为对应执行函数
ACTIONS = [
    {"id": "shutdown", "name": "关机", "icon": ICON_DIR / "power.svg", "func": shutdown},
    {"id": "reboot", "name": "重启", "icon": ICON_DIR / "refresh.svg", "func": reboot},
    {"id": "logout", "name": "注销", "icon": ICON_DIR / "logout.svg", "func": logout},
    {"id": "lock", "name": "锁屏", "icon": ICON_DIR / "lock.svg", "func": lock},
    {"id": "suspend", "name": "睡眠", "icon": ICON_DIR / "moon.svg", "func": suspend},
]
