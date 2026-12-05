"""Модели данных матчей и статистики."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict, fields
from typing import Any, Dict, List


def _as_int(value: Any, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return default


def _as_str(value: Any) -> str:
    return "" if value is None else str(value)


@dataclass
class PlayerStats:
    steam_id: str = ""
    name: str = ""
    team: str = ""
    kills: int = 0
    deaths: int = 0
    assists: int = 0
    score: int = 0
    damage: int = 0          # урон по героям (Dota) / по игрокам (CS2)
    gpm: int = 0             # Dota
    xpm: int = 0             # Dota
    adr: float = 0.0         # CS2: средний урон за раунд
    hs_percent: float = 0.0  # CS2
    hero: str = ""           # Dota
    weapon: str = ""         # CS2: любимое оружие
    won: bool = False

    @property
    def kda(self) -> float:
        return round((self.kills + self.assists) / max(1, self.deaths), 2)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["kda"] = self.kda
        return d

    @staticmethod
    def from_dict(d: dict) -> "PlayerStats":
        known = {f.name for f in fields(PlayerStats)}
        raw = {k: v for k, v in d.items() if k in known and k != "kda"}
        ints = ("kills", "deaths", "assists", "score", "damage", "gpm", "xpm")
        floats = ("adr", "hs_percent")
        strings = ("steam_id", "name", "team", "hero", "weapon")
        for key in ints:
            raw[key] = _as_int(raw.get(key))
        for key in floats:
            raw[key] = _as_float(raw.get(key))
        for key in strings:
            raw[key] = _as_str(raw.get(key))
        raw["won"] = bool(raw.get("won"))
        return PlayerStats(**raw)


@dataclass
class Match:
    id: str = ""
    game: str = ""           # "dota" | "cs2" | "manual"
    date: str = ""
    duration_sec: int = 0
    map_or_hero: str = ""
    mode: str = ""
    teams: List[str] = field(default_factory=list)   # имена команд-участников
    winner: str = ""
    score: str = ""          # "13:7" / " Radiant win"
    players: List[PlayerStats] = field(default_factory=list)
    source: str = ""         # opendota | steam | gsi | manual

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "game": self.game,
            "date": self.date,
            "duration_sec": self.duration_sec,
            "map_or_hero": self.map_or_hero,
            "mode": self.mode,
            "teams": self.teams,
            "winner": self.winner,
            "score": self.score,
            "source": self.source,
            "players": [p.to_dict() for p in self.players],
        }

    @staticmethod
    def from_dict(d: dict) -> "Match":
        players = d.get("players") or []
        if not isinstance(players, list):
            players = []
        teams = d.get("teams") or []
        if not isinstance(teams, list):
            teams = []
        return Match(
            id=_as_str(d.get("id")),
            game=_as_str(d.get("game")),
            date=_as_str(d.get("date")),
            duration_sec=_as_int(d.get("duration_sec")),
            map_or_hero=_as_str(d.get("map_or_hero")),
            mode=_as_str(d.get("mode")),
            teams=[_as_str(t) for t in teams],
            winner=_as_str(d.get("winner")),
            score=_as_str(d.get("score")),
            source=_as_str(d.get("source")),
            players=[PlayerStats.from_dict(p) for p in players if isinstance(p, dict)],
        )


@dataclass
class TeamSummary:
    name: str
    matches: int = 0
    wins: int = 0
    losses: int = 0
    kills: int = 0
    deaths: int = 0
    assists: int = 0
    damage: int = 0

    @property
    def winrate(self) -> float:
        return round(100 * self.wins / max(1, self.matches), 1)

    @property
    def kd(self) -> float:
        return round((self.kills + self.assists) / max(1, self.deaths), 2)
