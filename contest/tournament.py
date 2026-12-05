"""Модуль А: управление киберспортивным проектом."""
from __future__ import annotations

import itertools
import os
from typing import Dict, List, Sequence

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from .docx_helpers import add_table, new_document, save

FORMATS = ("Single Elimination", "Double Elimination", "Round Robin")


def _pairs(items: Sequence[str]) -> List[tuple]:
    return [(items[i], items[i + 1]) for i in range(0, len(items) - 1, 2)]


def make_bracket(teams: Sequence[str], fmt: str = "Single Elimination") -> List[tuple]:
    """Возвращает список (раунд, [(команда A, команда B), ...])."""
    teams = [str(t).strip() for t in teams if str(t).strip()]
    if len(teams) < 2:
        return []
    if len(teams) > 8:
        teams = teams[:8]

    if fmt == "Round Robin":
        all_pairs = list(itertools.combinations(teams, 2))
        rounds = []
        for i in range(0, len(all_pairs), 4):
            rounds.append((f"Тур {i // 4 + 1}", all_pairs[i:i + 4]))
        return rounds

    qf = _pairs(teams)
    if len(qf) < 2:
        return [("Финал", qf)]
    sf = _pairs([a if i % 2 == 0 else b for i, (a, b) in enumerate(qf)])

    if fmt == "Double Elimination" and len(sf) >= 1:
        wb_final = sf[0] if sf else ("—", "—")
        losers_r1 = _pairs([b for _, b in qf])
        lb1_winners = [a for a, _ in losers_r1]
        losers_r2 = _pairs(lb1_winners + [b for _, b in sf])
        lb2_winners = [a for a, _ in losers_r2]
        lb3 = _pairs(lb2_winners)
        lb3_winner = lb3[0][0] if lb3 else (lb2_winners[0] if lb2_winners else "—")
        return [
            ("Верхняя сетка: 1/4", qf),
            ("Верхняя сетка: 1/2", sf),
            ("Верхняя сетка: финал", [wb_final]),
            ("Нижняя сетка: 1-й раунд", losers_r1),
            ("Нижняя сетка: 2-й раунд", losers_r2),
            ("Нижняя сетка: 3-й раунд", lb3),
            ("Нижняя сетка: финал", [wb_final[1], lb3_winner]),
            ("Гранд-финал", [wb_final[0], lb3_winner]),
        ]

    final = [sf[0]] if sf else []
    return [("1/4 финала", qf), ("1/2 финала", sf), ("Финал", final)]


def write_bracket_xlsx(bracket: List[tuple], path: str) -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Сетка"
    ws.append(["Раунд", "Матч", "Команда A", "Команда B", "Победитель", "Дата/время"])
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="1F2937")
        cell.font = Font(color="FFFFFF", bold=True)
    number = 0
    for round_name, pairs in bracket:
        for a, b in pairs:
            number += 1
            ws.append([round_name, number, a, b, "", ""])
    for col in "ABCDEF":
        ws.column_dimensions[col].width = 26 if col in "ACD" else 16
    ws.freeze_panes = "A2"
    wb.save(path)
    return path


def write_regulation(params: Dict, bracket: List[tuple], path: str) -> str:
    doc = new_document(f"ПОЛОЖЕНИЕ о проведении турнира «{params['name']}»")
    doc.add_paragraph(
        f"Организатор: {params.get('organizer', 'Федерация компьютерного спорта России')}. "
        f"Дисциплина: {params.get('discipline', 'Dota 2')}. "
        f"Формат: {params.get('format', 'Single Elimination')}."
    )
    doc.add_heading("1. Общие положения", level=1)
    doc.add_paragraph(
        "Турнир проводится в рамках городского фестиваля. Целевая аудитория — молодёжь "
        "16–25 лет. Бюджет ограничен, расходы утверждаются заказчиком."
    )
    doc.add_heading("2. Критерии допуска участников", level=1)
    for item in (
        "Возраст участников — 16–25 лет на дату начала турнира.",
        "Команда состоит из 5 игроков (для CS2/Dota 2) и одного запасного.",
        "Наличие регистрационной заявки и подписанного согласия на обработку данных.",
        "Соблюдение правил fair play и требований охраны труда на площадке.",
    ):
        doc.add_paragraph(item, style="List Bullet")
    doc.add_heading("3. Формат и турнирная сетка", level=1)
    rows = []
    for round_name, pairs in bracket:
        rows.append([round_name, len(pairs), "; ".join(f"{a} — {b}" for a, b in pairs)])
    add_table(doc, ["Раунд", "Матчей", "Пары"], rows)
    doc.add_heading("4. Расписание", level=1)
    add_table(doc, ["Этап", "Дата", "Время"], [
        ["Регистрация и проверка рабочего места", "День 1", "09:00–10:00"],
        ["Групповой/основной этап", "День 1", "10:00–18:00"],
        ["Плей-офф и финал", "День 2", "10:00–17:00"],
        ["Награждение", "День 2", "17:00–18:00"],
    ])
    doc.add_heading("5. Призовой фонд (условный)", level=1)
    add_table(doc, ["Место", "Приз"], [
        ["1 место", "50% призового фонда"],
        ["2 место", "30% призового фонда"],
        ["3 место", "20% призового фонда"],
    ])
    doc.add_heading("6. Документооборот", level=1)
    doc.add_paragraph(
        "Заявка на проведение мероприятия, протоколы матчей, акт технического состояния "
        "рабочих мест и итоговый аналитический отчёт хранятся в папке турнира."
    )
    return save(doc, path)


def _slide(prs, title: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor(0x0F, 0x11, 0x17)
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(0.8))
    frame = box.text_frame
    frame.text = title
    run = frame.paragraphs[0].runs[0]
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0xFF, 0x9F, 0x43)
    return slide


def _bullets(slide, lines: Sequence[str], top: float = 1.4, size: int = 17):
    box = slide.shapes.add_textbox(Inches(0.7), Inches(top), Inches(12), Inches(5))
    frame = box.text_frame
    frame.word_wrap = True
    for i, line in enumerate(lines):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.text = line
        para.space_after = Pt(10)
        for run in para.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = RGBColor(0xEE, 0xF1, 0xF8)


def write_sponsor_deck(params: Dict, metrics: Dict | None, path: str) -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide = _slide(prs, f"«{params['name']}» — презентация для спонсора")
    _bullets(slide, [
        f"Дисциплина: {params.get('discipline', 'Dota 2')}",
        "Организатор: Федерация компьютерного спорта России",
        "Формат: городской фестиваль, 8 команд, молодёжь 16–25 лет",
    ], top=1.8, size=20)

    slide = _slide(prs, "Аудитория и охват")
    _bullets(slide, [
        "Целевая аудитория: 16–25 лет, активные игроки и зрители киберспорта",
        "Ожидаемый охват: до 1 200 зрителей на площадке и онлайн-трансляция",
        "Информационная поддержка: официальные сообщества ФКС России",
        "Возможности для бренда: упоминание в эфире, стойка, логотип на сетке",
    ])

    slide = _slide(prs, "Смета (условная)")
    _bullets(slide, [
        f"Общий бюджет: {params.get('budget', 'согласовать с заказчиком')}",
        "Призовой фонд — 50% бюджета",
        "Техническое оснащение и периферия — 25%",
        "Медиа, трансляция и оформление — 15%",
        "Организационные расходы и безопасность — 10%",
    ])

    slide = _slide(prs, "Ожидаемые результаты")
    _bullets(slide, [
        "Проведён турнир с полной документацией и протоколами",
        "Опубликован аналитический отчёт по итогам матчей и инцидентов",
        "Сформирована база участников для будущих турниров",
        "Получен опыт взаимодействия с партнёрами и спонсорами",
    ])

    if metrics:
        slide = _slide(prs, "Аналитика пилотного турнира")
        _bullets(slide, [
            f"Участников: {metrics['participants']}, команд: {metrics['teams']}",
            f"Матчей: {metrics['matches']}, инцидентов: {metrics['incidents']}",
            f"Средняя длительность матча: {metrics['avg_duration_sec'] // 60:02d}:"
            f"{metrics['avg_duration_sec'] % 60:02d}",
            "Рекомендации: выровнять расписание и проверить оборудование",
        ])

    prs.save(path)
    return path


def write_application_form(params: Dict, path: str) -> str:
    doc = new_document("Заявка на проведение мероприятия")
    add_table(doc, ["Поле", "Значение"], [
        ["Наименование мероприятия", params.get("name", "Кубок Профессионалов")],
        ["Организатор", params.get("organizer", "Федерация компьютерного спорта России")],
        ["Дисциплина", params.get("discipline", "Dota 2")],
        ["Формат турнира", params.get("format", "Single Elimination")],
        ["Дата проведения", params.get("dates", "согласовать с заказчиком")],
        ["Место проведения", params.get("venue", "городской фестиваль")],
        ["Количество команд", "8"],
        ["Целевая аудитория", "молодёжь 16–25 лет"],
        ["Бюджет (условный)", params.get("budget", "согласовать с заказчиком")],
        ["Ответственный", params.get("contact", "координатор турнира")],
    ])
    doc.add_paragraph("Подпись: ____________   Дата: ____________")
    return save(doc, path)


def build_package(params: Dict, out_dir: str, metrics: Dict | None = None) -> Dict[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    bracket = make_bracket(params.get("teams", []), params.get("format", "Single Elimination"))
    paths = {
        "bracket": write_bracket_xlsx(bracket, os.path.join(out_dir, "сетка_турнира.xlsx")),
        "regulation": write_regulation(params, bracket, os.path.join(out_dir, "положение_турнира.docx")),
        "sponsor": write_sponsor_deck(params, metrics, os.path.join(out_dir, "презентация_спонсору.pptx")),
        "application": write_application_form(params, os.path.join(out_dir, "заявка_на_мероприятие.docx")),
    }
    return paths
