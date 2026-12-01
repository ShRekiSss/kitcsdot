"""Хранилище матчей в JSON-файле."""
from __future__ import annotations

import json
import os
from typing import List

from .models import Match

STORAGE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "matches.json")


def load_matches(path: str = STORAGE_PATH) -> List[Match]:
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [Match.from_dict(d) for d in data if isinstance(d, dict)]
    except (json.JSONDecodeError, OSError):
        return []


def save_matches(matches: List[Match], path: str = STORAGE_PATH) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump([m.to_dict() for m in matches], f, ensure_ascii=False, indent=2)


def upsert_match(matches: List[Match], match: Match) -> List[Match]:
    """Заменяет матч с таким id или добавляет новый."""
    for i, existing in enumerate(matches):
        if existing.id == match.id:
            matches[i] = match
            return matches
    matches.append(match)
    return matches
