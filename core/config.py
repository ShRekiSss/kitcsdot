"""Загрузка и сохранение настроек лаучера."""
from __future__ import annotations

import json
import os
from typing import Any, Dict

CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.json")

DEFAULT_CONFIG: Dict[str, Any] = {
    "steam_path": r"C:\Program Files (x86)\Steam\steam.exe",
    "steam_api_key": "",
    "my_steam_id": "",
    "dota_app_id": 570,
    "cs2_app_id": 730,
    "teams": [
        {"name": "Команда A", "players": []},
        {"name": "Команда B", "players": []},
    ],
    "gsi": {
        "port": 33000,
        "path": "/cs2",
        "autostart": True,
    },
    "opendota": {
        "matches_limit": 20,
        "auto_fetch_on_launch": False,
    },
    "ui": {
        "refresh_seconds": 30,
        "theme": "dark",
    },
    "first_run_browser_opened": False,
}


def _merge(base: dict, override: dict) -> dict:
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def load_config(path: str = CONFIG_PATH) -> dict:
    if not os.path.exists(path):
        save_config(DEFAULT_CONFIG, path)
        return dict(DEFAULT_CONFIG)
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return _merge(DEFAULT_CONFIG, data)
    except (json.JSONDecodeError, OSError):
        return dict(DEFAULT_CONFIG)


def save_config(cfg: dict, path: str = CONFIG_PATH) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
