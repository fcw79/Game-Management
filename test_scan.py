"""扫描功能调试脚本"""
import os
import steam_utils

print("=== Steam 路径 ===")
steam_path = steam_utils.find_steam_path()
print(f"Steam路径: {steam_path}")

if steam_path:
    lib_vdf = os.path.join(steam_path, "steamapps", "libraryfolders.vdf")
    print(f"libraryfolders.vdf: {lib_vdf}")
    print(f"  存在: {os.path.isfile(lib_vdf)}")
    if os.path.isfile(lib_vdf):
        with open(lib_vdf, "r", encoding="utf-8") as f:
            content = f.read()
        print(f"  内容长度: {len(content)}")
        import re
        paths = re.findall(r'"path"\s+"([^"]+)"', content)
        print(f"  找到路径数: {len(paths)}")
        for p in paths:
            print(f"    - {p}")

    steamapps = os.path.join(steam_path, "steamapps")
    print(f"\n主steamapps目录: {steamapps}")
    if os.path.isdir(steamapps):
        files = [f for f in os.listdir(steamapps) if f.startswith("appmanifest_") and f.endswith(".acf")]
        print(f"  manifest文件数: {len(files)}")
        for f in files[:5]:
            print(f"    - {f}")

print("\n=== 扫描结果 ===")
games = steam_utils.scan_games()
print(f"游戏总数: {len(games)}")
for g in games[:10]:
    print(f"  [{g['appid']}] {g['name']}")
