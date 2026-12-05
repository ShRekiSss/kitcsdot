"""Загрузка и сохранение настроек лаучера."""
from __future__ import annotations

import copy
import json
import os
from typing import Any, Dict

from .io_utils import atomic_write_json, backup_broken
from .paths import user_data_dir

CONFIG_PATH = os.path.join(user_data_dir(), "config.json")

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
        "show_contest_modules": False,
    },
    "first_run_browser_opened": False,
}


def default_config() -> dict:
    """Свежая копия умолчаний (изменения не протекают в DEFAULT_CONFIG)."""
    return copy.deepcopy(DEFAULT_CONFIG)


def _merge(base: dict, override: dict) -> dict:
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


def _as_int(value: Any, fallback: int, low: int, high: int) -> int:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(low, min(high, number))


def normalize_config(cfg: dict) -> dict:
    """Приводит загруженные настройки к безопасным значениям."""
    out = default_config()
    merged = _merge(out, cfg)

    for key in ("steam_path", "steam_api_key", "my_steam_id"):
        merged[key] = str(merged.get(key) or "")
    for key in ("dota_app_id", "cs2_app_id"):
        merged[key] = _as_int(merged.get(key), DEFAULT_CONFIG[key], 1, 10_000_000)

    gsi = merged.get("gsi") if isinstance(merged.get("gsi"), dict) else {}
    port = _as_int(gsi.get("port"), 33000, 1, 65535)
    path = str(gsi.get("path") or "/cs2").strip()
    merged["gsi"] = {
        "port": port,
        "path": path if path.startswith("/") else "/" + path,
        "autostart": bool(gsi.get("autostart", True)),
    }

    opendota = merged.get("opendota") if isinstance(merged.get("opendota"), dict) else {}
    merged["opendota"] = {
        "matches_limit": _as_int(opendota.get("matches_limit"), 20, 1, 500),
        "auto_fetch_on_launch": bool(opendota.get("auto_fetch_on_launch", False)),
    }

    ui = merged.get("ui") if isinstance(merged.get("ui"), dict) else {}
    merged["ui"] = {
        "refresh_seconds": _as_int(ui.get("refresh_seconds"), 30, 5, 3600),
        "theme": str(ui.get("theme") or "dark"),
        "show_contest_modules": bool(ui.get("show_contest_modules", False)),
    }

    teams = merged.get("teams")
    if not isinstance(teams, list):
        teams = DEFAULT_CONFIG["teams"]
    clean_teams = []
    for team in teams:
        if not isinstance(team, dict):
            continue
        players = team.get("players")
        clean_teams.append({
            "name": str(team.get("name") or ""),
            "players": [str(p).strip() for p in players if str(p).strip()] if isinstance(players, list) else [],
        })
    merged["teams"] = clean_teams
    merged["first_run_browser_opened"] = bool(merged.get("first_run_browser_opened"))
    return merged


def load_config(path: str = CONFIG_PATH) -> dict:
    if not os.path.exists(path):
        fresh = default_config()
        save_config(fresh, path)
        return fresh
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("config is not an object")
        return normalize_config(data)
    except (json.JSONDecodeError, OSError, ValueError, TypeError):
        backup_broken(path)
        return default_config()


def save_config(cfg: dict, path: str = CONFIG_PATH) -> None:
    atomic_write_json(path, normalize_config(cfg))
