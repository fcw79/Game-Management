"""账号管理标签页"""

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QLineEdit, QMessageBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor

import config


class AccountTab(QWidget):
    account_changed = Signal(str)

    def __init__(self, layout_mode="horizontal"):
        self._layout_mode = layout_mode
        super().__init__()
        self._init_ui()
        self._refresh_list()

    def _init_ui(self):
        if self._layout_mode == "vertical":
            self._init_ui_vertical()
        else:
            self._init_ui_horizontal()

    def _init_ui_horizontal(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        # -- 左侧：账号列表 --
        left = QVBoxLayout()
        left.setSpacing(10)

        lbl = QLabel("账号列表")
        lbl.setProperty("heading", True)
        left.addWidget(lbl)

        self.list_widget = QListWidget()
        self.list_widget.currentRowChanged.connect(self._on_select)
        self.list_widget.setMinimumWidth(160)
        left.addWidget(self.list_widget)

        layout.addLayout(left, 1)

        # -- 右侧：编辑面板 --
        right = QVBoxLayout()
        right.setSpacing(12)

        # 面板容器
        panel = QWidget()
        panel.setStyleSheet(
            "background: #FFFFFF;"
            "border-radius: 12px;"
        )
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(16, 16, 16, 16)
        panel_layout.setSpacing(14)

        panel_title = QLabel("账号信息")
        panel_title.setProperty("heading", True)
        panel_layout.addWidget(panel_title)

        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("Steam 账号名")
        panel_layout.addWidget(self.edit_name)

        self.edit_password = QLineEdit()
        self.edit_password.setEchoMode(QLineEdit.Normal)
        self.edit_password.setPlaceholderText("密码")
        panel_layout.addWidget(self.edit_password)

        right.addWidget(panel)

        # -- 操作按钮 --
        self.btn_add = QPushButton("添加账号")
        self.btn_add.setProperty("primary", True)
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self._on_add)
        right.addWidget(self.btn_add)

        self.btn_delete = QPushButton("删除账号")
        self.btn_delete.setProperty("danger", True)
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.clicked.connect(self._on_delete)
        right.addWidget(self.btn_delete)

        self.btn_switch = QPushButton("切换账号")
        self.btn_switch.setProperty("primary", True)
        self.btn_switch.setCursor(Qt.PointingHandCursor)
        self.btn_switch.clicked.connect(self._on_switch)
        right.addWidget(self.btn_switch)

        right.addStretch()
        layout.addLayout(right, 2)

    def _init_ui_vertical(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # -- 账号列表 --
        lbl = QLabel("账号列表")
        lbl.setProperty("heading", True)
        layout.addWidget(lbl)

        self.list_widget = QListWidget()
        self.list_widget.currentRowChanged.connect(self._on_select)
        self.list_widget.setMinimumHeight(180)
        layout.addWidget(self.list_widget, 1)

        # -- 编辑面板 --
        panel = QWidget()
        panel.setStyleSheet(
            "background: #FFFFFF;"
            "border-radius: 12px;"
        )
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(12, 12, 12, 12)
        panel_layout.setSpacing(10)

        panel_title = QLabel("账号信息")
        panel_title.setProperty("heading", True)
        panel_layout.addWidget(panel_title)

        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("Steam 账号名")
        panel_layout.addWidget(self.edit_name)

        self.edit_password = QLineEdit()
        self.edit_password.setEchoMode(QLineEdit.Normal)
        self.edit_password.setPlaceholderText("密码")
        panel_layout.addWidget(self.edit_password)

        layout.addWidget(panel)

        # -- 操作按钮 --
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.btn_add = QPushButton("添加")
        self.btn_add.setProperty("primary", True)
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self._on_add)
        btn_row.addWidget(self.btn_add)

        self.btn_delete = QPushButton("删除")
        self.btn_delete.setProperty("danger", True)
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.clicked.connect(self._on_delete)
        btn_row.addWidget(self.btn_delete)

        layout.addLayout(btn_row)

        self.btn_switch = QPushButton("切换账号")
        self.btn_switch.setProperty("primary", True)
        self.btn_switch.setCursor(Qt.PointingHandCursor)
        self.btn_switch.clicked.connect(self._on_switch)
        layout.addWidget(self.btn_switch)

    def _refresh_list(self):
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        active = config.get_active_account()
        for acc in config.get_accounts():
            item = QListWidgetItem(acc["name"])
            if acc["name"] == active:
                item.setForeground(Qt.blue)
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)

    def _on_select(self, _row):
        item = self.list_widget.currentItem()
        if item is None:
            self.edit_name.clear()
            self.edit_password.clear()
            return
        name = item.text()
        password = config.get_account_password(name)
        self.edit_name.setText(name)
        self.edit_password.setText(password)

    def _on_add(self):
        name = self.edit_name.text().strip()
        password = self.edit_password.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入账号名")
            return
        config.add_account(name, password)
        self._refresh_list()
        self._select_account(name)

    def _on_delete(self):
        item = self.list_widget.currentItem()
        if item is None:
            return
        name = item.text()
        config.remove_account(name)
        self._refresh_list()

    def _on_switch(self):
        item = self.list_widget.currentItem()
        if item is None:
            return
        name = item.text()
        self.account_changed.emit(name)

    def _select_account(self, name):
        for i in range(self.list_widget.count()):
            if self.list_widget.item(i).text() == name:
                self.list_widget.setCurrentRow(i)
                break
