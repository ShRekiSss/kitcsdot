"""Очистка и структурирование данных пилотного турнира (модуль Б)."""
from __future__ import annotations

import csv
import os
from typing import Dict, List


def read_csv(path: str) -> List[dict]:
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return [row for row in csv.DictReader(f)]


def _text(value) -> str:
    return "" if value is None else str(value).strip()


def _int(value, default: int = 0) -> int:
    try:
        return int(float(str(value).strip()))
    except (TypeError, ValueError):
        return default


def duration_seconds(value) -> int:
    """「35:10」 -> 2110, 「42」 -> 2520, « 38 » -> 2280."""
    text = _text(value)
    if not text:
        return 0
    if ":" in text:
        parts = text.split(":")
        try:
            return max(0, _int(parts[0]) * 60 + _int(parts[1]))
        except Exception:
            return 0
    return max(0, _int(text) * 60)


def clean_dataset(paths: Dict[str, str]) -> Dict:
    """Приводит CSV к единому формату и убирает дубли."""
    report: Dict[str, int] = {}

    raw_participants = read_csv(paths.get("participants", ""))
    participants, seen = [], set()
    for row in raw_participants:
        item = {
            "steam_id": _text(row.get("steam_id")),
            "nickname": _text(row.get("nickname")),
            "team": _text(row.get("team")),
            "role": _text(row.get("role")),
            "age": _int(row.get("age")),
        }
        if item["steam_id"] in seen:
            continue
        seen.add(item["steam_id"])
        participants.append(item)
    report["participants"] = len(participants)
    report["participants_duplicates"] = len(raw_participants) - len(participants)

    raw_matches = read_csv(paths.get("matches", ""))
    matches, seen = [], set()
    for row in raw_matches:
        item = {
            "match_id": _text(row.get("match_id")),
            "date": _text(row.get("date")),
            "time": _text(row.get("time")),
            "team_a": _text(row.get("team_a")),
            "team_b": _text(row.get("team_b")),
            "score_a": _int(row.get("score_a")),
            "score_b": _int(row.get("score_b")),
            "duration_sec": duration_seconds(row.get("duration_min")),
            "map": _text(row.get("map")),
            "viewers": _int(row.get("viewers")),
        }
        if item["match_id"] in seen:
            continue
        seen.add(item["match_id"])
        matches.append(item)
    report["matches"] = len(matches)
    report["matches_duplicates"] = len(raw_matches) - len(matches)

    raw_incidents = read_csv(paths.get("incidents", ""))
    incidents, seen = [], set()
    for row in raw_incidents:
        item = {
            "incident_id": _text(row.get("incident_id")),
            "match_id": _text(row.get("match_id")),
            "type": _text(row.get("type")),
            "time_min": _int(row.get("time_min")),
            "description": _text(row.get("description")),
        }
        if item["incident_id"] in seen:
            continue
        seen.add(item["incident_id"])
        incidents.append(item)
    report["incidents"] = len(incidents)
    report["incidents_duplicates"] = len(raw_incidents) - len(incidents)

    raw_viewers = read_csv(paths.get("viewers", ""))
    viewers, seen = [], set()
    for row in raw_viewers:
        key = (_text(row.get("match_id")), _int(row.get("minute")))
        if key in seen:
            continue
        seen.add(key)
        viewers.append({"match_id": key[0], "minute": key[1], "viewers": _int(row.get("viewers"))})
    report["viewer_records"] = len(viewers)

    return {
        "participants": participants,
        "matches": matches,
        "incidents": incidents,
        "viewers": viewers,
        "report": report,
    }
