"""Конкурсный модуль В: техническое обеспечение соревнований."""
from __future__ import annotations

import os
import time
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from contest import tech
from contest.paths import contest_dir

from . import theme
from .widgets import RoundedButton, SectionCard


class ContestTechTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.check_vars = []
        self.running = False
        self.started = 0.0
        self.elapsed = 0.0

        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        RoundedButton(bar, "Сформировать документы", self._build, "accent",
                      help_key="contest_tech").pack(side="left")
        RoundedButton(bar, "Открыть папку", self._open_folder).pack(side="left", padx=(8, 0))

        card = SectionCard(self, "Модуль В · Техническое обеспечение",
                           "чек-лист, хронометраж, акт, отчёт, охрана труда",
                           help_key="contest_tech")
        card.pack(fill="both", expand=True)
        form = card.content

        tk.Label(form, text="Подготовка рабочего места:", bg=theme.SURFACE,
                 fg=theme.FG, font=(theme.FONT, 10, "bold")).pack(anchor="w")
        checks = tk.Frame(form, bg=theme.SURFACE)
        checks.pack(fill="x", pady=(6, 10))
        for i, item in enumerate(tech.PREP_ITEMS):
            var = tk.BooleanVar(value=True)
            self.check_vars.append(var)
            ttk.Checkbutton(checks, text=item, variable=var).grid(
                row=i // 2, column=i % 2, sticky="w", padx=(0, 20), pady=2)
        form.columnconfigure(0, weight=1)

        timer = tk.Frame(form, bg=theme.SURFACE)
        timer.pack(fill="x", pady=(4, 10))
        tk.Label(timer, text="Хронометраж устранения неисправности:", bg=theme.SURFACE,
                 fg=theme.MUTED, font=(theme.FONT, 9)).pack(side="left")
        self.timer_var = tk.StringVar(value="00:00")
        tk.Label(timer, textvariable=self.timer_var, bg=theme.SURFACE, fg=theme.ACCENT,
                 font=(theme.FONT, 14, "bold")).pack(side="left", padx=12)
        RoundedButton(timer, "Старт", self._start_timer, "accent").pack(side="left")
        RoundedButton(timer, "Стоп", self._stop_timer).pack(side="left", padx=(8, 0))

        tk.Label(form, text="Отчёт об устранении неисправности:", bg=theme.SURFACE,
                 fg=theme.FG, font=(theme.FONT, 10, "bold")).pack(anchor="w")
        fields_frame = tk.Frame(form, bg=theme.SURFACE)
        fields_frame.pack(fill="x")
        self.fields = {}
        for i, (label, key) in enumerate([
            ("Рабочее место №", "workplace"), ("Неисправность", "fault"),
            ("Способ диагностики", "diagnosis"), ("Причина", "cause"),
            ("Выполненные работы", "actions"),
        ]):
            tk.Label(fields_frame, text=label, bg=theme.SURFACE, fg=theme.MUTED,
                     font=(theme.FONT, 9), anchor="w").grid(row=i, column=0,
                                                           sticky="w", pady=4)
            entry = ttk.Entry(fields_frame, width=50)
            entry.grid(row=i, column=1, sticky="ew", pady=4)
            self.fields[key] = entry
        fields_frame.columnconfigure(1, weight=1)

        tk.Label(form, text="Вопросы блиц-опроса по охране труда:", bg=theme.SURFACE,
                 fg=theme.FG, font=(theme.FONT, 10, "bold")).pack(anchor="w", pady=(10, 2))
        self.questions = ScrolledText(form, height=8, bg=theme.ELEVATED, fg=theme.FG,
                                      font=(theme.FONT, 9), wrap="word")
        self.questions.pack(fill="both", expand=True)
        self.questions.insert("1.0", "\n".join(
            f"{i}. {q}" for i, q in enumerate(tech.SAFETY_QUESTIONS, 1)))
        self.questions.configure(state="disabled")

    def _start_timer(self):
        if self.running:
            return
        self.running = True
        self.started = time.monotonic()
        self._tick()

    def _stop_timer(self):
        if self.running:
            self.elapsed += time.monotonic() - self.started
            self.running = False
        self.timer_var.set(tech.format_elapsed(self.elapsed))

    def _tick(self):
        if not self.running:
            return
        self.timer_var.set(tech.format_elapsed(self.elapsed + time.monotonic() - self.started))
        self.after(300, self._tick)

    def _build(self):
        issues = [item for item, var in zip(tech.PREP_ITEMS, self.check_vars) if not var.get()]
        workplace = {
            "number": self.fields["workplace"].get() or "1",
            "equipment": "ПК, монитор, периферия",
            "condition": "исправно" if not issues else "есть замечания",
            "issues": "; ".join(issues) if issues else "—",
            "recommendation": "Устранить отмеченные пункты перед началом матча" if issues else "—",
        }
        fault = {key: entry.get() for key, entry in self.fields.items()}
        fault["date"] = time.strftime("%Y-%m-%d %H:%M")
        try:
            paths = tech.build_forms(
                contest_dir("техника"), [workplace], fault,
                tech.format_elapsed(self.elapsed + (
                    time.monotonic() - self.started if self.running else 0)))
        except Exception as exc:
            messagebox.showerror("Модуль В", str(exc))
            return
        self.app.set_status("Модуль В: документы сформированы")
        messagebox.showinfo("Готово", "\n".join(os.path.basename(p) for p in paths.values()))

    def _open_folder(self):
        os.startfile(contest_dir("техника"))
