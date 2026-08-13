from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
)

from i18n import SUPPORTED_LANGUAGES


class LanguageDialog(QDialog):
    """语言选择对话框

    列出所有支持的语言，用户选择后返回语言代号。
    """

    def __init__(self, current_language=None, parent=None):
        super().__init__(parent)

        self.setWindowTitle("选择语言 / Select Language")
        self.setFixedSize(360, 420)

        self.selected_language = current_language

        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("选择界面语言 / Select Language")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        self.list_widget = QListWidget()
        for code, name in SUPPORTED_LANGUAGES.items():
            item = QListWidgetItem(f"{name}  ({code})")
            item.setData(Qt.ItemDataRole.UserRole, code)
            self.list_widget.addItem(item)

            if code == current_language:
                self.list_widget.setCurrentItem(item)

        self.list_widget.itemDoubleClicked.connect(self._accept)
        layout.addWidget(self.list_widget)

        # 按钮行
        button_row = QHBoxLayout()
        button_row.addStretch()

        cancel_btn = QPushButton("取消 / Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_row.addWidget(cancel_btn)

        ok_btn = QPushButton("确定 / OK")
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(self._accept)
        button_row.addWidget(ok_btn)

        layout.addLayout(button_row)

        self.setLayout(layout)

        self.setStyleSheet("""
            QDialog {
                background-color: #202020;
                color: white;
            }
            QListWidget {
                background-color: #2a2a2a;
                border: none;
                border-radius: 8px;
                font-size: 15px;
            }
            QListWidget::item {
                padding: 10px;
                border-radius: 6px;
            }
            QListWidget::item:selected {
                background-color: #404040;
            }
            QPushButton {
                background-color: #404040;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)

    def _accept(self):
        """确认选择，保存语言代号并关闭"""

        item = self.list_widget.currentItem()
        if item is not None:
            self.selected_language = item.data(Qt.ItemDataRole.UserRole)
        self.accept()
