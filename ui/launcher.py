from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
)

from i18n import DEFAULT_LANGUAGE, translate


def load_icon(path, color="#ffffff", size=20):
    """加载 SVG 图标并着色为指定颜色"""

    renderer = QSvgRenderer(str(path))

    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()

    # 将非透明像素着色为目标颜色
    tinted = QPixmap(size, size)
    tinted.fill(QColor(color))
    tinted.setMask(pixmap.createMaskFromColor(
        Qt.GlobalColor.transparent,
        Qt.MaskMode.MaskInColor,
    ))

    return QIcon(tinted)


class Launcher(QWidget):
    def __init__(self, actions, shortcuts=None, language=None):
        super().__init__()

        self.actions = actions
        self.shortcuts = shortcuts or {}
        self.language = language or DEFAULT_LANGUAGE

        # 构建快捷键映射：{键: 动作}
        self.shortcut_actions = {}
        # 反向映射：{动作id: 键}，用于界面显示
        self.action_shortcuts = {}
        for key, action_id in self.shortcuts.items():
            for action in actions.ACTIONS:
                if action.get("id") == action_id:
                    self.shortcut_actions[key] = action
                    self.action_shortcuts[action_id] = key
                    break

        # 无边框 + 置顶
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
        )

        # 窗口大小
        self.setFixedSize(500, 300)

        # 操作列表
        self.list_widget = QListWidget()

        # 创建布局
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        layout.addWidget(self.list_widget)

        self.setLayout(layout)

        # 加载操作
        self.load_actions()

        # 默认选择第一项
        self.list_widget.setCurrentRow(0)
        self.list_widget.setFocus()

        # 双击执行
        self.list_widget.itemDoubleClicked.connect(
            self.execute_item
        )

        # 设置样式
        self.setStyleSheet("""
            QWidget {
                background-color: #202020;
                color: white;
                border-radius: 12px;
            }

            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
                font-size: 16px;
            }

            QListWidget::item {
                padding: 14px;
                border-radius: 8px;
            }

            QListWidget::item:selected {
                background-color: #404040;
            }
        """)

        # 窗口居中
        self.center_on_screen()

    def center_on_screen(self):
        """将窗口移动到屏幕中央"""

        screen = QApplication.primaryScreen()

        if screen is None:
            return

        geometry = screen.availableGeometry()

        x = geometry.x() + (
            geometry.width() - self.width()
        ) // 2

        y = geometry.y() + (
            geometry.height() - self.height()
        ) // 2

        self.move(x, y)

    def load_actions(self):
        """加载所有操作"""

        self.list_widget.clear()

        for action in self.actions.ACTIONS:
            # 名称 + 快捷键一起显示在文本里
            shortcut = self.action_shortcuts.get(action.get("id"))
            text = translate(self.language, action.get("id"))
            if shortcut:
                text += f"  [{shortcut}]"

            item = QListWidgetItem(text)

            if "icon" in action:
                item.setIcon(load_icon(action["icon"]))

            item.setData(
                Qt.ItemDataRole.UserRole,
                action,
            )

            self.list_widget.addItem(item)

    def execute_item(self, item):
        """执行选中的操作"""

        action = item.data(
            Qt.ItemDataRole.UserRole
        )

        action["func"]()

        self.close()

    def keyPressEvent(self, event):
        """处理键盘事件"""

        # 快捷键优先处理
        key_name = event.text().upper()
        if key_name in self.shortcut_actions:
            self.shortcut_actions[key_name]["func"]()
            self.close()
            return

        if event.key() == Qt.Key.Key_Escape:
            self.close()

        elif event.key() == Qt.Key.Key_Down:
            current = self.list_widget.currentRow()

            if current < self.list_widget.count() - 1:
                self.list_widget.setCurrentRow(
                    current + 1
                )

        elif event.key() == Qt.Key.Key_Up:
            current = self.list_widget.currentRow()

            if current > 0:
                self.list_widget.setCurrentRow(
                    current - 1
                )

        elif event.key() in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
        ):
            item = self.list_widget.currentItem()

            if item is not None:
                self.execute_item(item)

        else:
            super().keyPressEvent(event)
