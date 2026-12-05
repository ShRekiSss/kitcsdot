"""Вкладка статистики и личных встреч: сводка команд."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.analyzer import head_to_head, team_summaries
from . import theme
from .components import DarkCombo
from .widgets import RoundedButton, SectionCard


class StatsTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        summary = SectionCard(self, "Сводка команд", help_key="stats_summary")
        summary.pack(fill="both", expand=True, pady=(0, 12))
        cols = ("team", "matches", "wins", "losses", "winrate", "kd", "kills", "damage")
        self.tree = ttk.Treeview(summary.content, columns=cols, show="headings", height=10)
        heads = {
            "team": ("Команда", 180), "matches": ("Матчи", 80), "wins": ("Победы", 80),
            "losses": ("Поражения", 100), "winrate": ("Winrate %", 100), "kd": ("KDA", 70),
            "kills": ("Убийства", 90), "damage": ("Урон", 100),
        }
        for col, (text, width) in heads.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)

        h2h = SectionCard(self, "Личные встречи", height=176, help_key="stats_h2h")
        h2h.pack(fill="x")
        row = tk.Frame(h2h.content, bg=theme.SURFACE)
        row.pack(fill="x")
        self.team_a = tk.StringVar()
        self.team_b = tk.StringVar()
        self.combo_a = DarkCombo(row, self.team_a, [], width=18)
        self.combo_b = DarkCombo(row, self.team_b, [], width=18)
        self.combo_a.pack(side="left")
        tk.Label(row, text="против", bg=theme.SURFACE, fg=theme.MUTED,
                 font=(theme.FONT, 9)).pack(side="left", padx=10)
        self.combo_b.pack(side="left")
        RoundedButton(row, "Показать", self._show_h2h, "accent",
                      help_key="stats_h2h").pack(side="left", padx=(12, 0))
        self.h2h_var = tk.StringVar(value="Выберите две команды")
        tk.Label(h2h.content, textvariable=self.h2h_var, bg=theme.SURFACE,
                 fg=theme.MUTED, font=(theme.FONT, 9)).pack(anchor="w", pady=(10, 0))

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        summaries = team_summaries(self.app.matches)
        for s in sorted(summaries.values(), key=lambda s: (-s.wins, s.name)):
            self.tree.insert("", "end", values=(
                s.name, s.matches, s.wins, s.losses, s.winrate, s.kd, s.kills, s.damage,
            ))
        names = [t.get("name", "") for t in self.app.cfg.get("teams", [])] or list(summaries)
        self.combo_a.set_values(names)
        self.combo_b.set_values(names)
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
            f"{a}: {wins[a]} побед  |  {b}: {wins[b]} побед  |  всего матчей: {result['total']}"
        )
