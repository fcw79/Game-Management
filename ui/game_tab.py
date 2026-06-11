"""游戏库标签页"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QScrollArea, QFrame, QLabel, QGridLayout, QMenu, QMessageBox,
    QInputDialog, QFileDialog, QSizePolicy, QGraphicsDropShadowEffect,
    QDialog
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QPixmap, QFont, QAction, QCursor, QColor

import os
import shutil
from pathlib import Path

import config
import steam_utils


class RenameDialog(QDialog):
    def __init__(self, parent=None, current_name=""):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedWidth(360)

        container = QFrame(self)
        container.setStyleSheet(
            "QFrame {"
            "  background: #FFFFFF;"
            "  border: none;"
            "  border-radius: 16px;"
            "}"
        )
        shadow = QGraphicsDropShadowEffect(container)
        shadow.setBlurRadius(24)
        shadow.setColor(QColor(0, 0, 0, 50))
        shadow.setOffset(0, 6)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("修改游戏名称")
        title.setStyleSheet(
            "color: #0F172A;"
            "font-size: 16px;"
            "font-weight: 700;"
            "background: transparent;"
        )
        layout.addWidget(title)

        self.edit = QLineEdit()
        self.edit.setPlaceholderText("输入新的游戏名称")
        self.edit.setText(current_name)
        self.edit.setStyleSheet(
            "QLineEdit {"
            "  background: #F1F5F9;"
            "  border: none;"
            "  border-radius: 10px;"
            "  padding: 10px 14px;"
            "  font-size: 14px;"
            "  color: #0F172A;"
            "}"
        )
        layout.addWidget(self.edit)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        btn_cancel = QPushButton("取消")
        btn_cancel.setStyleSheet(
            "QPushButton {"
            "  background: #F1F5F9;"
            "  color: #64748B;"
            "  border: none;"
            "  border-radius: 10px;"
            "  padding: 10px 20px;"
            "  font-size: 14px;"
            "  font-weight: 600;"
            "}"
            "QPushButton:hover { background: #E2E8F0; }"
        )
        btn_cancel.clicked.connect(self.reject)

        btn_ok = QPushButton("确认")
        btn_ok.setStyleSheet(
            "QPushButton {"
            "  background: #0F172A;"
            "  color: #FFFFFF;"
            "  border: none;"
            "  border-radius: 10px;"
            "  padding: 10px 20px;"
            "  font-size: 14px;"
            "  font-weight: 600;"
            "}"
            "QPushButton:hover { background: #1E293B; }"
        )
        btn_ok.clicked.connect(self.accept)

        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_ok)
        layout.addLayout(btn_layout)

        dlg_layout = QVBoxLayout(self)
        dlg_layout.setContentsMargins(20, 20, 20, 20)
        dlg_layout.addWidget(container)


class GameCard(QFrame):
    launch_clicked = Signal(str)  # appid
    bind_clicked = Signal(str)    # appid

    def __init__(self, appid, name, bound_account, icon_path):
        super().__init__()
        self.setObjectName("gameCard")
        self.setStyleSheet(
            "#gameCard {"
            "  background: #FFFFFF;"
            "  border: none;"
            "  border-radius: 16px;"
            "}"
        )
        self.setMinimumWidth(160)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.setCursor(Qt.PointingHandCursor)
        self._appid = appid
        self._icon_path = icon_path

        # 柔和阴影
        self._shadow = QGraphicsDropShadowEffect(self)
        self._shadow.setBlurRadius(24)
        self._shadow.setColor(QColor(0, 0, 0, 40))
        self._shadow.setOffset(0, 6)
        self.setGraphicsEffect(self._shadow)

        self._setup_ui(name, bound_account)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        cover_width = self.width() - 28
        if cover_width > 0 and hasattr(self, '_cover_wrap'):
            cover_height = int(cover_width * 86 / 184)
            self._cover_wrap.setFixedHeight(cover_height)

    def enterEvent(self, event):
        self._shadow.setBlurRadius(36)
        self._shadow.setColor(QColor(0, 0, 0, 70))
        self._shadow.setOffset(0, 10)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._shadow.setBlurRadius(24)
        self._shadow.setColor(QColor(0, 0, 0, 40))
        self._shadow.setOffset(0, 6)
        super().leaveEvent(event)

    def _setup_ui(self, name, bound_account):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(14, 14, 14, 14)

        # -- 封面图 --
        self._cover_wrap = QFrame()
        self._cover_wrap.setStyleSheet(
            "QFrame {"
            "  background: #F1F5F9;"
            "  border: none;"
            "  border-radius: 12px;"
            "}"
        )
        cover_layout = QVBoxLayout(self._cover_wrap)
        cover_layout.setContentsMargins(0, 0, 0, 0)
        cover_layout.setSpacing(0)

        self._icon_lbl = QLabel()
        self._icon_lbl.setAlignment(Qt.AlignCenter)
        self._icon_lbl.setScaledContents(True)
        self._icon_lbl.setStyleSheet("background: transparent; border: none;")
        pixmap = QPixmap(self._icon_path) if self._icon_path else QPixmap()
        if pixmap.isNull():
            pixmap = QPixmap(184, 86)
            pixmap.fill(Qt.lightGray)
        self._icon_lbl.setPixmap(pixmap)
        cover_layout.addWidget(self._icon_lbl)

        layout.addWidget(self._cover_wrap, alignment=Qt.AlignCenter)

        # -- 游戏名 --
        name_lbl = QLabel(name)
        name_lbl.setObjectName("game_name")
        name_lbl.setAlignment(Qt.AlignCenter)
        name_lbl.setStyleSheet(
            "color: #0F172A;"
            "font-size: 13px;"
            "font-weight: 700;"
            "padding: 4px 2px;"
            "background: transparent;"
        )
        name_lbl.setWordWrap(True)
        name_lbl.setMaximumHeight(40)
        layout.addWidget(name_lbl)

        # -- 启动按钮 --
        btn = QPushButton("启动游戏")
        btn.setProperty("launch", True)
        btn.style().unpolish(btn)
        btn.style().polish(btn)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setMinimumHeight(36)
        btn.clicked.connect(lambda: self.launch_clicked.emit(self._appid))
        layout.addWidget(btn)


class GameTab(QWidget):
    def __init__(self):
        super().__init__()
        self._cards = {}  # appid -> GameCard
        self._current_games = []
        self._col_count = 4
        self._resize_timer = None
        self._init_ui()

    def showEvent(self, event):
        super().showEvent(event)
        if not getattr(self, "_loaded", False):
            self._loaded = True
            # 延迟 50ms 确保窗口布局完成后再渲染
            QTimer.singleShot(50, self._load_cache)

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)

        # 顶部工具栏
        toolbar = QHBoxLayout()

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("搜索游戏...")
        self.search_box.textChanged.connect(self._filter)
        toolbar.addWidget(self.search_box)

        btn_rescan = QPushButton("重新扫描")
        btn_rescan.setProperty("toolbar", True)
        btn_rescan.clicked.connect(self.scan_games)
        toolbar.addWidget(btn_rescan)

        btn_add = QPushButton("手动添加")
        btn_add.setProperty("toolbar", True)
        btn_add.clicked.connect(self._manual_add)
        toolbar.addWidget(btn_add)

        layout.addLayout(toolbar)

        # 游戏网格滚动区
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background: transparent;")
        self.grid_container.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.grid = QGridLayout(self.grid_container)
        self.grid.setSpacing(12)
        self.grid.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.grid_container)
        scroll.setAlignment(Qt.AlignTop)

        layout.addWidget(scroll)

    def _load_cache(self):
        """启动时加载缓存的游戏列表，无需扫描磁盘。"""
        cached = config.get_game_cache()
        if not cached:
            return
        manual = config.get_manual_games()
        games = list(cached)
        scanned_ids = {g["appid"] for g in games}
        for appid, name in manual.items():
            if appid not in scanned_ids:
                games.append({"appid": appid, "name": name})
        self._render_games(games)

    def scan_games(self):
        """重新扫描 Steam 目录并更新缓存。"""
        games = steam_utils.scan_games()
        # 缓存原始扫描结果
        config.set_game_cache(games)

        bindings = config.get_game_bindings()
        manual = config.get_manual_games()

        scanned_ids = {g["appid"] for g in games}
        for appid, name in manual.items():
            if appid not in scanned_ids:
                games.append({"appid": appid, "name": name})

        self._render_games(games)

    def _calc_col_count(self):
        """根据 GameTab 自身宽度计算列数，上限 4 列。"""
        w = self.width() - 40 - 12  # 左右 margin + 滚动条预留
        return min(max(1, w // (184 + 12)), 4)

    def _render_games(self, games):
        """根据游戏列表渲染卡片网格。"""
        self._current_games = list(games)
        bindings = config.get_game_bindings()
        aliases = config.get_game_aliases()

        for card in self._cards.values():
            card.setParent(None)
        self._cards.clear()

        self._col_count = self._calc_col_count()
        col_count = self._col_count

        # 清除所有旧的列拉伸，防止列数变化后残留
        for c in range(self.grid.columnCount()):
            self.grid.setColumnStretch(c, 0)

        for i, g in enumerate(games):
            appid = g["appid"]
            bound = bindings.get(appid, "")
            icon = steam_utils.get_game_icon_path(appid)
            display_name = aliases.get(appid) or g["name"]
            card = GameCard(appid, display_name, bound, icon)
            card.launch_clicked.connect(self._on_launch)
            card.setContextMenuPolicy(Qt.CustomContextMenu)
            card.customContextMenuRequested.connect(
                lambda pos, aid=appid: self._context_menu(pos, aid)
            )
            row, col = divmod(i, col_count)
            self.grid.addWidget(card, row, col)
            self._cards[appid] = card

        for c in range(col_count):
            self.grid.setColumnStretch(c, 1)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not self._current_games:
            return
        if self._resize_timer:
            self._resize_timer.stop()
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.timeout.connect(self._do_layout)
        self._resize_timer.start(200)

    def _do_layout(self):
        if not self._current_games:
            return
        new_col = self._calc_col_count()
        if new_col != self._col_count:
            self._col_count = new_col
            self._render_games(self._current_games)

    def _filter(self, text):
        for appid, card in self._cards.items():
            card.setVisible(text.lower() in card.findChild(QLabel, "game_name").text().lower())

    def _on_launch(self, appid):
        # 手动游戏：直接启动 exe
        if appid.startswith("manual_"):
            exe = config.get_manual_game_exe(appid)
            if not exe or not os.path.exists(exe):
                QMessageBox.warning(self, "提示", "未找到游戏程序文件")
                return
            os.startfile(exe)
            return

        bindings = config.get_game_bindings()
        target_account = bindings.get(appid, "")
        if not target_account:
            QMessageBox.warning(self, "提示", "请先为该游戏绑定一个账号（右键卡片 → 更换绑定账号）")
            return

        current_user = steam_utils.get_current_steam_user()
        if current_user != target_account:
            steam_utils.kill_steam()
            steam_utils.set_steam_user(target_account)
            current_user = target_account

        # 确保 Steam 离线运行
        if not steam_utils.is_steam_running():
            steam_utils.launch_steam_offline()
            import time
            time.sleep(3)

        steam_utils.launch_game(appid)

    def _context_menu(self, pos, appid):
        menu = QMenu(self)
        accounts = config.get_accounts()
        bindings = config.get_game_bindings()

        # 绑定账号（二级菜单）
        bind_menu = menu.addMenu("绑定账号")
        for acc in accounts:
            action = QAction(acc["name"], bind_menu)
            if bindings.get(appid) == acc["name"]:
                action.setCheckable(True)
                action.setChecked(True)
            action.triggered.connect(
                lambda checked, aid=appid, a=acc["name"]: self._set_binding(aid, a)
            )
            bind_menu.addAction(action)

        action_clear = QAction("清除绑定", menu)
        action_clear.triggered.connect(lambda checked, aid=appid: self._set_binding(aid, ""))
        menu.addAction(action_clear)

        menu.addSeparator()
        action_rename = QAction("修改名称", menu)
        action_rename.triggered.connect(lambda checked, aid=appid: self._rename_game(aid))
        menu.addAction(action_rename)

        action_cover = QAction("更换封面", menu)
        action_cover.triggered.connect(lambda checked, aid=appid: self._change_cover(aid))
        menu.addAction(action_cover)

        action_remove = QAction("移除游戏", menu)
        action_remove.triggered.connect(lambda checked, aid=appid: self._remove_game(aid))
        menu.addAction(action_remove)

        card = self._cards.get(appid)
        if card:
            menu.popup(card.mapToGlobal(pos))

    def _set_binding(self, appid, account_name):
        if account_name:
            config.set_game_binding(appid, account_name)
        else:
            config.remove_game_binding(appid)
        # 直接刷新显示，不重新扫描硬盘
        self._render_games(self._current_games)

    def _remove_game(self, appid):
        manual = config.get_manual_games()
        if appid in manual:
            config.remove_manual_game(appid)
        else:
            config.remove_game_from_cache(appid)
        config.remove_game_binding(appid)
        config.remove_game_alias(appid)
        # 直接从缓存刷新显示，不重新扫描硬盘
        cached = config.get_game_cache()
        games = list(cached)
        scanned_ids = {g["appid"] for g in games}
        manual = config.get_manual_games()
        for appid_manual, name in manual.items():
            if appid_manual not in scanned_ids:
                games.append({"appid": appid_manual, "name": name})
        self._render_games(games)

    def _change_cover(self, appid):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择封面图片", "",
            "图片文件 (*.jpg *.jpeg *.png *.bmp)"
        )
        if not file_path:
            return
        cache_dir = config.COVERS_DIR
        cache_dir.mkdir(parents=True, exist_ok=True)
        ext = os.path.splitext(file_path)[1] or ".jpg"
        dest = cache_dir / f"{appid}{ext}"
        # 清除旧封面（可能有不同扩展名）
        for old in cache_dir.glob(f"{appid}.*"):
            old.unlink()
        shutil.copy2(file_path, dest)
        self.scan_games()

    def _rename_game(self, appid):
        aliases = config.get_game_aliases()
        cached = config.get_game_cache()
        manual = config.get_manual_games()

        current_name = aliases.get(appid, "")
        if not current_name:
            for g in cached:
                if g["appid"] == appid:
                    current_name = g["name"]
                    break
            if not current_name:
                current_name = manual.get(appid, "")

        dlg = RenameDialog(self, current_name)
        if dlg.exec() != QDialog.Accepted:
            return
        name = dlg.edit.text().strip()
        if name:
            config.set_game_alias(appid, name)
        else:
            config.remove_game_alias(appid)
        self._render_games(self._current_games)

    def _manual_add(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择游戏程序", "",
            "可执行文件 (*.exe);;所有文件 (*.*)"
        )
        if not file_path:
            return

        import hashlib
        name = os.path.splitext(os.path.basename(file_path))[0]
        appid = "manual_" + hashlib.md5(file_path.encode()).hexdigest()[:8]

        # 检查是否已存在
        manual = config.get_manual_games()
        if appid in manual:
            QMessageBox.information(self, "提示", "该游戏已在库中")
            return

        config.add_manual_game(appid, name.strip(), file_path)
        self.scan_games()