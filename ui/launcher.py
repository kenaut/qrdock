from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
)

from core.actions import ACTIONS, execute_action


class Launcher(QWidget):
    def __init__(self):
        super().__init__()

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

        for action in ACTIONS:
            item = QListWidgetItem(action["name"])

            item.setData(
                Qt.ItemDataRole.UserRole,
                action
            )

            self.list_widget.addItem(item)

    def execute_item(self, item):
        """执行选中的操作"""

        action = item.data(
            Qt.ItemDataRole.UserRole
        )

        execute_action(action)

        self.close()

    def keyPressEvent(self, event):
        """处理键盘事件"""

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