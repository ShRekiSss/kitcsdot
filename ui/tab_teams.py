"""Вкладка управления командами и составом."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from . import theme
from .widgets import RoundedButton, SectionCard


class TeamsTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        RoundedButton(bar, "Добавить команду", self._add_team, "accent").pack(side="left")
        RoundedButton(bar, "Добавить игрока", self._add_player).pack(side="left", padx=(8, 0))
        RoundedButton(bar, "Удалить выбранное", self._remove, "danger").pack(side="left", padx=(8, 0))
        RoundedButton(bar, "Сохранить", self._save, "accent").pack(side="right")

        card = SectionCard(self, "Составы команд",
                           "двойной клик — добавить игрока", help_key="teams_table")
        card.pack(fill="both", expand=True)

        table = tk.Frame(card.content, bg=theme.SURFACE)
        table.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table, columns=("team", "player"),
                                 show="headings", height=14)
        self.tree.heading("team", text="Команда")
        self.tree.heading("player", text="Steam ID игрока")
        self.tree.column("team", width=240, anchor="w")
        self.tree.column("player", width=420, anchor="w")
        self.tree.pack(fill="both", expand=True, side="left")
        scroll = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.bind("<Double-1>", lambda _e: self._add_player())

        self._render()

    def _render(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for team in self.app.cfg.get("teams", []):
            name = team.get("name", "")
            players = team.get("players", []) or [""]
            for i, player in enumerate(players):
                self.tree.insert("", "end", values=(name if i == 0 else "", player),
                                 tags=(name, i))

    def _add_team(self):
        name = simpledialog.askstring("Команды", "Название команды:", parent=self)
        if name:
            self.app.cfg.setdefault("teams", []).append({"name": name, "players": []})
            self._render()

    def _add_player(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Подсказка", "Выберите строку команды")
            return
        team_name = self.tree.item(selection[0], "values")[0]
        if not team_name:
            messagebox.showinfo("Подсказка", "Выберите строку с названием команды")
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
