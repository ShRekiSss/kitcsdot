"""Вкладка «Живой матч»: подключённые игроки из GSI CS2."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .theme import label_frame


class LiveTab(ttk.Frame):
    COLS = ("mark", "name", "team", "side", "kills", "deaths", "assists", "damage", "sid")

    def __init__(self, parent, app):
        super().__init__(parent, padding=16)
        self.app = app

        ttk.Label(self, text="Живой матч CS2", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self, text="Данные приходят из CS2 через GSI. Матч сохраняется автоматически после gameover.",
                  style="Sub.TLabel").pack(anchor="w", pady=(0, 12))

        self.info_var = tk.StringVar(value="Нет активного матча. Запустите CS2 с установленным GSI-конфигом.")
        ttk.Label(self, textvariable=self.info_var, wraplength=900, justify="left").pack(anchor="w", pady=(0, 10))

        frame = label_frame(self, "Подключённые игроки")
        frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame, columns=self.COLS, show="headings", height=14)
        heads = {
            "mark": ("", 90), "name": ("Игрок", 170), "team": ("Команда", 130),
            "side": ("Сторона", 70), "kills": ("K", 45), "deaths": ("D", 45),
            "assists": ("A", 45), "damage": ("Урон", 70), "sid": ("Steam ID", 210),
        }
        for col, (text, width) in heads.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)

    def update_info(self, info: dict) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        players = info.get("players", [])
        self.info_var.set(
            f"{info.get('map', '—')} | {info.get('mode', '')} | "
            f"счёт {info.get('ct', 0)}:{info.get('t', 0)} | раунд {info.get('round', 0)} | "
            f"фаза {info.get('phase', '')} | игроков онлайн: {len(players)}"
        )
        for p in players:
            mark = "Я" if p.get("me") else (p.get("team") or "—")
            self.tree.insert("", "end", values=(
                mark, p.get("name", ""), p.get("team", ""), p.get("side", ""),
                p.get("kills", 0), p.get("deaths", 0), p.get("assists", 0),
                p.get("damage", 0), p.get("steam_id", ""),
            ))
