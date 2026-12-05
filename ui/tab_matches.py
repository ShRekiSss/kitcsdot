"""Вкладка истории матчей и подробной статистики игроков."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.analyzer import format_duration
from . import help as help_ui
from . import theme
from .components import DarkCombo
from .widgets import SectionCard


class MatchesTab(tk.Frame):
    COLUMNS = ("date", "game", "teams", "score", "winner", "duration", "source")

    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        top = SectionCard(self, "Матчи", help_key="matches_table")
        top.pack(fill="both", expand=True, pady=(0, 12))
        self.filter_var = tk.StringVar(value="Все")
        combo = DarkCombo(top.head, self.filter_var,
                          ["Все", "dota", "cs2", "manual"], width=10,
                          command=lambda _v: self.refresh())
        help_ui.attach(combo, "matches_table")
        combo.pack(side="right")
        tk.Label(top.head, text="Игра:", bg=theme.SURFACE, fg=theme.MUTED,
                 font=(theme.FONT, 9)).pack(side="right", padx=(0, 6))

        self.tree = ttk.Treeview(top.content, columns=self.COLUMNS,
                                 show="headings", height=10)
        headings = {
            "date": ("Дата", 130), "game": ("Игра", 70), "teams": ("Команды", 220),
            "score": ("Счёт", 90), "winner": ("Победитель", 100),
            "duration": ("Длительность", 100), "source": ("Источник", 100),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(top.content, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.tag_configure("win", foreground=theme.GREEN)
        self.tree.tag_configure("loss", foreground=theme.RED)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        bottom = SectionCard(self, "Статистика игроков выбранного матча",
                             help_key="matches_players")
        bottom.pack(fill="both", expand=True)
        pwrap = tk.Frame(bottom.content, bg=theme.SURFACE)
        pwrap.pack(fill="both", expand=True)
        pcols = ("name", "team", "hero", "kda", "kills", "deaths", "assists",
                 "damage", "gpm", "xpm", "adr", "hs", "weapon", "win", "sid")
        self.ptree = ttk.Treeview(pwrap, columns=pcols, show="headings", height=8)
        pheads = {
            "name": ("Игрок", 150), "team": ("Команда", 110), "hero": ("Герой/Карта", 120),
            "kda": ("KDA", 60), "kills": ("K", 45), "deaths": ("D", 45), "assists": ("A", 45),
            "damage": ("Урон", 70), "gpm": ("GPM", 55), "xpm": ("XPM", 55),
            "adr": ("ADR", 55), "hs": ("HS%", 50), "weapon": ("Оружие", 120),
            "win": ("Победа", 80), "sid": ("Steam ID", 190),
        }
        for col, (text, width) in pheads.items():
            self.ptree.heading(col, text=text)
            self.ptree.column(col, width=width, anchor="w", stretch=False)
        self.ptree.tag_configure("win", foreground=theme.GREEN)
        self.ptree.tag_configure("loss", foreground=theme.RED)
        vscroll = ttk.Scrollbar(pwrap, orient="vertical", command=self.ptree.yview)
        hscroll = ttk.Scrollbar(pwrap, orient="horizontal", command=self.ptree.xview)
        self.ptree.configure(yscrollcommand=vscroll.set, xscrollcommand=hscroll.set)
        vscroll.pack(side="right", fill="y")
        hscroll.pack(side="bottom", fill="x")
        self.ptree.pack(side="top", fill="both", expand=True)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for item in self.ptree.get_children():
            self.ptree.delete(item)
        filt = self.filter_var.get()
        matches = sorted(self.app.matches, key=lambda m: m.date, reverse=True)
        for match in matches:
            if filt != "Все" and match.game != filt:
                continue
            tag = "win" if match.winner in match.teams else "loss"
            self.tree.insert("", "end", iid=match.id, tags=(tag,), values=(
                match.date, match.game, ", ".join(match.teams), match.score,
                match.winner, format_duration(match.duration_sec), match.source,
            ))

    def _on_select(self, _event=None):
        for item in self.ptree.get_children():
            self.ptree.delete(item)
        selection = self.tree.selection()
        if not selection:
            return
        match = next((m for m in self.app.matches if m.id == selection[0]), None)
        if not match:
            return
        for p in match.players:
            self.ptree.insert("", "end", tags=("win" if p.won else "loss",), values=(
                p.name, p.team, p.hero, p.kda, p.kills, p.deaths, p.assists,
                p.damage, p.gpm, p.xpm, p.adr, p.hs_percent, p.weapon,
                "Да" if p.won else "Нет", p.steam_id,
            ))
