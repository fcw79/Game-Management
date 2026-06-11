"""
Game Management — 配置管理模块
管理账号列表、游戏绑定、当前激活账号，存储为 JSON 明文文件。
"""

import json
import os
import sys
from pathlib import Path

# PyInstaller 打包后 sys.executable 指向 exe 文件，数据存放在 exe 同级 data/ 目录
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent

CONFIG_DIR = BASE_DIR / "data"
CONFIG_FILE = CONFIG_DIR / "config.json"
COVERS_DIR = CONFIG_DIR / "covers"


def _load():
    """加载配置文件，不存在则返回默认结构。"""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            backup = CONFIG_FILE.with_suffix(".json.bak")
            if CONFIG_FILE.exists():
                CONFIG_FILE.rename(backup)
    return {
        "accounts": [],
        "active_account": "",
        "game_bindings": {},
        "manual_games": {},
        "hidden_games": [],
        "game_aliases": {},
    }


def _save(data):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_accounts():
    return _load()["accounts"]


def get_active_account():
    return _load()["active_account"]


def set_active_account(name):
    data = _load()
    data["active_account"] = name
    _save(data)


def add_account(name, password):
    data = _load()
    existing = [a for a in data["accounts"] if a["name"] == name]
    if existing:
        existing[0]["password"] = password
    else:
        data["accounts"].append({"name": name, "password": password})
        if not data["active_account"]:
            data["active_account"] = name
    _save(data)


def remove_account(name):
    data = _load()
    data["accounts"] = [a for a in data["accounts"] if a["name"] != name]
    data["game_bindings"] = {
        k: v for k, v in data["game_bindings"].items() if v != name
    }
    if data["active_account"] == name:
        data["active_account"] = data["accounts"][0]["name"] if data["accounts"] else ""
    _save(data)


def get_game_bindings():
    return _load()["game_bindings"]


def set_game_binding(appid, account_name):
    data = _load()
    data["game_bindings"][str(appid)] = account_name
    _save(data)


def remove_game_binding(appid):
    data = _load()
    data["game_bindings"].pop(str(appid), None)
    _save(data)


def get_account_password(name):
    accounts = _load()["accounts"]
    for a in accounts:
        if a["name"] == name:
            return a.get("password", "")
    return ""


def get_manual_games():
    """返回手动游戏字典 {appid: name}（兼容旧格式）。"""
    data = _load().get("manual_games", {})
    result = {}
    for appid, val in data.items():
        if isinstance(val, dict):
            result[appid] = val.get("name", "")
        else:
            result[appid] = val
    return result


def get_manual_game_exe(appid):
    """返回手动游戏的 exe 路径，无则返回 None。"""
    data = _load().get("manual_games", {})
    val = data.get(str(appid))
    if isinstance(val, dict):
        return val.get("exe_path")
    return None


def add_manual_game(appid, name, exe_path=None):
    data = _load()
    if "manual_games" not in data:
        data["manual_games"] = {}
    data["manual_games"][str(appid)] = {"name": name, "exe_path": exe_path or ""}
    _save(data)


def remove_manual_game(appid):
    data = _load()
    data.get("manual_games", {}).pop(str(appid), None)
    _save(data)


def get_hidden_games():
    return set(_load().get("hidden_games", []))


def hide_game(appid):
    data = _load()
    if "hidden_games" not in data:
        data["hidden_games"] = []
    if appid not in data["hidden_games"]:
        data["hidden_games"].append(appid)
    _save(data)


# === 游戏扫描缓存 ===

def get_game_cache():
    """返回缓存的游戏列表，用于快速启动显示。"""
    return _load().get("game_cache", [])


def set_game_cache(games):
    """保存扫描结果缓存。games 为 [{"appid": str, "name": str}, ...]。"""
    data = _load()
    data["game_cache"] = games
    _save(data)


def remove_game_from_cache(appid):
    """从扫描缓存中移除指定游戏。"""
    data = _load()
    cache = data.get("game_cache", [])
    data["game_cache"] = [g for g in cache if g["appid"] != appid]
    _save(data)


# === 游戏别名 ===

def get_game_aliases():
    return _load().get("game_aliases", {})


def get_game_alias(appid):
    return _load().get("game_aliases", {}).get(str(appid), "")


def set_game_alias(appid, alias):
    data = _load()
    if "game_aliases" not in data:
        data["game_aliases"] = {}
    data["game_aliases"][str(appid)] = alias.strip()
    _save(data)


def remove_game_alias(appid):
    data = _load()
    data.get("game_aliases", {}).pop(str(appid), None)
    _save(data)