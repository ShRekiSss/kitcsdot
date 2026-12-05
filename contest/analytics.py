"""Расчёт показателей пилотного турнира для аналитического отчёта."""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List


def analyze(data: Dict) -> Dict:
    participants = data["participants"]
    matches = data["matches"]
    incidents = data["incidents"]
    viewers = data["viewers"]

    teams = sorted({p["team"] for p in participants if p["team"]})
    by_hour = Counter(str(m.get("time") or "")[:2] for m in matches if m.get("time"))
    incidents_by_type = Counter(i["type"] or "Без типа" for i in incidents)

    top_longest = sorted(matches, key=lambda m: m.get("duration_sec", 0), reverse=True)[:5]

    per_minute: Dict[int, List[int]] = defaultdict(list)
    for row in viewers:
        per_minute[row["minute"]].append(row["viewers"])
    viewer_dynamics = [
        (minute, round(sum(values) / len(values)))
        for minute, values in sorted(per_minute.items())
    ]

    durations = [m.get("duration_sec", 0) for m in matches]
    avg_duration = round(sum(durations) / max(1, len(durations)))

    return {
        "participants": len(participants),
        "teams": len(teams),
        "team_names": teams,
        "matches": len(matches),
        "incidents": len(incidents),
        "matches_by_hour": sorted(by_hour.items()),
        "incidents_by_type": incidents_by_type.most_common(),
        "top_longest": top_longest,
        "viewer_dynamics": viewer_dynamics,
        "avg_duration_sec": avg_duration,
        "total_viewers": sum(v["viewers"] for v in viewers),
        "report": data["report"],
    }


def format_duration(seconds: int) -> str:
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def summary_text(metrics: Dict) -> str:
    lines = [
        "Очистка и структурирование данных завершены.",
        f"Участников: {metrics['participants']}, команд: {metrics['teams']}.",
        f"Матчей: {metrics['matches']}, инцидентов: {metrics['incidents']}.",
        "",
        "Распределение матчей по времени (час → количество):",
    ]
    lines += [f"  {hour}:00 — {count}" for hour, count in metrics["matches_by_hour"]]
    lines += ["", "Инциденты по типам:"]
    lines += [f"  {kind} — {count}" for kind, count in metrics["incidents_by_type"]]
    lines += ["", "Топ-5 самых длительных матчей:"]
    for i, match in enumerate(metrics["top_longest"], 1):
        lines.append(f"  {i}. {match['match_id']} — {format_duration(match['duration_sec'])} "
                     f"({match['team_a']} vs {match['team_b']})")
    lines += ["", "Динамика зрительского интереса (минута → среднее число зрителей):"]
    lines += [f"  {minute} мин — {value}" for minute, value in metrics["viewer_dynamics"]]
    dup = metrics["report"]
    lines += ["", f"Удалено дублей: участники — {dup.get('participants_duplicates', 0)}, "
                  f"матчи — {dup.get('matches_duplicates', 0)}, "
                  f"инциденты — {dup.get('incidents_duplicates', 0)}."]
    return "\n".join(lines)
