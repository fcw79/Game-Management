# Game Management

一款 Windows 桌面工具，用于管理多个 Steam 账号、按游戏绑定不同账号，并支持以离线模式一键启动 Steam 进入游戏。

## 特性

- **多账号管理** — 添加、删除、编辑 Steam 账号，一键切换当前激活账号
- **游戏库展示** — 自动扫描 Steam 游戏库，以响应式卡片网格展示游戏封面与名称
- **游戏-账号绑定** — 每款游戏可绑定独立账号，启动时自动切换并登录
- **离线模式启动** — 账号切换后以 `steam.exe -offline -silent` 启动，避免在线冲突
- **手动添加游戏** — 支持添加非 Steam 游戏，通过 exe 路径直接启动
- **自定义别名与封面** — 可为游戏设置自定义名称，更换封面图片
- **游戏隐藏** — 隐藏不想在库中显示的游戏
- **便携模式** — 所有配置与缓存存放在程序自身目录，可随拷随用，无需安装

## 技术栈

- **语言**：Python 3.10+
- **GUI 框架**：[PySide6](https://pypi.org/project/PySide6/)（Qt 6 for Python），使用 Fusion 风格
- **样式系统**：全局 QSS 主题（浅底深字配色方案）
- **打包工具**：[PyInstaller](https://pyinstaller.org/)（单文件夹模式）
- **数据存储**：JSON 配置文件，位于 `data/config.json`

## 安装方式

### 方式一：下载打包版（推荐）

下载最新 Release 中的 `Game Management.zip`，解压后双击 `Game Management.exe` 即可使用。无需安装 Python 或任何依赖。

### 方式二：从源码运行

```bash
# 1. 克隆项目
git clone <仓库地址>
cd "Game Management"

# 2. 创建虚拟环境（可选）
python -m venv venv
venv\Scripts\activate

# 3. 安装依赖
pip install PySide6

# 4. 启动
python main.py
```

### 从源码打包

```bash
pip install pyinstaller
pyinstaller "Game Management.spec" --noconfirm
```

打包输出位于 `dist/Game Management/`，将该文件夹分发即可。

## 使用说明

### 账号管理

点击右上角"账号管理"按钮打开抽屉面板，可以：

- 添加新账号（名称 + 密码）
- 切换当前激活账号（蓝底高亮）
- 删除账号

切换账号时，程序会自动结束 Steam 进程、写入注册表 `AutoLoginUser`、然后以离线模式重新启动 Steam。

### 游戏库

程序启动时优先从缓存加载游戏列表，可点击顶部搜索框实时过滤。

右键点击游戏卡片可：

- **绑定账号** — 选择该游戏专属的登录账号
- **修改名称** — 设置自定义游戏别名
- **更换封面** — 选择本地图片（jpg/png/bmp）作为封面
- **移除游戏** — 从库中隐藏该游戏

### 手动添加游戏

点击"手动添加"按钮，选择 exe 文件即可将非 Steam 游戏加入库中。

### 启动游戏

点击游戏卡片上的"启动"按钮：程序会自动检查绑定账号、必要时切换账号、启动 Steam（如未运行），然后通过 `steam://rungameid/` 协议启动游戏。手动添加的游戏直接调用 `os.startfile()` 启动。

## 项目结构

```
Game Management/
├── main.py                  # 应用入口
├── config.py                # 路径定义与 JSON 配置读写
├── steam_utils.py           # Steam 注册表操作、进程管理、游戏扫描
├── theme.py                 # 全局 QSS 样式表
├── icon.png                 # 应用图标
├── Game Management.spec     # PyInstaller 打包配置
├── clear_hidden.py          # 辅助脚本：清空隐藏游戏列表
├── test_config.py           # 辅助脚本：检查配置文件内容
├── test_scan.py             # 辅助脚本：测试扫描功能
└── ui/
    ├── __init__.py
    ├── main_window.py       # 主窗口（游戏库 + 抽屉式账号管理）
    ├── account_tab.py       # 账号管理组件
    └── game_tab.py          # 游戏库组件（卡片网格 + 搜索 + 右键菜单）
```

## 核心流程

### 账号切换

```
结束 Steam 进程 → 写入注册表 AutoLoginUser → 记录到 config.json → 离线启动 Steam
```

### 启动游戏

```
判断游戏类型（Steam / 手动）
  ├─ 手动 → 直接 os.startfile(exe_path)
  └─ Steam → 检查绑定账号 → 必要时切换 → 启动 Steam 离线模式 → steam://rungameid/<AppID>
```

### 游戏扫描

```
查找 Steam 安装目录 → 解析 libraryfolders.vdf → 遍历 appmanifest_*.acf → 
提取 AppID 和游戏名 → 去重过滤 → 写入 game_cache 缓存
```

## 数据模型

所有数据存储在 `data/config.json`：

```json
{
  "accounts": [
    {"name": "账号A", "password": "123456"}
  ],
  "active_account": "账号A",
  "game_bindings": {
    "730": "账号A"
  },
  "manual_games": {
    "manual_a1b2c3d4": {"name": "非Steam游戏", "exe_path": "D:\\Games\\game.exe"}
  },
  "hidden_games": [],
  "game_aliases": {
    "730": "CS2"
  },
  "game_cache": [
    {"appid": "730", "name": "Counter-Strike 2"}
  ]
}
```

| 字段 | 说明 |
|------|------|
| `accounts` | Steam 账号列表（name + password） |
| `active_account` | 当前激活的账号名 |
| `game_bindings` | AppID → 账号名的绑定映射 |
| `manual_games` | 手动添加的非 Steam 游戏，虚拟 AppID 格式为 `manual_` + 哈希 |
| `hidden_games` | 已隐藏的 AppID 列表 |
| `game_aliases` | 用户自定义的游戏别名，优先级高于原始名称 |
| `game_cache` | 上次扫描结果的缓存，用于快速启动显示 |

## 异常处理

| 场景 | 处理方式 |
|------|---------|
| Steam 未安装 | 扫描返回空列表，游戏库显示为空 |
| Steam 进程无法结束 | taskkill 静默失败，继续后续步骤 |
| 注册表项不存在 | 读取返回空字符串 |
| 游戏未绑定账号 | 弹出提示框引导用户右键绑定 |
| 手动游戏 exe 不存在 | 弹出"未找到游戏程序文件"提示 |
| JSON 配置文件损坏 | 自动备份为 `.json.bak`，返回默认空结构 |

## 许可

MIT License
