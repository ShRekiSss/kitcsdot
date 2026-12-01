"""Steam Web API: профили и пожизненная статистика CS2 (нужен ключ)."""
from __future__ import annotations

from typing import Dict, List

from .http_client import get_json
from .models import PlayerStats

BASE = "https://api.steampowered.com"


def get_player_names(api_key: str, steam_ids: List[str]) -> Dict[str, str]:
    if not api_key or not steam_ids:
        return {}
    try:
        data = get_json(
            f"{BASE}/ISteamUser/GetPlayerSummaries/v2/",
            {"key": api_key, "steamids": ",".join(str(s) for s in steam_ids)},
        )
        return {
            str(p["steamid"]): p.get("personaname", "")
            for p in data.get("response", {}).get("players", [])
        }
    except Exception:
        return {}


def fetch_cs2_lifetime(api_key: str, steam64: str, app_id: int = 730) -> PlayerStats:
    """Пожизненная статистика CS2: kills/deaths/damage/любимое оружие/HS%."""
    stats = PlayerStats(steam_id=str(steam64))
    if not api_key or not steam64:
        return stats
    try:
        data = get_json(
            f"{BASE}/ISteamUserStats/GetUserStatsForGame/v2/",
            {"key": api_key, "appid": app_id, "steamid": str(steam64)},
        )
    except Exception:
        return stats

    values = {
        str(s.get("name")): s.get("value", 0)
        for s in data.get("playerstats", {}).get("stats", [])
    }
    stats.kills = int(values.get("total_kills", 0) or 0)
    stats.deaths = int(values.get("total_deaths", 0) or 0)
    stats.damage = int(values.get("total_damage_done", 0) or 0)

    kills_hs = int(values.get("total_kills_headshot", 0) or 0)
    if stats.kills:
        stats.hs_percent = round(100 * kills_hs / stats.kills, 1)

    weapon_kills = {
        name: int(value or 0)
        for name, value in values.items()
        if name.startswith("total_kills_") and name != "total_kills_headshot" and str(value).isdigit()
    }
    if weapon_kills:
        weapon = max(weapon_kills, key=weapon_kills.get)
        stats.weapon = weapon.replace("total_kills_", "").replace("_", " ").title()

    return stats
