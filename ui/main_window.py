"""主窗口"""

import os
import sys

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStatusBar,
    QMessageBox, QApplication, QLabel, QPushButton
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon

import config
import steam_utils
from ui.account_tab import AccountTab
from ui.game_tab import GameTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game Management")

        base_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        icon_path = os.path.join(base_dir, "icon.png")
        self.setWindowIcon(QIcon(icon_path))

        self.resize(1100, 720)
        self.setMinimumSize(800, 500)

        screen = QApplication.primaryScreen().availableGeometry()
        self.move(
            (screen.width() - self.width()) // 2,
            (screen.height() - self.height()) // 2,
        )

        self._init_ui()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 顶部标题栏
        self._init_header()
        main_layout.addWidget(self.header)

        # 内容区域（游戏库 + 抽屉）
        content = QWidget()
        content_layout = QHBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # 游戏库主内容
        self.game_tab = GameTab()
        content_layout.addWidget(self.game_tab, 1)

        # 右侧抽屉
        self.drawer = self._create_drawer()
        self.drawer.setMaximumWidth(0)
        self.drawer.hide()  # 初始隐藏，彻底不占布局空间
        content_layout.addWidget(self.drawer)

        main_layout.addWidget(content, 1)

        # 状态栏
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self._refresh_status()

        # 抽屉动画
        self._drawer_anim = QPropertyAnimation(self.drawer, b"maximumWidth")
        self._drawer_anim.setDuration(280)
        self._drawer_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._drawer_anim.finished.connect(self._on_drawer_closed)

    def _init_header(self):
        self.header = QWidget()
        self.header.setObjectName("appHeader")
        self.header.setFixedHeight(60)
        layout = QHBoxLayout(self.header)
        layout.setContentsMargins(24, 0, 20, 0)
        layout.setSpacing(16)

        layout.addStretch()

        # 账号管理按钮
        self._btn_account = QPushButton("账号管理")
        self._btn_account.setObjectName("headerBtn")
        self._btn_account.setCheckable(True)
        self._btn_account.setCursor(Qt.PointingHandCursor)
        self._btn_account.clicked.connect(self._toggle_drawer)
        layout.addWidget(self._btn_account)

    def _create_drawer(self):
        drawer = QWidget()
        drawer.setObjectName("drawerPanel")
        layout = QVBoxLayout(drawer)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 抽屉头部
        drawer_header = QWidget()
        drawer_header.setObjectName("drawerHeader")
        drawer_header.setFixedHeight(60)
        dh_layout = QHBoxLayout(drawer_header)
        dh_layout.setContentsMargins(20, 0, 12, 0)

        dh_title = QLabel("账号管理")
        dh_title.setObjectName("drawerTitle")
        dh_layout.addWidget(dh_title)

        dh_layout.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setObjectName("drawerCloseBtn")
        close_btn.setFixedSize(32, 32)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self._close_drawer)
        dh_layout.addWidget(close_btn)

        layout.addWidget(drawer_header)

        # 账号管理内容
        self.account_tab = AccountTab(layout_mode="vertical")
        self.account_tab.account_changed.connect(self._on_account_switch)
        layout.addWidget(self.account_tab, 1)

        return drawer

    def _toggle_drawer(self, checked):
        if checked:
            self._open_drawer()
        else:
            self._close_drawer()

    def _open_drawer(self):
        self.drawer.show()  # 先显示，再展开动画
        self._drawer_anim.setStartValue(self.drawer.maximumWidth())
        self._drawer_anim.setEndValue(340)
        self._drawer_anim.start()
        self._btn_account.setChecked(True)

    def _close_drawer(self):
        self._drawer_anim.setStartValue(self.drawer.maximumWidth())
        self._drawer_anim.setEndValue(0)
        self._drawer_anim.start()
        self._btn_account.setChecked(False)

    def _on_drawer_closed(self):
        # 动画结束后隐藏抽屉，彻底释放布局空间
        if self.drawer.maximumWidth() <= 0:
            self.drawer.hide()

    def _refresh_status(self):
        pass

    def _on_account_switch(self, name):
        steam_utils.kill_steam()
        steam_utils.set_steam_user(name)
        config.set_active_account(name)
        steam_utils.launch_steam_offline()

        self._refresh_status()
        self.account_tab._refresh_list()
        self._close_drawer()

    def _on_tab_changed(self, index):
        pass
