import platform


def detect_system():
    system = platform.system()

    if system == "Linux":
        return "linux"

    elif system == "Windows":
        return "windows"

    else:
        return "unknown"
