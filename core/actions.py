import os
from pathlib import Path
import subprocess
import sys


BACKEND_DIR = Path(__file__).parent.parent / "backend" / "linux"


ACTIONS = [
    {
        "id": "shutdown",
        "name": "关机",
        "script": "shutdown.sh",
    },
    {
        "id": "reboot",
        "name": "重启",
        "script": "reboot.sh",
    },
    {
        "id": "lock",
        "name": "锁屏",
        "script": "lock.sh",
    },
    {
        "id": "suspend",
        "name": "睡眠",
        "script": "suspend.sh",
    },
]


def execute_action(action):
    script = BACKEND_DIR / action["script"]

    if not script.is_file():
        print(f"错误：脚本不存在：{script}", file=sys.stderr)
        return

    if not os.access(script, os.X_OK):
        print(f"错误：脚本不可执行：{script}", file=sys.stderr)
        return

    try:
        subprocess.Popen([str(script)])
    except OSError as e:
        print(f"错误：执行脚本失败：{script}：{e}", file=sys.stderr)