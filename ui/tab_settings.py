"""Вкладка настроек лаучера."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from core import browser, steam_detect
from .theme import label_frame


class SettingsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=16)
        self.app = app
        cfg = app.cfg

        ttk.Label(self, text="Настройки", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self, text="Steam API ключ: https://steamcommunity.com/dev/apikey",
                  style="Sub.TLabel").pack(anchor="w", pady=(0, 12))

        frame = label_frame(self, "Основное")
        frame.pack(fill="x")
        self.vars = {
            "steam_path": tk.StringVar(value=cfg["steam_path"]),
            "steam_api_key": tk.StringVar(value=cfg["steam_api_key"]),
            "my_steam_id": tk.StringVar(value=cfg["my_steam_id"]),
            "gsi.port": tk.StringVar(value=str(cfg["gsi"]["port"])),
            "gsi.path": tk.StringVar(value=cfg["gsi"]["path"]),
            "opendota.matches_limit": tk.StringVar(value=str(cfg["opendota"]["matches_limit"])),
            "gsi.autostart": tk.BooleanVar(value=bool(cfg["gsi"]["autostart"])),
        }
        rows = [
            ("Steam.exe", "steam_path"),
            ("Steam Web API ключ", "steam_api_key"),
            ("Мой Steam ID (64)", "my_steam_id"),
            ("GSI порт", "gsi.port"),
            ("GSI путь", "gsi.path"),
            ("Лимит матчей Dota", "opendota.matches_limit"),
        ]
        for i, (label, key) in enumerate(rows):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", pady=4)
            entry = ttk.Entry(frame, textvariable=self.vars[key], width=48)
            if key == "steam_api_key":
                entry.configure(show="*")
            entry.grid(row=i, column=1, sticky="ew", padx=(12, 0), pady=4)
        ttk.Checkbutton(frame, text="Запускать GSI-сервер при старте",
                        variable=self.vars["gsi.autostart"]).grid(row=len(rows), column=1, sticky="w", pady=6)
        frame.columnconfigure(1, weight=1)

        helper = label_frame(self, "Помощь")
        helper.pack(fill="x", pady=(12, 0))
        ttk.Button(helper, text="Найти Steam", command=self._detect_steam).pack(side="left", padx=(0, 6))
        ttk.Button(helper, text="Открыть API-ключ", command=browser.open_api_key).pack(side="left", padx=(0, 6))
        ttk.Button(helper, text="Мой профиль / SteamID", command=browser.open_profile).pack(side="left", padx=(0, 6))
        ttk.Button(helper, text="Аккаунты на этом ПК", command=self._detect_accounts).pack(side="left")

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=(12, 0))
        ttk.Button(buttons, text="Сохранить настройки", command=self._save).pack(side="left")
        ttk.Button(buttons, text="Перезапустить GSI", command=self._restart_gsi).pack(side="left", padx=(8, 0))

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
        lines = [f"{i}. {persona or account} — {sid}" for i, (sid, account, persona) in enumerate(accounts, 1)]
        messagebox.showinfo("Аккаунты на этом ПК", "\n".join(lines))
        if len(accounts) == 1:
            index = 1
        else:
            index = simpledialog.askinteger("Выбор", f"Какой аккаунт использовать? (1-{len(accounts)})",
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
