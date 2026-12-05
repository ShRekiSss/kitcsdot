"""Steam Web API: профили и пожизненная статистика CS2 (нужен ключ)."""
from __future__ import annotations

import time
from typing import Dict, List

from .http_client import get_json
from .models import PlayerStats

BASE = "https://api.steampowered.com"
_NAMES_TTL = 30 * 60
_STATS_TTL = 10 * 60
_names_cache: Dict[str, tuple] = {}
_stats_cache: Dict[str, tuple] = {}


def _valid_ids(steam_ids: List[str]) -> List[str]:
    result = []
    for value in steam_ids:
        text = str(value).strip()
        if text.isdigit() and text not in result:
            result.append(text)
    return result


def get_player_names(api_key: str, steam_ids: List[str], force: bool = False) -> Dict[str, str]:
    """Имена игроков. Кэш на 30 минут, запросы по 100 ID (лимит Steam API)."""
    ids = _valid_ids(steam_ids)
    if not api_key or not ids:
        return {}
    cached = _names_cache.get(api_key)
    now = time.time()
    if not force and cached and now - cached[0] < _NAMES_TTL:
        return {sid: cached[1].get(sid, "") for sid in ids}

    names: Dict[str, str] = {}
    try:
        for start in range(0, len(ids), 100):
            chunk = ids[start:start + 100]
            data = get_json(
                f"{BASE}/ISteamUser/GetPlayerSummaries/v2/",
                {"key": api_key, "steamids": ",".join(chunk)},
            )
            for player in data.get("response", {}).get("players", []):
                sid = str(player.get("steamid") or "")
                if sid:
                    names[sid] = player.get("personaname", "")
    except Exception:
        # Имена — необязательные данные: матчи должны загружаться и без них.
        return names or (cached[1] if cached else {})

    for sid, name in names.items():
        existing = cached[1] if cached else {}
        existing[sid] = name
        _names_cache[api_key] = (now, existing)
    return {sid: names.get(sid, "") for sid in ids}


def fetch_cs2_lifetime(api_key: str, steam64: str, app_id: int = 730,
                       force: bool = False) -> PlayerStats:
    """Пожизненная статистика CS2: kills/deaths/damage/любимое оружие/HS%."""
    stats = PlayerStats(steam_id=str(steam64))
    ids = _valid_ids([steam64])
    if not api_key or not ids:
        return stats

    key = f"{api_key}:{ids[0]}:{app_id}"
    cached = _stats_cache.get(key)
    now = time.time()
    if not force and cached and now - cached[0] < _STATS_TTL:
        return cached[1]

    # Ошибки API намеренно пробрасываются в UI: нули выглядели бы как «statistics есть».
    data = get_json(
        f"{BASE}/ISteamUserStats/GetUserStatsForGame/v2/",
        {"key": api_key, "appid": app_id, "steamid": ids[0]},
    )

    values = {
        str(s.get("name")): s.get("value", 0)
        for s in data.get("playerstats", {}).get("stats", [])
        if isinstance(s, dict)
    }
    stats.kills = _safe_int(values.get("total_kills"))
    stats.deaths = _safe_int(values.get("total_deaths"))
    stats.damage = _safe_int(values.get("total_damage_done"))

    kills_hs = _safe_int(values.get("total_kills_headshot"))
    if stats.kills:
        stats.hs_percent = round(100 * kills_hs / stats.kills, 1)

    weapon_kills = {
        name: _safe_int(value)
        for name, value in values.items()
        if name.startswith("total_kills_")
        and name not in ("total_kills_headshot", "total_kills")
    }
    if weapon_kills:
        weapon = max(weapon_kills, key=weapon_kills.get)
        stats.weapon = weapon.replace("total_kills_", "").replace("_", " ").title()

    _stats_cache[key] = (now, stats)
    return stats


def clear_cache() -> None:
    _names_cache.clear()
    _stats_cache.clear()


def _safe_int(value) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0
