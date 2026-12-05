"""Преобразование GSI-пакетов CS2 в законченные матчи."""
from __future__ import annotations

import time
from datetime import datetime
from typing import Callable, Dict

from .models import Match, PlayerStats


def _safe_int(value, default: int = 0) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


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

    @staticmethod
    def _new_map(name: str = "", mode: str = "") -> dict:
        return {
            "map": name, "mode": mode, "round": 0,
            "ct": 0, "t": 0, "players": {},
        }

    def reset(self) -> None:
        """Сбросить состояние (смена Steam ID / перезапуск GSI-сервера)."""
        self.current = None
        self.info = {}
        if self.on_players:
            self.on_players({})

    def handle(self, payload: dict) -> None:
        if not isinstance(payload, dict):
            return
        gmap = payload.get("map") or {}
        if not isinstance(gmap, dict):
            gmap = {}
        phase = str(gmap.get("phase") or "")
        name = str(gmap.get("name") or "")
        mode = str(gmap.get("mode") or "")

        if phase == "gameover":
            if self.current:
                self._notify("gameover")
                match = self._build()
                self.current = None
                if match:
                    self.on_match(match)
            return

        # CS2 может прислать новую карту без gameover: начинаем её с нуля,
        # иначе прошлый счёт и старые игроки «протекают» в новый матч.
        if not self.current or (name and self.current.get("map") and name != self.current["map"]):
            self.current = self._new_map(name, mode)

        cur = self.current
        cur["map"] = name or cur["map"]
        cur["mode"] = mode or cur["mode"]
        cur["round"] = max(cur["round"], _safe_int(gmap.get("round")))
        ct_score = (gmap.get("team_ct") or {}).get("score")
        t_score = (gmap.get("team_t") or {}).get("score")
        if ct_score is not None:
            cur["ct"] = max(0, _safe_int(ct_score))
        if t_score is not None:
            cur["t"] = max(0, _safe_int(t_score))
        self._collect(payload, cur)
        self._notify(phase)

    def _notify(self, phase: str) -> None:
        cur = self.current or {}
        round_no = max(1, _safe_int(cur.get("round")))
        players = []
        for sid, data in (cur.get("players") or {}).items():
            damage = _safe_int(data.get("damage"))
            players.append({
                "steam_id": sid,
                "name": data.get("name", ""),
                "team": self.team_map.get(sid, ""),
                "side": data.get("side", ""),
                "me": sid == self.my_steam_id,
                "kills": _safe_int(data.get("kills")),
                "deaths": _safe_int(data.get("deaths")),
                "assists": _safe_int(data.get("assists")),
                "damage": damage,
                "adr": round(damage / round_no, 1),
                "weapon": data.get("weapon", ""),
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
        allplayers = payload.get("allplayers") or {}
        if isinstance(allplayers, dict):
            for sid, data in allplayers.items():
                stats = (data or {}).get("match_stats") or {}
                entry = players.setdefault(str(sid), {"name": (data or {}).get("name", "")})
                if (data or {}).get("team"):
                    entry["side"] = data["team"]
                entry.update({
                    "kills": _safe_int(stats.get("kills")),
                    "deaths": _safe_int(stats.get("deaths")),
                    "assists": _safe_int(stats.get("assists")),
                    "damage": _safe_int(stats.get("damage")),
                    "score": _safe_int(stats.get("score")),
                })
        local = payload.get("player") or {}
        sid = str(local.get("steamid") or "")
        if sid:
            stats = local.get("match_stats") or {}
            entry = players.setdefault(sid, {"name": local.get("name", "")})
            if local.get("team"):
                entry["side"] = local["team"]
            entry.update({
                "kills": _safe_int(stats.get("kills")),
                "deaths": _safe_int(stats.get("deaths")),
                "assists": _safe_int(stats.get("assists")),
                "damage": _safe_int(stats.get("damage")),
                "score": _safe_int(stats.get("score")),
            })
            weapons = local.get("weapons") or {}
            usable = [w for w in weapons.values() if isinstance(w, dict)] if isinstance(weapons, dict) else []
            best = max(usable, key=lambda w: _safe_int(w.get("kills")), default={})
            if best.get("name"):
                entry["weapon"] = str(best["name"])

    def _build(self) -> Match | None:
        cur = self.current
        if not cur or not cur.get("players"):
            return None
        ct, t = _safe_int(cur["ct"]), _safe_int(cur["t"])
        winner = "CT" if ct > t else ("T" if t > ct else "Ничья")
        round_no = max(1, _safe_int(cur["round"]))
        teams = []
        models = []
        for sid, data in cur["players"].items():
            team = self.team_map.get(sid, "")
            if team and team not in teams:
                teams.append(team)
            damage = _safe_int(data.get("damage"))
            models.append(PlayerStats(
                steam_id=sid,
                name=str(data.get("name") or ""),
                team=team,
                kills=_safe_int(data.get("kills")),
                deaths=_safe_int(data.get("deaths")),
                assists=_safe_int(data.get("assists")),
                score=_safe_int(data.get("score")),
                damage=damage,
                adr=round(damage / round_no, 1),
                weapon=str(data.get("weapon") or ""),
                won=(data.get("side") == winner and winner in ("CT", "T")),
            ))
        stamp = datetime.now()
        return Match(
            id=f"cs2_{cur['map']}_{stamp.strftime('%Y%m%d%H%M%S%f')}",
            game="cs2",
            date=stamp.strftime("%Y-%m-%d %H:%M"),
            duration_sec=round_no * 115,
            map_or_hero=cur["map"],
            mode=cur["mode"],
            teams=teams,
            winner=winner,
            score=f"{ct}:{t}",
            players=models,
            source="gsi",
        )
