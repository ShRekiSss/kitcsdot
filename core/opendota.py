"""Получение статистики Dota 2 через OpenDota API (бесплатно, без ключа)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List

from .http_client import get_json, steam32_to_steam64
from .models import Match, PlayerStats

API = "https://api.opendota.com/api"
_hero_names_cache: Dict[int, str] = {}


def hero_names() -> Dict[int, str]:
    """Кэш имён героев (localized_name по id)."""
    global _hero_names_cache
    if not _hero_names_cache:
        try:
            heroes = get_json(f"{API}/heroes", timeout=10)
            _hero_names_cache = {
                int(h["id"]): h.get("localized_name") or h.get("name", "")
                for h in heroes
            }
        except Exception:
            _hero_names_cache = {}
    return _hero_names_cache


def fetch_player_matches(steam32_id: str, limit: int = 20) -> list:
    """Последние матчи игрока (краткая сводка)."""
    return get_json(f"{API}/players/{steam32_id}/matches", {"limit": limit})


def fetch_match_details(match_id: int | str) -> dict:
    return get_json(f"{API}/matches/{match_id}")


def build_dota_match(details: dict, team_map: Dict[str, str]) -> Match:
    """Преобразует подробности матча OpenDota в нашу модель."""
    heroes = hero_names()
    radiant_win = bool(details.get("radiant_win"))
    duration = int(details.get("duration") or 0)
    start = int(details.get("start_time") or 0)
    date = datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%d %H:%M") if start else ""

    players: List[PlayerStats] = []
    teams: List[str] = []
    for p in details.get("players", []):
        account_id = p.get("account_id")
        steam64 = steam32_to_steam64(account_id) if account_id is not None else ""
        team = team_map.get(steam64, "")
        if team and team not in teams:
            teams.append(team)
        hero_id = int(p.get("hero_id") or 0)
        is_radiant = int(p.get("player_slot", 0)) < 128
        players.append(
            PlayerStats(
                steam_id=steam64,
                name=p.get("personaname") or f"Player {account_id}" if account_id else "Аноним",
                team=team,
                kills=int(p.get("kills") or 0),
                deaths=int(p.get("deaths") or 0),
                assists=int(p.get("assists") or 0),
                damage=int(p.get("hero_damage") or 0),
                gpm=int(p.get("gold_per_min") or 0),
                xpm=int(p.get("xp_per_min") or 0),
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
        score="",
        players=players,
        source="opendota",
    )


def fetch_recent(steam64_id: str, team_map: Dict[str, str], limit: int = 20) -> List[Match]:
    """Подтягивает последние матчи игрока с полной статистикой."""
    from .http_client import steam64_to_steam32

    steam32 = steam64_to_steam32(steam64_id)
    if not steam32:
        return []
    summary = fetch_player_matches(steam32, limit)
    result: List[Match] = []
    for item in summary:
        try:
            details = fetch_match_details(item["match_id"])
            result.append(build_dota_match(details, team_map))
        except Exception:
            continue
    return result
