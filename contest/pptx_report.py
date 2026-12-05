"""Презентация выводов и рекомендаций (не более 5 слайдов, модуль Б)."""
from __future__ import annotations

from typing import Dict

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from .analytics import format_duration

BG = RGBColor(0x0F, 0x11, 0x17)
FG = RGBColor(0xEE, 0xF1, 0xF8)
ACCENT = RGBColor(0xFF, 0x9F, 0x43)


def _slide(prs: Presentation, title: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12), Inches(0.8))
    frame = box.text_frame
    frame.text = title
    frame.paragraphs[0].runs[0].font.size = Pt(26)
    frame.paragraphs[0].runs[0].font.bold = True
    frame.paragraphs[0].runs[0].font.color.rgb = ACCENT
    return slide


def _text(slide, lines, left=0.7, top=1.4, width=12, height=4.6, size=16):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    for i, line in enumerate(lines):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.text = line
        para.space_after = Pt(10)
        for run in para.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = FG
    return box


def build_presentation(metrics: Dict, path: str, discipline: str = "Dota 2") -> str:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide = _slide(prs, "Аналитика пилотного турнира")
    _text(slide, [
        "«Кубок Профессионалов» — пилотный турнир",
        f"Дисциплина: {discipline}",
        "Подготовлено по итогам очистки и структурирования данных",
        "Источник: participants.csv, matches.csv, incidents.csv, viewers.csv",
    ], top=1.8, size=20)

    slide = _slide(prs, "Ключевые показатели")
    _text(slide, [
        f"Участников: {metrics['participants']}   |   Команд: {metrics['teams']}",
        f"Матчей: {metrics['matches']}   |   Средняя длительность: "
        f"{format_duration(metrics['avg_duration_sec'])}",
        f"Технических инцидентов: {metrics['incidents']}",
        f"Всего замеров зрителей: {metrics['total_viewers']}",
        f"Удалено дублей: участники — {metrics['report'].get('participants_duplicates', 0)}, "
        f"матчи — {metrics['report'].get('matches_duplicates', 0)}",
    ], size=18)

    slide = _slide(prs, "Распределение матчей и инциденты")
    hours = ", ".join(f"{h}:00 — {c}" for h, c in metrics["matches_by_hour"])
    kinds = ", ".join(f"{k} — {c}" for k, c in metrics["incidents_by_type"])
    _text(slide, ["Матчи по времени начала:", hours, "", "Типы инцидентов:", kinds], size=16)

    slide = _slide(prs, "Топ-5 самых длительных матчей")
    lines = [f"{i}. {m['match_id']} — {format_duration(m['duration_sec'])} "
             f"({m['team_a']} vs {m['team_b']})"
             for i, m in enumerate(metrics["top_longest"], 1)]
    _text(slide, lines, size=18)

    slide = _slide(prs, "Выводы и рекомендации")
    _text(slide, [
        "1. Перенести часть матчей с пиковых часов на свободные слоты расписания.",
        "2. Провести внеплановую проверку драйверов и сетевого оборудования:",
        "   на долю сбоев/drivers и переподключений приходится максимум инцидентов.",
        "3. Ввести регламент тестового прогона перед каждым игровым днём.",
        "4. Подготовить запасные рабочие места и кабели у технического стола.",
        "5. Публиковать динамику зрителей в соцсетях для привлечения спонсоров.",
        "6. Хранить очищенные данные в едином формате для следующего турнира.",
    ], size=15)

    prs.save(path)
    return path
