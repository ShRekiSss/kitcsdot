"""Вкладка истории матчей и полной статистики игроков."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.analyzer import format_duration
from .components import DarkCombo
from .theme import GREEN, RED, label_frame


class MatchesTab(ttk.Frame):
    COLUMNS = ("date", "game", "teams", "score", "winner", "duration", "source")

    def __init__(self, parent, app):
        super().__init__(parent, padding=16)
        self.app = app

        header = ttk.Frame(self)
        header.pack(fill="x")
        self.filter_var = tk.StringVar(value="Все")
        ttk.Label(header, text="Игра:").pack(side="left", padx=(0, 6))
        combo = DarkCombo(header, self.filter_var,
                          ["Все", "dota", "cs2", "manual"], width=10,
                          command=lambda _v: self.refresh())
        combo.pack(side="left")

        top = label_frame(self, "Матчи")
        top.pack(fill="both", expand=True, pady=(12, 0))
        self.tree = ttk.Treeview(top, columns=self.COLUMNS, show="headings", height=12)
        headings = {
            "date": ("Дата", 130), "game": ("Игра", 70), "teams": ("Команды", 220),
            "score": ("Счёт", 90), "winner": ("Победитель", 100),
            "duration": ("Время", 70), "source": ("Источник", 90),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(top, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.tag_configure("win", foreground=GREEN)
        self.tree.tag_configure("loss", foreground=RED)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        bottom = label_frame(self, "Статистика игроков выбранного матча")
        bottom.pack(fill="both", expand=True, pady=(12, 0))
        pwrap = ttk.Frame(bottom)
        pwrap.pack(fill="both", expand=True)
        pcols = ("name", "team", "hero", "kda", "kills", "deaths", "assists", "damage", "gpm", "xpm", "adr", "hs", "weapon", "win", "sid")
        self.ptree = ttk.Treeview(pwrap, columns=pcols, show="headings", height=10)
        pheads = {
            "name": ("Игрок", 150), "team": ("Команда", 110), "hero": ("Герой/оружие", 120),
            "kda": ("KDA", 60), "kills": ("K", 45), "deaths": ("D", 45), "assists": ("A", 45),
            "damage": ("Урон", 70), "gpm": ("GPM", 55), "xpm": ("XPM", 55),
            "adr": ("ADR", 55), "hs": ("HS%", 50), "weapon": ("Оружие", 120), "win": ("Победа", 60),
            "sid": ("Steam ID", 190),
        }
        for col, (text, width) in pheads.items():
            self.ptree.heading(col, text=text)
            self.ptree.column(col, width=width, anchor="w")
        self.ptree.tag_configure("win", foreground=GREEN)
        self.ptree.tag_configure("loss", foreground=RED)
        hscroll = ttk.Scrollbar(pwrap, orient="horizontal", command=self.ptree.xview)
        self.ptree.configure(xscrollcommand=hscroll.set)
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
