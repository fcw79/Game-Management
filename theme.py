"""Steam 全局主题 — 浅底深字（无白字）"""

GLOBAL_QSS = """
/* ===== 全局 ===== */
QWidget {
    background-color: #F8FAFC;
    color: #1E293B;
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 12px;
}

/* ===== 顶部标题栏 ===== */
QWidget#appHeader {
    background: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}

QLabel#appTitle {
    font-size: 18px;
    font-weight: 700;
    color: #0F172A;
    background: transparent;
}

QLabel#statusIcon {
    font-size: 10px;
    background: transparent;
}

QLabel#statusText {
    font-size: 12px;
    color: #64748B;
    background: transparent;
}

QPushButton#headerBtn {
    background: #F1F5F9;
    color: #334155;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 6px 18px;
    font-size: 12px;
    font-weight: 600;
    min-height: 32px;
}

QPushButton#headerBtn:hover {
    background: #E2E8F0;
    color: #1E293B;
}

QPushButton#headerBtn:checked {
    background: #DBEAFE;
    color: #1E40AF;
    border-color: #BFDBFE;
}

/* ===== 抽屉面板 ===== */
QWidget#drawerPanel {
    background: #FFFFFF;
    border-left: 1px solid #E2E8F0;
}

QWidget#drawerHeader {
    background: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}

QLabel#drawerTitle {
    font-size: 16px;
    font-weight: 700;
    color: #0F172A;
    background: transparent;
}

QPushButton#drawerCloseBtn {
    background: transparent;
    color: #64748B;
    border: none;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
}

QPushButton#drawerCloseBtn:hover {
    background: #F1F5F9;
    color: #1E293B;
}

/* ===== 标签页（保留以防其他地方使用） ===== */
QTabWidget::pane {
    border: none;
    background: #F8FAFC;
}

QTabBar::tab {
    background: transparent;
    color: #64748B;
    padding: 10px 28px;
    border: none;
    border-bottom: 2px solid transparent;
    font-size: 13px;
    font-weight: 600;
    min-width: 80px;
}

QTabBar::tab:selected {
    color: #3B82F6;
    border-bottom: 2px solid #3B82F6;
}

QTabBar::tab:hover:!selected {
    color: #1E293B;
}

/* ===== 滚动条 ===== */
QScrollArea {
    border: none;
    background: transparent;
}

QScrollBar:vertical {
    background: transparent;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #94A3B8;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #64748B;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* ===== 输入框 ===== */
QLineEdit {
    background: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 12px;
}

QLineEdit:focus {
    border-color: #3B82F6;
    background: #F5F8FF;
}

QLineEdit::placeholder {
    color: #94A3B8;
}

/* ===== 按钮通用 ===== */
QPushButton {
    border: none;
    border-radius: 10px;
    padding: 8px 18px;
    font-size: 12px;
    font-weight: 600;
    min-height: 34px;
}

/* 工具栏按钮 — 浅蓝底深蓝字 */
QPushButton[toolbar="true"] {
    background: #DBEAFE;
    color: #1E40AF;
}

QPushButton[toolbar="true"]:hover {
    background: #BFDBFE;
    color: #1E3A8A;
}

/* 主色按钮 — 浅绿底深绿字 */
QPushButton[primary="true"] {
    background: #DCFCE7;
    color: #166534;
}

QPushButton[primary="true"]:hover {
    background: #BBF7D0;
    color: #14532D;
}

/* 启动按钮 — 浅翠底深翠字 */
QPushButton[launch="true"] {
    background: #D1FAE5;
    color: #065F46;
}

QPushButton[launch="true"]:hover {
    background: #A7F3D0;
    color: #064E3B;
}

/* 危险按钮 — 浅红底深红字 */
QPushButton[danger="true"] {
    background: #FEE2E2;
    color: #991B1B;
}

QPushButton[danger="true"]:hover {
    background: #FECACA;
    color: #7F1D1D;
}

/* ===== 列表 ===== */
QListWidget {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    outline: none;
    padding: 6px;
    font-size: 12px;
}

QListWidget::item {
    background: transparent;
    color: #1E293B;
    padding: 10px 14px;
    border-radius: 8px;
    margin: 1px 0;
}

QListWidget::item:selected {
    background: #EFF6FF;
    color: #2563EB;
    font-weight: 600;
}

QListWidget::item:hover:!selected {
    background: #F1F5F9;
}

/* ===== 状态栏 ===== */
QStatusBar {
    background: #FFFFFF;
    color: #64748B;
    border-top: 1px solid #E2E8F0;
    font-size: 11px;
    padding: 4px 12px;
}

/* ===== 菜单 ===== */
QMenu {
    background: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    padding: 6px;
}

QMenu::item {
    padding: 7px 28px;
    border-radius: 6px;
}

QMenu::item:selected {
    background: #EFF6FF;
    color: #2563EB;
}

QMenu::separator {
    height: 1px;
    background: #CBD5E1;
    margin: 4px 10px;
}

/* ===== 消息框 ===== */
QMessageBox {
    background: #FFFFFF;
    color: #1E293B;
}

QMessageBox QPushButton {
    background: #DBEAFE;
    color: #1E40AF;
    padding: 6px 18px;
    border-radius: 8px;
}

QMessageBox QPushButton:hover {
    background: #BFDBFE;
    color: #1E3A8A;
}

/* ===== 标签 ===== */
QLabel {
    color: #1E293B;
    background: transparent;
}

QLabel[heading="true"] {
    font-size: 13px;
    font-weight: 700;
    color: #1E293B;
}
"""
