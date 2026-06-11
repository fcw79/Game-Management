# Game Management — 设计文档

## 1. 概述

Game Management 是一款 Windows 桌面工具，用于管理多个 Steam 账号、按游戏绑定不同账号，并支持以离线模式一键启动 Steam 进入游戏。程序采用便携模式，所有配置与缓存数据均存放在程序自身目录内，可随拷随用。

## 2. 技术栈

- **语言**：Python 3.10+（当前构建环境 3.14）
- **GUI 框架**：PySide6（Qt 6 for Python），使用 Fusion 风格
- **样式系统**：全局 QSS 主题（浅底深字配色方案）
- **打包工具**：PyInstaller（单文件夹模式）
- **数据存储**：JSON 配置文件，存放在 exe 同级 `data/` 目录

## 3. 项目结构

```
Game Management/
├── main.py                 # 应用入口
├── config.py               # 路径定义与 JSON 配置读写
├── steam_utils.py          # Steam 注册表操作、进程管理、游戏扫描
├── theme.py                # 全局 QSS 样式表
├── icon.png                # 应用图标
├── ui/
│   ├── __init__.py
│   ├── main_window.py      # 主窗口（游戏库 + 抽屉式账号管理）
│   ├── account_tab.py      # 账号管理组件
│   └── game_tab.py         # 游戏库组件（卡片网格 + 搜索 + 右键菜单）
├── Game Management.spec       # PyInstaller 打包配置
├── clear_hidden.py         # 辅助脚本：清空隐藏游戏列表
└── test_config.py          # 辅助脚本：检查配置文件内容
```

打包输出：

```
Game Management/
├── Game Management.exe        # 主程序
├── _internal/              # Python 运行时与 PySide6 依赖
└── data/                   # 运行时自动创建
    ├── config.json         # 账号、绑定、缓存等全部数据
    └── covers/             # 用户自定义游戏封面图片
```

## 4. 架构与数据流

程序采用单窗口架构，主界面为游戏库网格视图，账号管理通过右侧抽屉面板展开。

```
用户操作
  │
  ├─ 游戏库操作 ─── GameTab ──── steam_utils（扫描/启动/注册表）
  │                     │
  │                     └──── config（绑定/缓存/别名读写）
  │
  └─ 账号切换 ─── AccountTab ── MainWindow._on_account_switch()
                                    │
                                    ├─ steam_utils.kill_steam()
                                    ├─ steam_utils.set_steam_user()
                                    ├─ config.set_active_account()
                                    └─ steam_utils.launch_steam_offline()
```

## 5. 模块职责

### 5.1 config.py — 路径与配置管理

定义便携路径体系，管理 JSON 配置文件的完整读写接口。

**路径定义**：打包环境下 `BASE_DIR` 取 `sys.executable` 所在目录，开发环境下取脚本目录。所有数据路径基于 `BASE_DIR / "data"` 派生，包括 `CONFIG_DIR`（配置目录）、`CONFIG_FILE`（config.json 路径）、`COVERS_DIR`（封面缓存目录）。

**数据接口**：提供账号增删查、游戏绑定管理、手动游戏管理、隐藏游戏管理、游戏扫描缓存、游戏别名等全部 CRUD 函数。每次读写均为全量加载-修改-写回模式。配置文件损坏时自动备份为 `.json.bak` 并返回默认结构。

### 5.2 steam_utils.py — Steam 交互

封装所有与 Steam 客户端的交互逻辑。

**注册表操作**：通过 `HKCU\Software\Valve\Steam` 读写 `AutoLoginUser` 字段实现账号切换。

**路径检测**：依次查询 `HKLM\SOFTWARE\WOW6432Node\Valve\Steam\InstallPath` 和常见安装目录（`C:\Program Files (x86)\Steam` 等）定位 Steam 安装路径。

**进程管理**：通过 `tasklist` 检测 Steam 进程，通过 `taskkill /F` 结束进程，以 `steam.exe -offline -silent` 启动离线模式。

**游戏扫描**：解析 `steamapps/libraryfolders.vdf` 获取所有 Steam 库路径，遍历各库下的 `appmanifest_*.acf` 文件提取 AppID 和游戏名，自动过滤 Steamworks 公共组件并去重。

**封面获取**：按优先级查找游戏封面 — Steam 本地缓存（`appcache/librarycache/` 下的 `_library_600x900.jpg` 或 `_header.jpg`）→ 用户自定义封面（`data/covers/` 下按 AppID 匹配）。

**游戏启动**：通过 `steam://rungameid/<AppID>` 协议启动 Steam 游戏；手动添加的游戏直接调用 `os.startfile()` 启动 exe。

### 5.3 main_window.py — 主窗口

顶层窗口容器，包含标题栏、游戏库主区域和右侧抽屉面板。

**标题栏**：固定 60px 高度，显示应用标题和"账号管理"按钮（切换抽屉开关）。

**抽屉面板**：宽 340px，通过 `QPropertyAnimation` 实现平滑滑入/滑出动画（280ms，OutCubic 缓动），内嵌 `AccountTab` 组件。

**账号切换联动**：收到 `account_changed` 信号后依次执行结束 Steam → 修改注册表 → 离线启动，然后刷新列表并关闭抽屉。

### 5.4 account_tab.py — 账号管理

支持水平和垂直两种布局模式（抽屉内使用垂直模式）。

**功能**：账号列表展示（当前激活账号蓝色加粗标记）、账号信息编辑（名称 + 密码）、添加/删除账号、切换账号（发射 `account_changed` 信号触发主窗口联动）。

### 5.5 game_tab.py — 游戏库

主界面核心组件，以响应式卡片网格展示游戏库。

**游戏卡片（GameCard）**：显示封面图、游戏名、启动按钮。悬停时阴影增强交互反馈。封面图宽高比固定为 184:86。

**响应式布局**：监听窗口 resize 事件，通过 debounce（200ms）动态计算列数，自动重新排列卡片网格。

**搜索过滤**：顶部搜索框实时按游戏名过滤卡片显示/隐藏。

**启动时加载**：优先从 `config.json` 的 `game_cache` 字段加载上次扫描结果，避免每次启动都扫描磁盘，实现快速显示。

**右键菜单**：绑定账号（二级子菜单列出所有账号，可勾选/清除）、修改名称（弹出自定义 RenameDialog）、更换封面（文件选择器，支持 jpg/png/bmp）、移除游戏。

**手动添加**：通过文件选择器选取 exe 文件，自动生成 `manual_` 前缀的虚拟 AppID，记录文件名和 exe 路径。

### 5.6 theme.py — 全局样式

以 QSS 字符串定义全局主题，采用浅色背景 + 深色文字的设计语言。

**配色体系**：主背景 `#F8FAFC`、卡片白底、按钮按功能分色（工具栏浅蓝、主操作浅绿、启动按钮浅翠、危险操作浅红），所有按钮均为深色系文字，无白色文字。

**组件样式覆盖**：标题栏、抽屉面板、滚动条（6px 窄条）、输入框、列表、右键菜单、消息框等全部统一风格。

## 6. 核心流程

### 6.1 账号切换

```
1. 结束 Steam 进程（taskkill /F /IM steam.exe）
2. 写入注册表 AutoLoginUser = 目标账号名
3. 记录激活账号到 config.json
4. 以 -offline -silent 参数启动 Steam
```

### 6.2 启动游戏

```
1. 判断游戏类型：
   ├─ 手动添加的游戏 → 直接 os.startfile(exe_path)
   └─ Steam 游戏 → 继续下方流程
2. 读取该游戏绑定的账号名
3. 检查当前 AutoLoginUser 是否匹配，不匹配则执行账号切换（步骤 1-2）
4. 若 Steam 未运行则以离线模式启动，等待 3 秒
5. 通过 steam://rungameid/<AppID> 启动游戏
```

### 6.3 扫描游戏库

```
1. 查找 Steam 安装目录
2. 解析 libraryfolders.vdf 获取所有游戏库路径
3. 遍历各库下的 appmanifest_*.acf 文件
4. 提取 AppID 和游戏名，过滤公共组件并去重
5. 将扫描结果写入 game_cache 缓存
6. 合并手动添加的游戏
7. 为每个游戏匹配绑定账号、别名和封面图标
8. 渲染卡片网格
```

## 7. 数据模型

`config.json` 完整结构：

```json
{
  "accounts": [
    {"name": "账号A", "password": "123456"},
    {"name": "账号B", "password": "abcdef"}
  ],
  "active_account": "账号A",
  "game_bindings": {
    "730": "账号A",
    "2358720": "账号B"
  },
  "manual_games": {
    "manual_a1b2c3d4": {
      "name": "非Steam游戏",
      "exe_path": "D:\\Games\\game.exe"
    }
  },
  "hidden_games": ["480"],
  "game_aliases": {
    "730": "CS2"
  },
  "game_cache": [
    {"appid": "730", "name": "Counter-Strike 2"},
    {"appid": "570", "name": "Dota 2"}
  ]
}
```

各字段说明：

- **accounts**：Steam 账号列表，name 为登录用户名，password 为明文密码（用于显示，非自动登录）
- **active_account**：当前激活的账号名，启动时高亮显示
- **game_bindings**：AppID → 账号名的映射，启动游戏时自动切换到对应账号
- **manual_games**：手动添加的非 Steam 游戏，虚拟 AppID 格式为 `manual_` + 哈希值
- **hidden_games**：已隐藏的 AppID 列表
- **game_aliases**：用户自定义的游戏显示名称，优先级高于原始名称
- **game_cache**：上次扫描结果的缓存，用于快速启动显示

## 8. 窗口规范

- 默认尺寸：1100 × 720
- 最小尺寸：800 × 500
- 启动时居中屏幕（基于主屏幕可用区域计算）
- 抽屉面板宽度：340px，动画时长 280ms
- 游戏卡片最小宽度：160px，封面宽高比 184:86
- 网格列数随窗口宽度自适应调整

## 9. 异常处理

| 场景 | 处理方式 |
|------|---------|
| Steam 未安装 | 扫描返回空列表，游戏库显示为空 |
| Steam 进程无法结束 | taskkill 静默失败，继续执行后续步骤 |
| 注册表项不存在 | 读取返回空字符串，写入静默忽略 |
| 游戏未绑定账号 | 弹出提示框引导用户右键绑定 |
| 手动游戏 exe 不存在 | 弹出"未找到游戏程序文件"提示 |
| Steam 图标缓存缺失 | 显示灰色默认占位图 |
| JSON 配置文件损坏 | 自动备份为 .json.bak，返回默认空结构 |
| libraryfolders.vdf 不存在 | 扫描返回空列表 |

## 10. 打包与分发

使用 PyInstaller 单文件夹模式打包，spec 文件为 `Game Management.spec`。

打包命令：`pyinstaller "Game Management.spec" --noconfirm`

分发时需将整个 `Game Management` 文件夹打包（如 zip），用户解压后运行 `Game Management.exe` 即可使用，无需安装 Python 或任何依赖。数据文件在首次运行时自动创建于 exe 同级的 `data/` 目录。
