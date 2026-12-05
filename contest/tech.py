"""Модуль В: техническое обеспечение соревнований (формы и чек-листы)."""
from __future__ import annotations

import os
from typing import Dict, Sequence

from .docx_helpers import add_table, new_document, save

PREP_ITEMS = [
    "Подключение ПК, монитора, клавиатуры, мыши и наушников",
    "Проверка кабелей и отсутствия повреждений изоляции",
    "Загрузка ОС и установка драйверов (видео, звук, сеть)",
    "Установка и обновление игрового клиента",
    "Проверка сетевого подключения (ping, потеря пакетов)",
    "Настройка чувствительности мыши и разрешения экрана",
    "Проверка звука и микрофона",
    "Работа от электросети без удлинителей и перегрузки розеток",
]

SAFETY_QUESTIONS = [
    "Какой порядок действий при обнаружении запаха гари?",
    "Можно ли работать за ПК при снятом кожухе системного блока?",
    "Как часто нужно делать перерыв при работе с ПЭВМ?",
    "Как правильно разместить монитор и кресло на рабочем месте?",
    "Что делать при поражении электрическим током?",
    "Какие средства тушения пожара должны быть на площадке?",
]


def format_elapsed(seconds: float) -> str:
    total = max(0, int(seconds))
    return f"{total // 60:02d}:{total % 60:02d}"


def write_prep_checklist(path: str, items: Sequence[str] = PREP_ITEMS) -> str:
    doc = new_document("Чек-лист подготовки рабочего места")
    add_table(doc, ["№", "Проверка", "Статус", "Примечание"],
              [[i, item, "⬜", ""] for i, item in enumerate(items, 1)])
    return save(doc, path)


def write_fault_report(path: str, data: Dict, elapsed: str = "—") -> str:
    doc = new_document("Отчёт об обнаружении и устранении неисправности")
    add_table(doc, ["Поле", "Значение"], [
        ["Дата и время", data.get("date", "")],
        ["Рабочее место №", data.get("workplace", "")],
        ["Обнаруженная неисправность", data.get("fault", "")],
        ["Способ диагностики", data.get("diagnosis", "")],
        ["Причина", data.get("cause", "")],
        ["Выполненные работы", data.get("actions", "")],
        ["Время устранения (хронометраж)", elapsed],
        ["Результат", data.get("result", "Неисправность устранена")],
        ["Ответственный", data.get("responsible", "")],
    ])
    doc.add_paragraph("Подпись: ____________   Дата: ____________")
    return save(doc, path)


def write_state_act(path: str, workplaces: Sequence[Dict]) -> str:
    doc = new_document("Акт технического состояния рабочих мест")
    rows = []
    for wp in workplaces:
        rows.append([
            wp.get("number", ""), wp.get("equipment", ""),
            wp.get("condition", "исправно"), wp.get("issues", "—"),
            wp.get("recommendation", "—"),
        ])
    if not rows:
        rows = [["1", "ПК, монитор, периферия", "исправно", "—", "—"]]
    add_table(doc, ["№", "Оборудование", "Состояние", "Недочёты", "Рекомендации"], rows)
    doc.add_paragraph(
        "Комиссия: ____________________   Дата: ____________"
    )
    return save(doc, path)


def write_safety_checklist(path: str) -> str:
    doc = new_document("Чек-лист безопасности и блиц-опрос по охране труда")
    add_table(doc, ["№", "Вопрос / проверка", "Ответ", "Оценка"],
              [[i, question, "", ""] for i, question in enumerate(SAFETY_QUESTIONS, 1)])
    doc.add_paragraph(
        "Дополнительно: проверить заземление, состояние розеток, наличие огнетушителя, "
        "освещение и вентиляцию, соблюдение режима труда и отдыха."
    )
    return save(doc, path)


def build_forms(out_dir: str, workplaces: Sequence[Dict] = (),
                fault: Dict | None = None, elapsed: str = "—") -> Dict[str, str]:
    os.makedirs(out_dir, exist_ok=True)
    return {
        "prep": write_prep_checklist(os.path.join(out_dir, "чек-лист_подготовки.docx")),
        "fault": write_fault_report(
            os.path.join(out_dir, "отчёт_об_устранении_неисправности.docx"),
            fault or {}, elapsed),
        "act": write_state_act(os.path.join(out_dir, "акт_технического_состояния.docx"),
                               workplaces),
        "safety": write_safety_checklist(os.path.join(out_dir, "чек-лист_охрана_труда.docx")),
    }
