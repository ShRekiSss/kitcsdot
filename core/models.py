"""Модели данных матчей и статистики."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional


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
        return PlayerStats(**{k: v for k, v in d.items() if k != "kda"})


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
        return Match(
            id=d.get("id", ""),
            game=d.get("game", ""),
            date=d.get("date", ""),
            duration_sec=d.get("duration_sec", 0),
            map_or_hero=d.get("map_or_hero", ""),
            mode=d.get("mode", ""),
            teams=d.get("teams", []),
            winner=d.get("winner", ""),
            score=d.get("score", ""),
            source=d.get("source", ""),
            players=[PlayerStats.from_dict(p) for p in d.get("players", [])],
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
