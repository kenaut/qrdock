from pathlib import Path
import subprocess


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

    subprocess.Popen(
        [str(script)]
    )