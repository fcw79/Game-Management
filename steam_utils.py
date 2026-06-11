"""
Game Management — Steam 交互模块
负责注册表读写、进程管理、游戏扫描、启动控制。
"""

import os
import re
import subprocess
import time
from pathlib import Path
from urllib.request import urlretrieve

import winreg

import config

# ---------- 注册表 ----------

STEAM_REG_KEY = r"Software\Valve\Steam"


def _get_hkcu_steam():
    """获取 HKCU Steam 注册表项（可写）。"""
    return winreg.OpenKey(
        winreg.HKEY_CURRENT_USER, STEAM_REG_KEY, 0, winreg.KEY_ALL_ACCESS
    )


def get_current_steam_user():
    """返回当前注册表中的 AutoLoginUser，无则返回空字符串。"""
    try:
        with _get_hkcu_steam() as key:
            value, _ = winreg.QueryValueEx(key, "AutoLoginUser")
            return value
    except (FileNotFoundError, OSError):
        return ""


def set_steam_user(name):
    """设置 AutoLoginUser 为目标账号名。"""
    try:
        with _get_hkcu_steam() as key:
            winreg.SetValueEx(key, "AutoLoginUser", 0, winreg.REG_SZ, name)
    except (FileNotFoundError, OSError):
        pass


# ---------- Steam 路径 ----------

def find_steam_path():
    """查找 Steam 安装目录。"""
    paths_to_try = [
        r"SOFTWARE\WOW6432Node\Valve\Steam",
        r"SOFTWARE\Valve\Steam",
    ]
    for path in paths_to_try:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                value, _ = winreg.QueryValueEx(key, "InstallPath")
                if os.path.isdir(value):
                    return value
        except (FileNotFoundError, OSError):
            continue

    common_paths = [
        r"C:\Program Files (x86)\Steam",
        r"C:\Program Files\Steam",
        r"D:\Steam",
    ]
    for p in common_paths:
        if os.path.isdir(p):
            return p

    return None


# ---------- 进程 ----------

def is_steam_running():
    """检查 Steam 进程是否在运行。"""
    try:
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq steam.exe"],
            capture_output=True, text=True
        )
        return "steam.exe" in result.stdout.lower()
    except Exception:
        return False


def kill_steam():
    """结束 Steam 进程。"""
    try:
        subprocess.run(["taskkill", "/F", "/IM", "steam.exe"],
                       capture_output=True, timeout=10)
        time.sleep(1)
    except Exception:
        pass


def launch_steam_offline(steam_path=None):
    """以离线模式启动 Steam。"""
    if steam_path is None:
        steam_path = find_steam_path()
    if steam_path is None:
        raise FileNotFoundError("未找到 Steam 安装路径")
    exe = os.path.join(steam_path, "steam.exe")
    subprocess.Popen([exe, "-offline", "-silent"], shell=False)


def launch_game(appid, steam_path=None):
    """通过 steam:// 协议启动指定游戏。"""
    subprocess.Popen(
        ["start", "", f"steam://rungameid/{appid}"],
        shell=True
    )


# ---------- 游戏扫描 ----------

def _parse_vdf_kv(text):
    """简易 VDF 键值对解析（不依赖 vdf 库）。"""
    result = {}
    pattern = re.compile(r'"([^"]+)"\s+"([^"]*)"')
    matches = pattern.findall(text)
    for k, v in matches:
        result[k] = v
    return result


def _parse_appmanifest(manifest_path):
    """解析 appmanifest_*.acf 文件，返回 AppID 和游戏名。"""
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            content = f.read()
        appid_match = re.search(r'"appid"\s+"(\d+)"', content)
        name_match = re.search(r'"name"\s+"([^"]*)"', content)
        if appid_match and name_match:
            return appid_match.group(1), name_match.group(1)
    except Exception:
        pass
    return None, None


def scan_games():
    """扫描所有已安装游戏，返回列表 [{appid, name, icon_path}]。"""
    steam_path = find_steam_path()
    if not steam_path:
        return []

    library_vdf = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")
    if not os.path.isfile(library_vdf):
        return []

    library_paths = [os.path.join(steam_path, "steamapps")]
    try:
        with open(library_vdf, "r", encoding="utf-8") as f:
            content = f.read()
        for match in re.finditer(r'"path"\s+"([^"]+)"', content):
            p = os.path.join(match.group(1), "steamapps")
            if os.path.isdir(p):
                library_paths.append(p)
    except Exception:
        pass

    games = []
    for lib in library_paths:
        if not os.path.isdir(lib):
            continue
        for fname in os.listdir(lib):
            if fname.startswith("appmanifest_") and fname.endswith(".acf"):
                manifest_path = os.path.join(lib, fname)
                appid, name = _parse_appmanifest(manifest_path)
                if appid and name:
                    games.append({
                        "appid": appid,
                        "name": name,
                    })

    seen = set()
    unique = []
    HIDE_NAMES = {"Steamworks Common Redistributables"}
    for g in games:
        if g["appid"] not in seen and g["name"] not in HIDE_NAMES:
            seen.add(g["appid"])
            unique.append(g)

    return unique


STEAM_CDN = "https://cdn.cloudflare.steamstatic.com/steam/apps"


def get_game_icon_path(appid):
    """获取游戏封面：Steam本地缓存 > 用户自定义封面。不再自动下载。"""
    steam_path = find_steam_path()
    if steam_path:
        icon_path = os.path.join(steam_path, "appcache", "librarycache",
                                 f"{appid}_library_600x900.jpg")
        if os.path.isfile(icon_path):
            return icon_path
        icon_path = os.path.join(steam_path, "appcache", "librarycache",
                                 f"{appid}_header.jpg")
        if os.path.isfile(icon_path):
            return icon_path

    cache_dir = config.COVERS_DIR
    for ext in (".jpg", ".jpeg", ".png", ".bmp"):
        cache_file = cache_dir / f"{appid}{ext}"
        if cache_file.is_file():
            return str(cache_file)

    return None