import subprocess
from pathlib import Path


ICON_DIR = Path(__file__).parent.parent / "assets" / "icons"


def lock():
    subprocess.run(
        ["rundll32.exe", "user32.dll,LockWorkStation"]
    )


def suspend():
    subprocess.run(
        ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"]
    )


def reboot():
    subprocess.run(["shutdown", "/r", "/t", "0"])


def shutdown():
    subprocess.run(["shutdown", "/s", "/t", "0"])


def logout():
    subprocess.run(["shutdown", "/l"])


# 动作列表：id 用于配置引用，name 用于 UI 展示，icon 为图标路径，func 为对应执行函数
ACTIONS = [
    {"id": "shutdown", "name": "关机", "icon": ICON_DIR / "power.svg", "func": shutdown},
    {"id": "reboot", "name": "重启", "icon": ICON_DIR / "refresh.svg", "func": reboot},
    {"id": "logout", "name": "注销", "icon": ICON_DIR / "logout.svg", "func": logout},
    {"id": "lock", "name": "锁屏", "icon": ICON_DIR / "lock.svg", "func": lock},
    {"id": "suspend", "name": "睡眠", "icon": ICON_DIR / "moon.svg", "func": suspend},
]
