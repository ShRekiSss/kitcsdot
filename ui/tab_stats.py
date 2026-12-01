"""Вкладка сводной статистики и личных встреч команд."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.analyzer import head_to_head, team_summaries
from .theme import label_frame


class StatsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=16)
        self.app = app

        ttk.Label(self, text="Статистика команд", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self, text="Только матчи, где участвуют две и более настроенных команды",
                  style="Sub.TLabel").pack(anchor="w", pady=(0, 12))

        summary = label_frame(self, "Сводка")
        summary.pack(fill="both", expand=True)
        cols = ("team", "matches", "wins", "losses", "winrate", "kd", "kills", "damage")
        self.tree = ttk.Treeview(summary, columns=cols, show="headings", height=10)
        heads = {
            "team": ("Команда", 160), "matches": ("Матчей", 70), "wins": ("Побед", 70),
            "losses": ("Поражений", 90), "winrate": ("Winrate %", 90), "kd": ("KDA", 60),
            "kills": ("Убийств", 80), "damage": ("Урон", 90),
        }
        for col, (text, width) in heads.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)

        h2h = label_frame(self, "Личная встреча")
        h2h.pack(fill="x", pady=(12, 0))
        self.team_a = tk.StringVar()
        self.team_b = tk.StringVar()
        self.combo_a = ttk.Combobox(h2h, textvariable=self.team_a, width=18)
        self.combo_b = ttk.Combobox(h2h, textvariable=self.team_b, width=18)
        self.combo_a.pack(side="left", padx=(0, 6))
        ttk.Label(h2h, text="против").pack(side="left", padx=(0, 6))
        self.combo_b.pack(side="left", padx=(0, 6))
        ttk.Button(h2h, text="Показать", command=self._show_h2h).pack(side="left", padx=(0, 8))
        self.h2h_var = tk.StringVar(value="Выберите две команды")
        ttk.Label(h2h, textvariable=self.h2h_var).pack(side="left")

        ttk.Button(self, text="Обновить", command=self.refresh).pack(anchor="e", pady=(10, 0))

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        summaries = team_summaries(self.app.matches)
        for s in sorted(summaries.values(), key=lambda s: (-s.wins, s.name)):
            self.tree.insert("", "end", values=(
                s.name, s.matches, s.wins, s.losses, s.winrate, s.kd, s.kills, s.damage,
            ))
        names = [t.get("name", "") for t in self.app.cfg.get("teams", [])] or list(summaries)
        self.combo_a["values"] = names
        self.combo_b["values"] = names
        if names and not self.team_a.get():
            self.team_a.set(names[0])
        if len(names) > 1 and not self.team_b.get():
            self.team_b.set(names[1])

    def _show_h2h(self):
        a, b = self.team_a.get(), self.team_b.get()
        if not a or not b:
            return
        result = head_to_head(self.app.matches, a, b)
        wins = result["wins"]
        self.h2h_var.set(
            f"{a}: {wins[a]} побед | {b}: {wins[b]} побед | всего матчей: {result['total']}"
        )
