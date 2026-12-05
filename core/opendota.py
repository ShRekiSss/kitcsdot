"""Получение статистики Dota 2 через OpenDota API (бесплатно, без ключа)."""
from __future__ import annotations

import threading
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Callable, Dict, Iterable, List, Optional, Set

from .http_client import get_json, steam32_to_steam64
from .models import Match, PlayerStats

API = "https://api.opendota.com/api"
_HERO_NAMES_FALLBACK: Dict[int, str] = {
    1: "Anti-Mage", 2: "Axe", 3: "Bane", 4: "Bloodseeker", 5: "Crystal Maiden",
    6: "Drow Ranger", 7: "Earthshaker", 8: "Juggernaut", 9: "Mirana", 10: "Morphling",
    11: "Shadow Fiend", 12: "Phantom Lancer", 13: "Riki", 14: "Slardar", 15: "Tidehunter",
    16: "Witch Doctor", 17: "Lina", 18: "Lifestealer",
    19: "Razor", 20: "Sand King", 21: "Windranger", 22: "Venomancer",
    23: "Faceless Void", 24: "Wraith King", 25: "Necrophos", 26: "Queen of Pain",
    27: "Terrorblade", 28: "Phantom Assassin", 29: "Puck", 30: "Zeus",
}

_hero_names_cache: Dict[int, str] = {}
_details_cache: "OrderedDict[str, dict]" = OrderedDict()
_cache_lock = threading.Lock()
_CACHE_LIMIT = 300


def hero_names() -> Dict[int, str]:
    """Кэш имён героев (localized_name по id). Если API недоступен — встроенный мини-словарь."""
    global _hero_names_cache
    if _hero_names_cache:
        return _hero_names_cache
    try:
        heroes = get_json(f"{API}/heroes", timeout=10)
        names = {
            int(h["id"]): h.get("localized_name") or h.get("name", "")
            for h in heroes if isinstance(h, dict) and h.get("id") is not None
        }
        _hero_names_cache = names or dict(_HERO_NAMES_FALLBACK)
    except Exception:
        _hero_names_cache = dict(_HERO_NAMES_FALLBACK)
    return _hero_names_cache


def fetch_player_matches(steam32_id: str, limit: int = 20) -> list:
    """Последние матчи игрока (краткая сводка)."""
    data = get_json(f"{API}/players/{steam32_id}/matches", {"limit": limit})
    return data if isinstance(data, list) else []


def fetch_match_details(match_id: int | str) -> dict:
    """Детали матча с небольшим кэшем: повторные обновления не бьют API зря."""
    key = str(match_id)
    with _cache_lock:
        cached = _details_cache.get(key)
        if cached is not None:
            _details_cache.move_to_end(key)
            return cached
    data = get_json(f"{API}/matches/{key}")
    if not isinstance(data, dict):
        return {}
    with _cache_lock:
        _details_cache[key] = data
        _details_cache.move_to_end(key)
        while len(_details_cache) > _CACHE_LIMIT:
            _details_cache.popitem(last=False)
    return data


def clear_cache() -> None:
    """Сброс кэша (например, при смене Steam ID)."""
    global _hero_names_cache
    with _cache_lock:
        _details_cache.clear()
    _hero_names_cache = {}


def build_dota_match(details: dict, team_map: Dict[str, str]) -> Match:
    """Преобразует подробности матча OpenDota в нашу модель."""
    heroes = hero_names()
    radiant_win = bool(details.get("radiant_win"))
    duration = _safe_int(details.get("duration"))
    start = _safe_int(details.get("start_time"))
    date = datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%d %H:%M") if start else ""

    radiant_score = details.get("radiant_score")
    dire_score = details.get("dire_score")
    score = ""
    if radiant_score is not None and dire_score is not None:
        score = f"{radiant_score}:{dire_score}"

    players: List[PlayerStats] = []
    teams: List[str] = []
    for p in details.get("players") or []:
        if not isinstance(p, dict):
            continue
        account_id = p.get("account_id")
        steam64 = steam32_to_steam64(account_id) if account_id is not None else ""
        team = team_map.get(steam64, "")
        if team and team not in teams:
            teams.append(team)
        hero_id = _safe_int(p.get("hero_id"))
        is_radiant = _safe_int(p.get("player_slot")) < 128
        name = p.get("personaname")
        if not name:
            name = f"Player {account_id}" if account_id else "Аноним"
        players.append(
            PlayerStats(
                steam_id=steam64,
                name=str(name),
                team=team,
                kills=_safe_int(p.get("kills")),
                deaths=_safe_int(p.get("deaths")),
                assists=_safe_int(p.get("assists")),
                damage=_safe_int(p.get("hero_damage")),
                gpm=_safe_int(p.get("gold_per_min")),
                xpm=_safe_int(p.get("xp_per_min")),
                hero=heroes.get(hero_id, str(hero_id)),
                won=is_radiant == radiant_win,
            )
        )

    return Match(
        id=f"dota_{details.get('match_id')}",
        game="dota",
        date=date,
        duration_sec=duration,
        map_or_hero="",
        mode=details.get("game_mode_name") or str(details.get("game_mode", "")),
        teams=teams,
        winner="Radiant" if radiant_win else "Dire",
        score=score,
        players=players,
        source="opendota",
    )


def _safe_int(value) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _load_details(match_id) -> dict:
    try:
        return fetch_match_details(match_id)
    except Exception:
        return {}


def fetch_recent(steam64_id: str, team_map: Dict[str, str], limit: int = 20,
                 known_ids: Optional[Iterable[str]] = None, workers: int = 4,
                 on_progress: Optional[Callable[[int, int], None]] = None) -> List[Match]:
    """Подтягивает последние матчи с полной статистикой.

    Детали матчей грузятся параллельно (по умолчанию 4 потока) — при 20 матчах
    это в разы быстрее последовательных запросов. ``known_ids`` позволяет
    пропустить уже сохранённые матчи, ``on_progress(done, total)`` — обновить UI.
    """
    from .http_client import steam64_to_steam32

    account_id = steam64_to_steam32(steam64_id)
    if not account_id:
        return []
    summary = fetch_player_matches(account_id, limit)

    known: Set[str] = set()
    for value in known_ids or []:
        text = str(value)
        known.add(text)
        if not text.startswith("dota_"):
            known.add(f"dota_{text}")

    items = [
        m for m in summary
        if isinstance(m, dict)
        and m.get("match_id") is not None
        and f"dota_{m['match_id']}" not in known
    ]
    if not items:
        return []

    result: List[Match] = []
    total = len(items)
    with ThreadPoolExecutor(max_workers=max(1, min(workers, total))) as pool:
        futures = [pool.submit(_load_details, item["match_id"]) for item in items]
        for index, future in enumerate(futures, 1):
            details = future.result()
            if details:
                result.append(build_dota_match(details, team_map))
            if on_progress:
                on_progress(index, total)
    return result
