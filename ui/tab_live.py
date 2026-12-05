"""Вкладка живого матча: подключённые игроки из GSI CS2."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from . import theme
from .widgets import RoundedFrame, SectionCard


class LiveTab(tk.Frame):
    COLS = ("mark", "name", "team", "side", "kills", "deaths", "assists", "damage", "adr", "sid")

    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        banner = RoundedFrame(self, radius=14, height=64)
        banner.pack(fill="x", pady=(0, 12))
        self.info_var = tk.StringVar(
            value="Нет активного матча. Запустите CS2 с подключённым GSI-сервером."
        )
        from . import help as help_ui
        info_label = tk.Label(banner.body, textvariable=self.info_var, bg=theme.SURFACE,
                              fg=theme.FG, font=(theme.FONT, 10), anchor="w", justify="left",
                              wraplength=860)
        info_label.pack(fill="x", padx=18, pady=16)
        help_ui.attach(info_label, "live_banner")

        card = SectionCard(self, "Подключённые игроки", help_key="live_players")
        card.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(card.content, columns=self.COLS, show="headings", height=14)
        heads = {
            "mark": ("", 90), "name": ("Игрок", 170), "team": ("Команда", 130),
            "side": ("Сторона", 85), "kills": ("K", 45), "deaths": ("D", 45),
            "assists": ("A", 45), "damage": ("Урон", 70), "adr": ("ADR", 55),
            "sid": ("Steam ID", 210),
        }
        for col, (text, width) in heads.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(card.content, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)

    def update_info(self, info: dict) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        players = info.get("players", [])
        self.info_var.set(
            f"{info.get('map', '—')} | {info.get('mode', '')} | "
            f"Счёт {info.get('ct', 0)}:{info.get('t', 0)} | Раунд {info.get('round', 0)} | "
            f"Фаза {info.get('phase', '')} | Подключено игроков: {len(players)}"
        )
        for p in players:
            mark = "Вы" if p.get("me") else (p.get("team") or "—")
            self.tree.insert("", "end", values=(
                mark, p.get("name", ""), p.get("team", ""), p.get("side", ""),
                p.get("kills", 0), p.get("deaths", 0), p.get("assists", 0),
                p.get("damage", 0), p.get("adr", 0), p.get("steam_id", ""),
            ))
