"""Конкурсный модуль Б: аналитика и обработка данных."""
from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText

from contest import analytics, cleaning, demo_data, excel_report, pptx_report
from contest.paths import contest_dir

from . import theme
from .widgets import RoundedButton, SectionCard


class ContestAnalyticsTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.paths: dict = {}
        self.data = None
        self.metrics = None

        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        RoundedButton(bar, "Создать демо-данные", self._demo,
                      help_key="contest_analytics").pack(side="left")
        RoundedButton(bar, "Очистить и проанализировать", self._analyze,
                      help_key="contest_analytics").pack(side="left", padx=(8, 0))
        RoundedButton(bar, "Excel-отчёт", self._excel, "accent").pack(side="left", padx=(8, 0))
        RoundedButton(bar, "Презентация", self._pptx).pack(side="left", padx=(8, 0))
        RoundedButton(bar, "Открыть папку", self._open_folder).pack(side="left", padx=(8, 0))

        card = SectionCard(self, "Модуль Б · Аналитика данных",
                           "демо → очистка → сводные таблицы → презентация",
                           help_key="contest_analytics")
        card.pack(fill="both", expand=True)
        self.output = ScrolledText(card.content, bg=theme.SURFACE, fg=theme.FG,
                                   font=(theme.FONT, 9), wrap="word",
                                   highlightthickness=1, highlightbackground=theme.BORDER)
        self.output.pack(fill="both", expand=True)
        self._say(
            "Набор данных Приложения 9 не передан — платформа сама создаст демо-данные\n"
            "со структурой из задания: участники, матчи, инциденты, зрители.\n\n"
            "Данные намеренно содержат дубли и разные форматы durations, чтобы показать очистку.\n\n"
            "1) «Создать демо-данные»  →  2) «Очистить и проанализировать»  →\n"
            "3) «Excel-отчёт»  →  4) «Презентация»."
        )

    def _say(self, text: str) -> None:
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def _demo(self):
        try:
            self.paths = demo_data.generate_demo(contest_dir("демо"))
        except Exception as exc:
            messagebox.showerror("Демо-данные", str(exc))
            return
        self._say("Созданы файлы:\n" + "\n".join(
            f"  {os.path.basename(p)}" for p in self.paths.values()
        ) + "\n\nТеперь нажмите «Очистить и проанализировать».")
        self.app.set_status("Модуль Б: демо-данные созданы")

    def _analyze(self):
        if not self.paths:
            self.paths = demo_data.generate_demo(contest_dir("демо"))
        self.data = cleaning.clean_dataset(self.paths)
        self.metrics = analytics.analyze(self.data)
        self.app.contest_metrics = self.metrics
        self._say(analytics.summary_text(self.metrics))
        self.app.set_status("Модуль Б: данные очищены и проанализированы")

    def _excel(self):
        if not self.data:
            self._analyze()
        try:
            path = excel_report.build_excel(
                self.data, self.metrics,
                os.path.join(contest_dir("аналитика"), "аналитический_отчёт.xlsx"))
        except Exception as exc:
            messagebox.showerror("Excel", str(exc))
            return
        self.app.set_status(f"Модуль Б: Excel-отчёт — {os.path.basename(path)}")

    def _pptx(self):
        if not self.metrics:
            self._analyze()
        try:
            path = pptx_report.build_presentation(
                self.metrics,
                os.path.join(contest_dir("аналитика"), "презентация_выводы.pptx"))
        except Exception as exc:
            messagebox.showerror("Презентация", str(exc))
            return
        self.app.set_status(f"Модуль Б: презентация — {os.path.basename(path)}")

    def _open_folder(self):
        os.startfile(contest_dir("аналитика"))
