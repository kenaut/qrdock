import argparse
import sys

from system.detect import detect_system
from i18n import DEFAULT_LANGUAGE, is_supported
from config import manager as config_manager


def parse_args():
    """解析命令行参数"""

    parser = argparse.ArgumentParser(
        prog="qrdock",
        description="轻量级跨平台系统操作启动器",
    )
    parser.add_argument(
        "-l", "--language",
        action="store_true",
        help="弹出窗口选择界面语言，并写入配置文件",
    )
    return parser.parse_args()


def load_actions(system):
    """根据操作系统加载对应的动作模块"""

    if system == "linux":
        from system import linux
        return linux

    elif system == "windows":
        from system import windows
        return windows

    return None


def select_language(app, current_language):
    """弹出语言选择窗口，返回用户选择的语言代号（连字符形式）

    用户取消时返回 None。
    """

    from ui.language_dialog import LanguageDialog

    dialog = LanguageDialog(current_language=current_language)
    if dialog.exec() == LanguageDialog.DialogCode.Accepted:
        return dialog.selected_language
    return None


def main():
    args = parse_args()

    system = detect_system()
    actions = load_actions(system)

    if actions is None:
        print(f"Unsupported operating system: {system}")
        return

    from PyQt6.QtWidgets import QApplication

    app = QApplication([])

    # 首次启动：配置文件不存在，进入语言选择流程
    if not config_manager.config_exists():
        selected = select_language(app, DEFAULT_LANGUAGE)
        if selected is None:
            # 用户取消，不创建配置，直接退出
            return

        config = {
            "language": selected,
            "shortcuts": {},
        }
        config_manager.save_config(config)
        print(f"首次启动，已创建配置并设置语言：{selected}")
        print(f"配置文件位置：{config_manager.get_config_file()}")

        # 重新加载配置，获取补齐后的默认快捷键
        config = config_manager.load_config()
    else:
        config = config_manager.load_config()

    # -l 参数：弹出语言选择窗口，选择后写入配置文件
    if args.language:
        selected = select_language(app, config["language"])
        if selected is None:
            # 用户取消，不修改配置，直接退出
            return

        if selected != config["language"]:
            config["language"] = selected
            config_manager.save_config(config)
            print(f"语言已设置为：{selected}")

    # 校验语言，不受支持时回退到默认语言
    language = config["language"]
    if not is_supported(language):
        print(
            f"Warning: unsupported language '{language}', "
            f"falling back to default '{DEFAULT_LANGUAGE}'",
            file=sys.stderr,
        )
        language = DEFAULT_LANGUAGE

    from ui.launcher import Launcher

    window = Launcher(actions, config["shortcuts"], language)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
