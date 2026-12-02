"""Вкладка настроек: Steam, API и GSI."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from core import browser, steam_detect
from . import theme
from .widgets import RoundedButton, SectionCard


class SettingsTab(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        cfg = app.cfg

        bar = tk.Frame(self, bg=theme.BG)
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        RoundedButton(bar, "Сохранить настройки", self._save, "accent").pack(side="left")
        RoundedButton(bar, "Перезапустить GSI", self._restart_gsi).pack(side="left", padx=(8, 0))

        card = SectionCard(self, "Подключение",
                           "Steam Web API ключ: steamcommunity.com/dev/apikey")
        card.pack(fill="both", expand=True, pady=(0, 12))

        self.vars = {
            "steam_path": tk.StringVar(value=cfg["steam_path"]),
            "steam_api_key": tk.StringVar(value=cfg["steam_api_key"]),
            "my_steam_id": tk.StringVar(value=cfg["my_steam_id"]),
            "gsi.port": tk.StringVar(value=str(cfg["gsi"]["port"])),
            "gsi.path": tk.StringVar(value=cfg["gsi"]["path"]),
            "opendota.matches_limit": tk.StringVar(value=str(cfg["opendota"]["matches_limit"])),
            "gsi.autostart": tk.BooleanVar(value=bool(cfg["gsi"]["autostart"])),
        }
        form = card.content
        rows = [
            ("Steam.exe", "steam_path"),
            ("Steam Web API ключ", "steam_api_key"),
            ("Ваш Steam ID (64)", "my_steam_id"),
            ("GSI порт", "gsi.port"),
            ("GSI путь", "gsi.path"),
            ("Лимит матчей Dota", "opendota.matches_limit"),
        ]
        for i, (label, key) in enumerate(rows):
            tk.Label(form, text=label, bg=theme.SURFACE, fg=theme.MUTED,
                     font=(theme.FONT, 9), anchor="w").grid(row=i, column=0,
                                                            sticky="w", pady=7)
            entry = ttk.Entry(form, textvariable=self.vars[key], width=52)
            if key == "steam_api_key":
                entry.configure(show="•")
            entry.grid(row=i, column=1, sticky="ew", padx=(16, 0), pady=7)
        ttk.Checkbutton(form, text="Запускать GSI-сервер при старте",
                        variable=self.vars["gsi.autostart"]).grid(
            row=len(rows), column=1, sticky="w", pady=(10, 0))
        form.columnconfigure(1, weight=1)

        helper = SectionCard(self, "Помощь", height=136)
        helper.pack(fill="x")
        hrow = tk.Frame(helper.content, bg=theme.SURFACE)
        hrow.pack(fill="x")
        RoundedButton(hrow, "Найти Steam", self._detect_steam).pack(side="left")
        RoundedButton(hrow, "Открыть API-ключ", browser.open_api_key).pack(side="left", padx=(8, 0))
        RoundedButton(hrow, "Мой профиль / SteamID", browser.open_profile).pack(side="left", padx=(8, 0))
        RoundedButton(hrow, "Найти аккаунты Steam", self._detect_accounts).pack(side="left", padx=(8, 0))

    def _detect_steam(self):
        found = steam_detect.find_steam()
        if found:
            self.vars["steam_path"].set(found)
            self.app.cfg["steam_path"] = found
            self.app.save_all()
            messagebox.showinfo("Steam", f"Найден: {found}")
        else:
            messagebox.showwarning("Steam", "Steam не найден. Укажите путь вручную.")

    def _detect_accounts(self):
        accounts = steam_detect.local_accounts(self.vars["steam_path"].get())
        if not accounts:
            messagebox.showinfo("Аккаунты", "Локальные аккаунты не найдены (loginusers.vdf).")
            return
        lines = [f"{i}. {persona or account} — {sid}"
                 for i, (sid, account, persona) in enumerate(accounts, 1)]
        messagebox.showinfo("Аккаунты Steam", "\n".join(lines))
        if len(accounts) == 1:
            index = 1
        else:
            index = simpledialog.askinteger(
                "Выбор", f"Введите номер аккаунта (1-{len(accounts)})",
                parent=self, minvalue=1, maxvalue=len(accounts))
        if index:
            self.vars["my_steam_id"].set(accounts[index - 1][0])

    def _save(self):
        cfg = self.app.cfg
        cfg["steam_path"] = self.vars["steam_path"].get()
        cfg["steam_api_key"] = self.vars["steam_api_key"].get()
        cfg["my_steam_id"] = self.vars["my_steam_id"].get()
        cfg["gsi"]["port"] = int(self.vars["gsi.port"].get() or 33000)
        cfg["gsi"]["path"] = self.vars["gsi.path"].get() or "/cs2"
        cfg["opendota"]["matches_limit"] = int(self.vars["opendota.matches_limit"].get() or 20)
        cfg["gsi"]["autostart"] = bool(self.vars["gsi.autostart"].get())
        self.app.gsi_tracker.my_steam_id = cfg["my_steam_id"]
        self.app.rebuild_team_map()
        self.app.save_all()
        messagebox.showinfo("Готово", "Настройки сохранены")

    def _restart_gsi(self):
        self._save()
        self.app.restart_gsi()
        messagebox.showinfo("Готово", "GSI-сервер перезапущен")
