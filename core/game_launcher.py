"""Запуск игр через Steam."""
from __future__ import annotations

import os
import subprocess


def launch_game(steam_path: str, app_id: int, extra_args: str = "") -> bool:
    if not os.path.exists(steam_path):
        return False
    cmd = f'"{steam_path}" -applaunch {app_id}'
    if extra_args:
        cmd += f" {extra_args}"
    subprocess.Popen(cmd, shell=True)
    return True


def cs2_cfg_dir(steam_path: str) -> str:
    """Путь к папке cfg CS2, если Steam установлен стандартно."""
    steamapps = os.path.join(os.path.dirname(steam_path), "steamapps", "common")
    candidates = [
        os.path.join(steamapps, "Counter-Strike Global Offensive", "game", "csgo", "cfg"),
        os.path.join(steamapps, "Counter-Strike Global Offensive", "csgo", "cfg"),
        os.path.join(steamapps, "Counter-Strike 2", "csgo", "cfg"),
    ]
    for path in candidates:
        if os.path.isdir(path):
            return path
    return candidates[0]
