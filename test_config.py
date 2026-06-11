"""检查配置文件"""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

CONFIG_FILE = config.CONFIG_FILE
print(f"配置文件: {CONFIG_FILE}")
if CONFIG_FILE.exists():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"隐藏游戏数: {len(data.get('hidden_games', []))}")
    print(f"隐藏游戏: {data.get('hidden_games', [])}")
    print(f"手动游戏: {list(data.get('manual_games', {}).keys())}")
    print(f"缓存游戏数: {len(data.get('game_cache', []))}")
else:
    print("配置文件不存在")
