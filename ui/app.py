"""Главное окно лаучера."""
from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from core import config as config_module
from core import storage
from core import browser, steam_detect
from core.gsi_parser import GSITracker
from core.gsi_server import GSIServer
from core.opendota import fetch_recent
from core.steam_api import fetch_cs2_lifetime, get_player_names
from core.models import Match
from . import theme
from .tab_launcher import LauncherTab
from .tab_live import LiveTab
from .tab_matches import MatchesTab
from .tab_settings import SettingsTab
from .tab_stats import StatsTab
from .tab_teams import TeamsTab


class LauncherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.cfg = config_module.load_config()
        self.matches = storage.load_matches()
        self.team_map = self._build_team_map()
        self._autodetect_steam()
        self._steam_was_started = steam_detect.ensure_steam(self.cfg.get("steam_path", ""))
        self._maybe_open_browser()
        self.gsi_server: GSIServer | None = None
        self.gsi_tracker = GSITracker(
            self.team_map,
            self._on_gsi_match,
            on_players=self._on_live_players,
            my_steam_id=self.cfg.get("my_steam_id", ""),
        )

        self.title("Dota / CS2 Launcher — статистика команд")
        self.geometry("1040x720")
        self.minsize(900, 600)
        theme.setup_theme(self)
        try:
            from core.assets import asset_path
            self.iconbitmap(asset_path("cat_icon.ico"))
        except Exception:
            pass

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=8, pady=8)
        self.notebook = notebook
        self.tabs = {
            "launcher": LauncherTab(notebook, self),
            "live": LiveTab(notebook, self),
            "teams": TeamsTab(notebook, self),
            "matches": MatchesTab(notebook, self),
            "stats": StatsTab(notebook, self),
            "settings": SettingsTab(notebook, self),
        }
        for key, label in [("launcher", "Лаунчер"), ("live", "Живой матч"), ("teams", "Команды"),
                           ("matches", "Матчи"), ("stats", "Статистика"), ("settings", "Настройки")]:
            notebook.add(self.tabs[key], text=label)

        if self._steam_was_started:
            self.tabs["launcher"].set_status("Steam не был запущен — запускаем его автоматически…")

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        if self.cfg["gsi"].get("autostart", True):
            self.restart_gsi()
        self.tabs["matches"].refresh()
        self.tabs["stats"].refresh()
        self._schedule_refresh()

    def _autodetect_steam(self) -> None:
        """Находит Steam сам, если путь не задан или не существует."""
        current = self.cfg.get("steam_path", "")
        if current and os.path.exists(current):
            return
        found = steam_detect.find_steam()
        if found:
            self.cfg["steam_path"] = found
            config_module.save_config(self.cfg)
            self.after(0, lambda: self.tabs["launcher"].set_status(
                f"Steam найден автоматически: {found}"))

    def _maybe_open_browser(self) -> None:
        if self.cfg.get("steam_api_key") or self.cfg.get("first_run_browser_opened"):
            return
        self.cfg["first_run_browser_opened"] = True
        config_module.save_config(self.cfg)
        browser.open_api_key()

    def _on_live_players(self, info: dict) -> None:
        self.after(0, lambda: self.tabs["live"].update_info(info))

    def _build_team_map(self) -> dict:
        result = {}
        for team in self.cfg.get("teams", []):
            name = team.get("name", "")
            for player in team.get("players", []) or []:
                if player:
                    result[str(player).strip()] = name
        return result

    def rebuild_team_map(self) -> None:
        self.team_map = self._build_team_map()
        self.gsi_tracker.team_map = self.team_map

    def save_all(self) -> None:
        config_module.save_config(self.cfg)
        storage.save_matches(self.matches)

    def restart_gsi(self) -> None:
        if self.gsi_server:
            self.gsi_server.stop()
        gsi_cfg = self.cfg["gsi"]
        try:
            self.gsi_server = GSIServer(gsi_cfg["port"], gsi_cfg["path"], self.gsi_tracker.handle)
            self.gsi_server.start()
        except Exception as exc:
            self.gsi_server = None
            messagebox.showerror("GSI", f"Не удалось запустить сервер: {exc}")
        self.tabs["launcher"].refresh()

    def _on_gsi_match(self, match) -> None:
        storage.upsert_match(self.matches, match)
        storage.save_matches(self.matches)

        def finish():
            self._refresh_tabs()
            self.notebook.select(self.tabs["matches"])
            teams = ", ".join(match.teams) or "без команд"
            self.tabs["launcher"].set_status(
                f"Матч CS2 завершён: {match.score} | {match.winner} | {teams}\n"
                f"Статистика сохранена в matches.json"
            )

        self.after(0, finish)

    def fetch_dota(self) -> None:
        steam_id = self.cfg.get("my_steam_id", "")
        if not steam_id:
            messagebox.showinfo("OpenDota", "Укажите ваш Steam ID (64) в Настройках")
            return
        tab = self.tabs["launcher"]
        tab.set_status("Загрузка матчей из OpenDota…")

        def worker():
            try:
                limit = int(self.cfg["opendota"].get("matches_limit", 20))
                found = fetch_recent(str(steam_id), self.team_map, limit)
                for match in found:
                    storage.upsert_match(self.matches, match)
                storage.save_matches(self.matches)
                self.after(0, lambda: tab.set_status(f"Загружено матчей: {len(found)}"))
                self.after(0, self._refresh_tabs)
            except Exception as exc:
                self.after(0, lambda: tab.set_status(f"Ошибка OpenDota: {exc}"))

        threading.Thread(target=worker, daemon=True).start()

    def fetch_cs2_steam(self) -> None:
        """Подтягивает пожизненную статистику CS2 через Steam Web API."""
        cfg = self.cfg
        tab = self.tabs["launcher"]
        if not cfg.get("steam_api_key") or not cfg.get("my_steam_id"):
            messagebox.showinfo("Steam API", "Укажите API-ключ и Steam ID в Настройках")
            return
        tab.set_status("Загрузка статистики CS2 из Steam API…")

        def worker():
            try:
                sid = str(cfg["my_steam_id"])
                stats = fetch_cs2_lifetime(cfg["steam_api_key"], sid, cfg["cs2_app_id"])
                stats.name = get_player_names(cfg["steam_api_key"], [sid]).get(sid, "")
                stats.team = self.team_map.get(sid, "")
                match = Match(
                    id=f"cs2_lifetime_{sid}",
                    game="cs2",
                    date="Пожизненная статистика",
                    map_or_hero="CS2",
                    teams=[stats.team] if stats.team else [],
                    players=[stats],
                    source="steam",
                )
                storage.upsert_match(self.matches, match)
                storage.save_matches(self.matches)
                self.after(0, lambda: tab.set_status(
                    f"CS2 (Steam): {stats.kills} убийств, {stats.deaths} смертей, HS {stats.hs_percent}%"
                ))
                self.after(0, self._refresh_tabs)
            except Exception as exc:
                self.after(0, lambda: tab.set_status(f"Ошибка Steam API: {exc}"))

        threading.Thread(target=worker, daemon=True).start()

    def _refresh_tabs(self) -> None:
        self.tabs["matches"].refresh()
        self.tabs["stats"].refresh()
        self.tabs["launcher"].refresh()

    def _schedule_refresh(self) -> None:
        seconds = int(self.cfg.get("ui", {}).get("refresh_seconds", 30)) * 1000
        self.after(max(5000, seconds), self._on_tick)

    def _on_tick(self) -> None:
        self._refresh_tabs()
        self._schedule_refresh()

    def run(self) -> None:
        self.mainloop()

    def _on_close(self) -> None:
        self.save_all()
        if self.gsi_server:
            self.gsi_server.stop()
        self.destroy()
