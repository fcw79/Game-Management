"""清空隐藏游戏列表"""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config

CONFIG_FILE = config.CONFIG_FILE
if CONFIG_FILE.exists():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    data["hidden_games"] = []
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("已清空隐藏游戏列表")
else:
    print("配置文件不存在")
