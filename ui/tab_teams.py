"""Вкладка управления командами и составом."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from .theme import label_frame


class TeamsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=16)
        self.app = app

        ttk.Label(self, text="Команды и игроки", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self, text="Steam ID игроков используются для определения команды в матчах",
                  style="Sub.TLabel").pack(anchor="w", pady=(0, 12))

        tree_frame = label_frame(self, "Составы")
        tree_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tree_frame, columns=("team", "player"), show="headings", height=14)
        self.tree.heading("team", text="Команда")
        self.tree.heading("player", text="Steam ID игрока")
        self.tree.column("team", width=220)
        self.tree.column("player", width=360)
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)

        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=(12, 0))
        ttk.Button(controls, text="Добавить команду", command=self._add_team).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Добавить игрока", command=self._add_player).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Удалить выбранное", command=self._remove).pack(side="left", padx=(0, 8))
        ttk.Button(controls, text="Сохранить", command=self._save).pack(side="left")

        self._render()

    def _render(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for team in self.app.cfg.get("teams", []):
            name = team.get("name", "")
            players = team.get("players", []) or [""]
            for i, player in enumerate(players):
                self.tree.insert("", "end", values=(name if i == 0 else "", player), tags=(name, i))

    def _add_team(self):
        name = simpledialog.askstring("Новая команда", "Название команды:", parent=self)
        if name:
            self.app.cfg.setdefault("teams", []).append({"name": name, "players": []})
            self._render()

    def _add_player(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Выбор", "Сначала выберите строку команды")
            return
        team_name = self.tree.item(selection[0], "values")[0]
        if not team_name:
            messagebox.showinfo("Выбор", "Выберите строку с названием команды")
            return
        sid = simpledialog.askstring("Игрок", "Steam ID игрока (64-битный):", parent=self)
        if sid:
            for team in self.app.cfg["teams"]:
                if team["name"] == team_name:
                    team.setdefault("players", []).append(sid.strip())
                    break
            self._render()

    def _remove(self):
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        team_name, player = values[0], values[1]
        for team in self.app.cfg["teams"]:
            if team["name"] == team_name:
                if player and player in team.get("players", []):
                    team["players"].remove(player)
                else:
                    self.app.cfg["teams"].remove(team)
                break
        self._render()

    def _save(self):
        self.app.save_all()
        self.app.rebuild_team_map()
        messagebox.showinfo("Готово", "Команды сохранены")

    def refresh(self):
        self._render()
