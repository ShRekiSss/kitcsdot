"""Аналитический отчёт в Microsoft Excel (сводные таблицы и диаграммы)."""
from __future__ import annotations

from typing import Dict, List, Sequence

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .analytics import format_duration

HEADER_FILL = PatternFill("solid", fgColor="1F2937")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def _table(ws, headers: Sequence[str], rows: Sequence[Sequence], start: int = 1):
    for col, title in enumerate(headers, 1):
        cell = ws.cell(row=start, column=col, value=title)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")
    for r, row in enumerate(rows, start + 1):
        for c, value in enumerate(row, 1):
            ws.cell(row=r, column=c, value=value)
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20
    ws.freeze_panes = ws.cell(row=start + 1, column=1)
    return start + 1, start + len(rows)


def build_excel(data: Dict, metrics: Dict, path: str) -> str:
    wb = Workbook()

    # Сводка
    ws = wb.active
    ws.title = "Сводка"
    ws["A1"] = "Аналитический отчёт: пилотный турнир «Кубок Профессионалов»"
    ws["A1"].font = Font(size=14, bold=True)
    summary = [
        ("Показатель", "Значение"),
        ("Участников", metrics["participants"]),
        ("Команд", metrics["teams"]),
        ("Матчей", metrics["matches"]),
        ("Инцидентов", metrics["incidents"]),
        ("Средняя длительность матча", format_duration(metrics["avg_duration_sec"])),
        ("Всего зрителей (замеры)", metrics["total_viewers"]),
        ("Дублей участников удалено", metrics["report"].get("participants_duplicates", 0)),
        ("Дублей матчей удалено", metrics["report"].get("matches_duplicates", 0)),
    ]
    for r, (name, value) in enumerate(summary, 3):
        ws.cell(row=r, column=1, value=name)
        ws.cell(row=r, column=2, value=value)
        if r == 3:
            for c in (1, 2):
                ws.cell(row=r, column=c).fill = HEADER_FILL
                ws.cell(row=r, column=c).font = HEADER_FONT
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 20

    # Очищенные данные
    ws = wb.create_sheet("Участники")
    _table(ws, ["Steam ID", "Никнейм", "Команда", "Роль", "Возраст"],
           [[p["steam_id"], p["nickname"], p["team"], p["role"], p["age"]]
            for p in data["participants"]])

    ws = wb.create_sheet("Матчи")
    _table(ws, ["ID", "Дата", "Время", "Команда A", "Команда B", "Счёт",
                "Длительность", "Карта/режим", "Зрители"],
           [[m["match_id"], m["date"], m["time"], m["team_a"], m["team_b"],
             f"{m['score_a']}:{m['score_b']}", format_duration(m["duration_sec"]),
             m["map"], m["viewers"]] for m in data["matches"]])

    ws = wb.create_sheet("Инциденты")
    _table(ws, ["ID", "Матч", "Тип", "Минута", "Описание"],
           [[i["incident_id"], i["match_id"], i["type"], i["time_min"], i["description"]]
            for i in data["incidents"]])

    # Сводные таблицы + диаграммы
    ws = wb.create_sheet("Сводные таблицы")
    first, last = _table(ws, ["Час начала", "Матчей"],
                         [[hour, count] for hour, count in metrics["matches_by_hour"]], 1)
    bar = BarChart()
    bar.title = "Распределение матчей по времени"
    bar.y_axis.title = "Матчей"
    bar.add_data(Reference(ws, min_col=2, min_row=1, max_row=last), titles_from_data=True)
    bar.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    bar.height, bar.width = 8, 16
    ws.add_chart(bar, "D2")

    second_header = last + 3
    first2, last2 = _table(ws, ["Тип инцидента", "Количество"],
                           [[kind, count] for kind, count in metrics["incidents_by_type"]],
                           second_header)
    pie = PieChart()
    pie.title = "Типы технических инцидентов"
    pie.add_data(Reference(ws, min_col=2, min_row=second_header, max_row=last2),
                 titles_from_data=True)
    pie.set_categories(Reference(ws, min_col=1, min_row=first2, max_row=last2))
    pie.height, pie.width = 8, 16
    ws.add_chart(pie, "D20")
    ws.freeze_panes = None

    # Топ-5 longest
    ws = wb.create_sheet("Топ-5 матчей")
    _table(ws, ["Матч", "Команды", "Длительность", "Зрители"],
           [[m["match_id"], f"{m['team_a']} — {m['team_b']}",
             format_duration(m["duration_sec"]), m["viewers"]]
            for m in metrics["top_longest"]])
    top = BarChart()
    top.title = "Топ-5 самых длительных матчей"
    top.y_axis.title = "Секунд"
    top.add_data(Reference(ws, min_col=3, min_row=1, max_row=6), titles_from_data=True)
    top.set_categories(Reference(ws, min_col=1, min_row=2, max_row=6))
    top.height, top.width = 8, 16
    ws.add_chart(top, "G2")

    # Динамика зрителей
    ws = wb.create_sheet("Динамика зрителей")
    _table(ws, ["Минута", "Среднее число зрителей"],
           [[minute, value] for minute, value in metrics["viewer_dynamics"]])
    line = LineChart()
    line.title = "Динамика зрительского интереса"
    line.y_axis.title = "Зрителей"
    line.x_axis.title = "Минута матча"
    line.add_data(Reference(ws, min_col=2, min_row=1,
                            max_row=1 + len(metrics["viewer_dynamics"])),
                  titles_from_data=True)
    line.set_categories(Reference(ws, min_col=1, min_row=2,
                                  max_row=1 + len(metrics["viewer_dynamics"])))
    line.height, line.width = 8, 16
    ws.add_chart(line, "D2")

    wb.save(path)
    return path
