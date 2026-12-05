"""Хранилище матчей в JSON-файле."""
from __future__ import annotations

import json
import os
from typing import Iterable, List

from .io_utils import atomic_write_json, backup_broken
from .models import Match
from .paths import user_data_dir

STORAGE_PATH = os.path.join(user_data_dir(), "matches.json")


def load_matches(path: str = STORAGE_PATH) -> List[Match]:
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("storage is not a list")
    except (json.JSONDecodeError, OSError, ValueError, TypeError):
        backup_broken(path)
        return []

    result: List[Match] = []
    seen = set()
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            match = Match.from_dict(item)
        except Exception:
            continue
        if match.id and match.id in seen:
            continue
        if match.id:
            seen.add(match.id)
        result.append(match)
    return result


def save_matches(matches: Iterable[Match], path: str = STORAGE_PATH) -> None:
    unique: dict[str, Match] = {}
    for match in matches:
        unique[match.id or f"__anon_{len(unique)}"] = match
    atomic_write_json(path, [m.to_dict() for m in unique.values()])


def upsert_match(matches: List[Match], match: Match) -> List[Match]:
    """Заменяет матч с таким id или добавляет новый."""
    for i, existing in enumerate(matches):
        if existing.id == match.id:
            matches[i] = match
            return matches
    matches.append(match)
    return matches


def add_matches(matches: List[Match], incoming: Iterable[Match]) -> int:
    """Добавляет/обновляет несколько матчей, возвращает число изменений."""
    changed = 0
    for match in incoming:
        for i, existing in enumerate(matches):
            if existing.id == match.id:
                if existing != match:
                    matches[i] = match
                    changed += 1
                break
        else:
            matches.append(match)
            changed += 1
    return changed
