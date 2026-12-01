"""Агрегация статистики по командам и личным встречам."""
from __future__ import annotations

from typing import Dict, List, Optional

from .models import Match, TeamSummary


def team_summaries(matches: List[Match], game: Optional[str] = None) -> Dict[str, TeamSummary]:
    result: Dict[str, TeamSummary] = {}
    for match in matches:
        if game and match.game != game:
            continue
        if len(match.teams) < 2:
            continue
        for team in match.teams:
            summary = result.setdefault(team, TeamSummary(team))
            summary.matches += 1
            won = match.winner == team
            summary.wins += int(won)
            summary.losses += int(not won)
            for player in match.players:
                if player.team == team:
                    summary.kills += player.kills
                    summary.deaths += player.deaths
                    summary.assists += player.assists
                    summary.damage += player.damage
    return result


def head_to_head(matches: List[Match], team_a: str, team_b: str) -> dict:
    """Статистика личных встреч двух команд."""
    wins = {team_a: 0, team_b: 0}
    games = []
    for match in matches:
        if team_a in match.teams and team_b in match.teams:
            if match.winner in wins:
                wins[match.winner] += 1
            games.append(match)
    return {
        "team_a": team_a,
        "team_b": team_b,
        "wins": wins,
        "total": len(games),
        "matches": sorted(games, key=lambda m: m.date, reverse=True),
    }


def format_duration(seconds: int) -> str:
    seconds = int(seconds or 0)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"
