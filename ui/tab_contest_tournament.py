"""Конкурсный модуль А: управление киберспортивным проектом."""
from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox, ttk

from contest import tournament
from contest.demo_data import TEAMS
from contest.paths import contest_dir

from . import help as help_ui
from . import theme
from .components import DarkCombo
from .widgets import RoundedButton, SectionCard


class ContestTournamentTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        RoundedButton(bar, "Сформировать пакет документов", self._build, "accent",
                      help_key="contest_tournament").pack(side="left")
        RoundedButton(bar, "Открыть папку", self._open_folder).pack(side="left", padx=(8, 0))

        card = SectionCard(self, "Модуль А · Управление проектом",
                           "регламент, сетка, смета, презентация, заявка",
                           help_key="contest_tournament")
        card.pack(fill="both", expand=True)
        form = card.content

        self.vars = {
            "name": tk.StringVar(value="Кубок Профессионалов"),
            "discipline": tk.StringVar(value="Dota 2"),
            "format": tk.StringVar(value=tournament.FORMATS[0]),
            "budget": tk.StringVar(value="50 000 ₽"),
            "dates": tk.StringVar(value="2 дня, городской фестиваль"),
        }
        rows = [
            ("Название турнира", "name"),
            ("Дисциплина", "discipline"),
            ("Формат сетки", "format"),
            ("Бюджет (условный)", "budget"),
            ("Даты / площадка", "dates"),
        ]
        for i, (label, key) in enumerate(rows):
            tk.Label(form, text=label, bg=theme.SURFACE, fg=theme.MUTED,
                     font=(theme.FONT, 9), anchor="w").grid(row=i, column=0, sticky="w", pady=5)
            if key == "format":
                widget = DarkCombo(form, self.vars[key], list(tournament.FORMATS), width=22)
            elif key == "discipline":
                widget = DarkCombo(form, self.vars[key], ["Dota 2", "CS2", "MLBB"], width=22)
            else:
                widget = ttk.Entry(form, textvariable=self.vars[key], width=40)
            widget.grid(row=i, column=1, sticky="ew", padx=(14, 0), pady=5)
        form.columnconfigure(1, weight=1)

        tk.Label(form, text="Команды (по одной в строке, до 8):", bg=theme.SURFACE,
                 fg=theme.MUTED, font=(theme.FONT, 9)).grid(
            row=len(rows), column=0, columnspan=2, sticky="w", pady=(12, 2))
        self.teams = tk.Text(form, height=6, bg=theme.ELEVATED, fg=theme.FG,
                             font=(theme.FONT, 9), insertbackground=theme.FG,
                             highlightthickness=1, highlightbackground=theme.BORDER)
        self.teams.insert("1.0", "\n".join(TEAMS))
        self.teams.grid(row=len(rows) + 1, column=0, columnspan=2,
                        sticky="nsew", pady=(0, 8))

        tk.Label(form, text="Предпросмотр сетки:", bg=theme.SURFACE, fg=theme.MUTED,
                 font=(theme.FONT, 9)).grid(row=len(rows) + 2, column=0,
                                           columnspan=2, sticky="w")
        self.preview = tk.Text(form, height=10, bg=theme.SURFACE, fg=theme.FG,
                               font=(theme.FONT, 9), wrap="word",
                               highlightthickness=1, highlightbackground=theme.BORDER)
        self.preview.grid(row=len(rows) + 3, column=0, columnspan=2, sticky="nsew")
        form.rowconfigure(len(rows) + 3, weight=1)

        RoundedButton(form, "Показать сетку", self._show_bracket,
                      help_key="contest_tournament").grid(
            row=len(rows) + 4, column=0, columnspan=2, sticky="w", pady=(8, 0))
        self._show_bracket()

    def _params(self) -> dict:
        return {
            "name": self.vars["name"].get().strip() or "Кубок Профессионалов",
            "discipline": self.vars["discipline"].get(),
            "format": self.vars["format"].get(),
            "budget": self.vars["budget"].get(),
            "dates": self.vars["dates"].get(),
            "teams": [line.strip() for line in self.teams.get("1.0", "end").splitlines()
                      if line.strip()],
        }

    def _show_bracket(self):
        bracket = tournament.make_bracket(self._params()["teams"], self._params()["format"])
        lines = []
        for round_name, pairs in bracket:
            lines.append(f"[{round_name}]")
            lines += [f"  {a} — {b}" for a, b in pairs]
        total = sum(len(pairs) for _, pairs in bracket)
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", f"Всего матчей: {total}\n\n" + "\n".join(lines))
        self.preview.configure(state="disabled")

    def _build(self):
        try:
            paths = tournament.build_package(
                self._params(), contest_dir("турнир"),
                getattr(self.app, "contest_metrics", None),
            )
        except Exception as exc:
            messagebox.showerror("Модуль А", str(exc))
            return
        self.app.set_status("Модуль А: документы сформированы")
        messagebox.showinfo("Готово", "\n".join(os.path.basename(p) for p in paths.values()))

    def _open_folder(self):
        os.startfile(contest_dir("турнир"))
