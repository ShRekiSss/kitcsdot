"""Преобразование GSI-пакетов CS2 в законченные матчи."""
from __future__ import annotations

from datetime import datetime
from typing import Callable, Dict

from .models import Match, PlayerStats


class GSITracker:
    """Копит статистику по текущей карте и отдаёт матч на финише."""

    def __init__(self, team_map: Dict[str, str], on_match: Callable[[Match], None],
                 on_players: Callable[[dict], None] | None = None, my_steam_id: str = ""):
        self.team_map = team_map
        self.on_match = on_match
        self.on_players = on_players
        self.my_steam_id = str(my_steam_id)
        self.current: dict | None = None
        self.info: dict = {}

    def handle(self, payload: dict) -> None:
        gmap = payload.get("map") or {}
        phase = gmap.get("phase", "")
        if phase == "gameover":
            if self.current:
                self._notify("gameover")
                match = self._build()
                self.current = None
                if match:
                    self.on_match(match)
            return

        if not self.current:
            self.current = {
                "map": gmap.get("name", ""),
                "mode": gmap.get("mode", ""),
                "round": 0,
                "ct": 0,
                "t": 0,
                "players": {},
            }
        cur = self.current
        cur["map"] = gmap.get("name") or cur["map"]
        cur["mode"] = gmap.get("mode") or cur["mode"]
        cur["round"] = max(cur["round"], int(gmap.get("round") or 0))
        cur["ct"] = int((gmap.get("team_ct") or {}).get("score") or cur["ct"])
        cur["t"] = int((gmap.get("team_t") or {}).get("score") or cur["t"])
        self._collect(payload, cur)
        self._notify(phase)

    def _notify(self, phase: str) -> None:
        cur = self.current or {}
        players = []
        for sid, data in (cur.get("players") or {}).items():
            players.append({
                "steam_id": sid,
                "name": data.get("name", ""),
                "team": self.team_map.get(sid, ""),
                "side": data.get("side", ""),
                "me": sid == self.my_steam_id,
                "kills": data.get("kills", 0),
                "deaths": data.get("deaths", 0),
                "assists": data.get("assists", 0),
                "damage": data.get("damage", 0),
            })
        self.info = {
            "map": cur.get("map", ""),
            "mode": cur.get("mode", ""),
            "phase": phase,
            "round": cur.get("round", 0),
            "ct": cur.get("ct", 0),
            "t": cur.get("t", 0),
            "players": players,
        }
        if self.on_players:
            self.on_players(self.info)

    def _collect(self, payload: dict, cur: dict) -> None:
        players = cur["players"]
        for sid, data in (payload.get("allplayers") or {}).items():
            stats = (data or {}).get("match_stats") or {}
            entry = players.setdefault(str(sid), {"name": (data or {}).get("name", "")})
            if (data or {}).get("team"):
                entry["side"] = data["team"]
            entry.update({
                "kills": int(stats.get("kills") or 0),
                "deaths": int(stats.get("deaths") or 0),
                "assists": int(stats.get("assists") or 0),
                "damage": int(stats.get("damage") or 0),
                "score": int(stats.get("score") or 0),
            })
        local = payload.get("player") or {}
        sid = str(local.get("steamid") or "")
        if sid:
            stats = local.get("match_stats") or {}
            entry = players.setdefault(sid, {"name": local.get("name", "")})
            if local.get("team"):
                entry["side"] = local["team"]
            entry.update({
                "kills": int(stats.get("kills") or 0),
                "deaths": int(stats.get("deaths") or 0),
                "assists": int(stats.get("assists") or 0),
                "damage": int(stats.get("damage") or 0),
                "score": int(stats.get("score") or 0),
            })
            weapons = local.get("weapons") or {}
            best = max(weapons.values(), key=lambda w: int(w.get("kills") or 0), default={})
            entry["weapon"] = str(best.get("name", ""))

    def _build(self) -> Match | None:
        cur = self.current
        if not cur or not cur.get("players"):
            return None
        winner = "CT" if cur["ct"] > cur["t"] else ("T" if cur["t"] > cur["ct"] else "Ничья")
        teams = []
        models = []
        for sid, data in cur["players"].items():
            team = self.team_map.get(sid, "")
            if team and team not in teams:
                teams.append(team)
            models.append(PlayerStats(
                steam_id=sid,
                name=data.get("name", ""),
                team=team,
                kills=data.get("kills", 0),
                deaths=data.get("deaths", 0),
                assists=data.get("assists", 0),
                score=data.get("score", 0),
                damage=data.get("damage", 0),
                adr=round(data.get("damage", 0) / max(1, cur["round"]), 1),
                weapon=data.get("weapon", ""),
                won=(data.get("side") == winner and winner in ("CT", "T")),
            ))
        return Match(
            id=f"cs2_{cur['map']}_{int(datetime.now().timestamp())}",
            game="cs2",
            date=datetime.now().strftime("%Y-%m-%d %H:%M"),
            duration_sec=cur["round"] * 115,
            map_or_hero=cur["map"],
            mode=cur["mode"],
            teams=teams,
            winner=winner,
            score=f"{cur['ct']}:{cur['t']}",
            players=models,
            source="gsi",
        )
