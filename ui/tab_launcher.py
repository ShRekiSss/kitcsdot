"""Вкладка запуска игр и быстрых действий."""
from __future__ import annotations

import os
import tkinter as tk
from tkinter import messagebox, ttk

from core.assets import asset_path
from core.game_launcher import cs2_cfg_dir, launch_game
from core.gsi_server import GSIServer
from .theme import label_frame


class LauncherTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=16)
        self.app = app

        try:
            self.banner = tk.PhotoImage(file=asset_path("cat_banner.png"))
            ttk.Label(self, image=self.banner).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        except Exception:
            pass
        title = ttk.Label(self, text="🐱  Лаунчер статистики Dota 2 / CS2", style="Title.TLabel")
        title.grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Label(self, text="Запуск игр, обновление статистики и локальный приёмник GSI",
                  style="Sub.TLabel").grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 16))

        games = label_frame(self, "Запуск")
        games.grid(row=3, column=0, sticky="nsew", padx=(0, 12))
        ttk.Button(games, text="▶  Запустить Dota 2", command=self._launch_dota, width=26).pack(pady=6, fill="x")
        ttk.Button(games, text="▶  Запустить CS2", command=self._launch_cs2, width=26).pack(pady=6, fill="x")
        ttk.Button(games, text="Открыть папку Steam", command=self._open_steam, width=26).pack(pady=6, fill="x")

        actions = label_frame(self, "Статистика")
        actions.grid(row=3, column=1, sticky="nsew")
        ttk.Button(actions, text="⟳  Обновить Dota (OpenDota)", command=self._fetch_dota, width=28).pack(pady=6, fill="x")
        ttk.Button(actions, text="⟳  Обновить CS2 (Steam API)", command=self._fetch_cs2, width=28).pack(pady=6, fill="x")
        ttk.Button(actions, text="📄  Установить GSI-конфиг для CS2", command=self._install_gsi, width=28).pack(pady=6, fill="x")
        ttk.Button(actions, text="💾  Сохранить всё", command=self.app.save_all, width=28).pack(pady=6, fill="x")

        status = label_frame(self, "Статус")
        status.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.status_var = tk.StringVar(value="Готово.")
        ttk.Label(status, textvariable=self.status_var, wraplength=560, justify="left").pack(anchor="w")
        self.gsi_var = tk.StringVar(value="GSI: выключен")
        ttk.Label(status, textvariable=self.gsi_var, style="Sub.TLabel").pack(anchor="w", pady=(4, 0))

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(3, weight=0)

    def set_status(self, text: str) -> None:
        self.status_var.set(text)

    def refresh(self) -> None:
        server = self.app.gsi_server
        self.gsi_var.set(
            f"GSI: слушаем 127.0.0.1:{server.port}{server.path}" if server and server._httpd
            else "GSI: выключен (включите в Настройках)"
        )

    def _launch_dota(self):
        cfg = self.app.cfg
        if launch_game(cfg["steam_path"], cfg["dota_app_id"]):
            self.set_status("Dota 2 запускается…")
        else:
            messagebox.showerror("Ошибка", f"Не найден Steam: {cfg['steam_path']}")

    def _launch_cs2(self):
        cfg = self.app.cfg
        if launch_game(cfg["steam_path"], cfg["cs2_app_id"]):
            self.set_status("CS2 запускается…")
        else:
            messagebox.showerror("Ошибка", f"Не найден Steam: {cfg['steam_path']}")

    def _open_steam(self):
        path = self.app.cfg["steam_path"]
        if os.path.exists(path):
            os.startfile(os.path.dirname(path))
        else:
            messagebox.showerror("Ошибка", "Путь к Steam не найден")

    def _fetch_dota(self):
        self.app.fetch_dota()

    def _fetch_cs2(self):
        self.app.fetch_cs2_steam()

    def _install_gsi(self):
        cfg = self.app.cfg
        try:
            target = GSIServer.write_cfg(
                cs2_cfg_dir(cfg["steam_path"]), cfg["gsi"]["port"], cfg["gsi"]["path"]
            )
            self.set_status(f"GSI-конфиг установлен: {target}\nПерезапустите CS2, если игра уже открыта.")
            messagebox.showinfo("Готово", f"Файл создан:\n{target}\n\nПерезапустите CS2.")
        except Exception as exc:
            messagebox.showerror("Ошибка", str(exc))
