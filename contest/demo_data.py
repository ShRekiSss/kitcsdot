"""Демонстрационный набор данных «Пилотный турнир Кубок Профессионалов».

Данные намеренно содержат дубли и «грязные» форматы, чтобы модуль Б показывал
реальную очистку и структурирование, как требуется в конкурсном задании.
"""
from __future__ import annotations

import csv
import os
import random
from typing import Dict, List

TEAMS = ["Альфа", "Бета", "Гамма", "Дельта", "Эпсилон", "Зета", "Эта", "Тета"]
MAPS = {"Dota 2": ["All Pick", "Captains Mode", "Random Draft"],
        "CS2": ["de_mirage", "de_dust2", "de_inferno", "de_nuke"]}
INCIDENTS = ["Сбой драйвера", "Переподключение", "Потеря звука", "Лаг/пинг", "Зависание клиента"]


def _write_csv(path: str, header: List[str], rows: List[list]) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def generate_demo(directory: str, discipline: str = "Dota 2", seed: int = 42) -> Dict[str, str]:
    """Создаёт 4 CSV-файла и возвращает словарь «имя -> путь»."""
    os.makedirs(directory, exist_ok=True)
    rng = random.Random(seed)
    maps = MAPS.get(discipline, MAPS["Dota 2"])

    participants: List[list] = []
    for i in range(16):
        team = TEAMS[i // 2]
        nick = f"Player{i + 1:02d}"
        steam_id = str(76561198000000000 + i)
        # грязные данные: отступы и разный регистр
        if i == 3:
            nick = f"  {nick.upper()}  "
        participants.append([steam_id, nick, team, rng.choice(["carry", "support", "offlane"]),
                             rng.randint(16, 25)])
    participants.append(participants[0][:])           # точный дубль
    participants.append([participants[1][0], "PLAYER02", " Бета ", "support", 19])  # дубль ID

    matches: List[list] = []
    for i in range(24):
        team_a, team_b = TEAMS[i % 8], TEAMS[(i + 1 + i // 8) % 8]
        if team_a == team_b:
            team_b = TEAMS[(i + 3) % 8]
        minutes = rng.randint(22, 55)
        seconds = rng.randint(0, 59)
        duration = f"{minutes}:{seconds}" if i % 3 == 0 else str(minutes)
        if i % 7 == 0:
            duration = f" {duration} "
        matches.append([
            f"M{i + 1:03d}", f"2026-11-{15 + i % 3:02d}", f"{9 + i % 13:02d}:00",
            team_a, team_b, rng.randint(0, 2), 0, duration, rng.choice(maps),
            rng.randint(120, 980),
        ])
    matches[0][6] = 2
    matches.append(matches[0][:])  # дубль матча

    incidents: List[list] = []
    for i in range(13):
        mid = f"M{rng.randint(1, 24):03d}"
        incidents.append([
            f"I{i + 1:03d}", mid, rng.choice(INCIDENTS), rng.randint(1, 50),
            f"Инцидент на рабочем месте {rng.randint(1, 16)}",
        ])

    viewers: List[list] = []
    for match in matches[:24]:
        mid = match[0]
        base = int(str(match[9]).strip() or 100)
        for minute in (0, 10, 20, 30, 40):
            viewers.append([mid, minute, max(0, base + rng.randint(-60, 120))])

    paths = {
        "participants": os.path.join(directory, "participants.csv"),
        "matches": os.path.join(directory, "matches.csv"),
        "incidents": os.path.join(directory, "incidents.csv"),
        "viewers": os.path.join(directory, "viewers.csv"),
    }
    _write_csv(paths["participants"],
               ["steam_id", "nickname", "team", "role", "age"], participants)
    _write_csv(paths["matches"],
               ["match_id", "date", "time", "team_a", "team_b", "score_a", "score_b",
                "duration_min", "map", "viewers"], matches)
    _write_csv(paths["incidents"],
               ["incident_id", "match_id", "type", "time_min", "description"], incidents)
    _write_csv(paths["viewers"], ["match_id", "minute", "viewers"], viewers)
    return paths
