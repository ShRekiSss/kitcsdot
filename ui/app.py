"""Главное окно kitcsdot: сайдбар, хедер и страницы."""
from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from core import browser, steam_detect, storage
from core import config as config_module
from core.assets import asset_path
from core.game_launcher import launch_game
from core.gsi_parser import GSITracker
from core.gsi_server import GSIServer
from core.models import Match
from core.opendota import fetch_recent
from core.steam_api import fetch_cs2_lifetime, get_player_names
from . import theme
from .page_dashboard import DashboardPage
from .widgets import NavItem, RoundedButton
from .tab_live import LiveTab
from .tab_matches import MatchesTab
from .tab_settings import SettingsTab
from .tab_stats import StatsTab
from .tab_teams import TeamsTab

PAGES = [
    ("dashboard", "Обзор", "Сводка по командам и последним матчам"),
    ("live", "Живой матч", "Подключённые игроки CS2 в реальном времени"),
    ("teams", "Команды", "Составы и привязка Steam ID"),
    ("matches", "Матчи", "История и полная статистика игроков"),
    ("stats", "Статистика", "Winrate команд и личные встречи"),
    ("settings", "Настройки", "Steam, API и GSI"),
]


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

        self.title("kitcsdot")
        self.geometry("1180x780")
        self.minsize(1020, 660)
        theme.setup_theme(self)
        try:
            self.iconbitmap(asset_path("cat_icon.ico"))
        except Exception:
            pass

        self._build_shell()
        if self._steam_was_started:
            self.set_status("Steam не был запущен — запускаем автоматически…")
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        if self.cfg["gsi"].get("autostart", True):
            self.restart_gsi()
        self.show_page("dashboard")
        self._schedule_refresh()

    def _build_shell(self) -> None:
        root = tk.Frame(self, bg=theme.BG)
        root.pack(fill="both", expand=True)

        sidebar = tk.Frame(root, bg=theme.SIDEBAR, width=232)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self._build_brand(sidebar)

        icons = {"dashboard": "▦", "live": "◉", "teams": "◇",
                 "matches": "≡", "stats": "▤", "settings": "⚙"}
        self.nav_buttons = {}
        for key, label, _ in PAGES:
            item = NavItem(sidebar, icons.get(key, "•"), label,
                           command=lambda k=key: self.show_page(k))
            item.pack(fill="x", padx=11, pady=1)
            self.nav_buttons[key] = item

        self.sidebar_status = tk.Label(sidebar, text="GSI: выключен", bg=theme.SIDEBAR,
                                       fg=theme.MUTED, font=(theme.FONT, 8), anchor="w")
        self.sidebar_status.pack(side="bottom", fill="x", padx=18, pady=(0, 8))
        tk.Label(sidebar, text="v0.1 beta", bg=theme.SIDEBAR, fg="#4a5066",
                 font=(theme.FONT, 8), anchor="w").pack(side="bottom", fill="x", padx=18, pady=(0, 14))

        main = tk.Frame(root, bg=theme.BG)
        main.pack(side="left", fill="both", expand=True)
        header = tk.Frame(main, bg=theme.BG)
        header.pack(fill="x", padx=26, pady=(20, 0))
        titles = tk.Frame(header, bg=theme.BG)
        titles.pack(side="left")
        self.page_title = tk.Label(titles, text="", bg=theme.BG, fg=theme.FG,
                                   font=(theme.FONT, 20, "bold"), anchor="w")
        self.page_title.pack(anchor="w")
        self.page_sub = tk.Label(titles, text="", bg=theme.BG, fg=theme.MUTED,
                                 font=(theme.FONT, 9), anchor="w")
        self.page_sub.pack(anchor="w", pady=(2, 0))
        self.header_pill = tk.Label(header, text="  GSI: —  ", bg=theme.ELEVATED,
                                    fg=theme.MUTED, font=(theme.FONT, 8, "bold"), pady=6)
        self.header_pill.pack(side="right", padx=(10, 0))
        RoundedButton(header, "⟳  Обновить", self._refresh_tabs, "ghost",
                      height=34).pack(side="right")

        tk.Frame(main, bg=theme.BORDER, height=1).pack(fill="x", padx=26, pady=(14, 0))
        self.content = tk.Frame(main, bg=theme.BG)
        self.content.pack(fill="both", expand=True, padx=26, pady=16)

        self.pages = {
            "dashboard": DashboardPage(self.content, self),
            "live": LiveTab(self.content, self),
            "teams": TeamsTab(self.content, self),
            "matches": MatchesTab(self.content, self),
            "stats": StatsTab(self.content, self),
            "settings": SettingsTab(self.content, self),
        }

    def _build_brand(self, parent) -> None:
        brand = tk.Frame(parent, bg=theme.SIDEBAR)
        brand.pack(fill="x", padx=18, pady=(22, 18))
        try:
            self.brand_icon = tk.PhotoImage(file=asset_path("cat_icon.png")).subsample(4)
            tk.Label(brand, image=self.brand_icon, bg=theme.SIDEBAR).pack(side="left")
        except Exception:
            pass
        text = tk.Frame(brand, bg=theme.SIDEBAR)
        text.pack(side="left", padx=(10, 0))
        tk.Label(text, text="kitcsdot", bg=theme.SIDEBAR, fg=theme.FG,
                 font=(theme.FONT, 15, "bold"), anchor="w").pack(anchor="w")
        tk.Label(text, text="Dota 2 · CS2", bg=theme.SIDEBAR, fg=theme.MUTED,
                 font=(theme.FONT, 8), anchor="w").pack(anchor="w")

    def show_page(self, page: str) -> None:
        for key, item in self.nav_buttons.items():
            item.set_active(key == page)
        for frame in self.pages.values():
            frame.pack_forget()
        self.pages[page].pack(fill="both", expand=True)
        for key, title, subtitle in PAGES:
            if key == page:
                self.page_title.configure(text=title)
                self.page_sub.configure(text=subtitle)
                break
        target = self.pages[page]
        if hasattr(target, "refresh"):
            target.refresh()
        if hasattr(target, "update_info"):
            target.update_info(self.gsi_tracker.info)

    def set_status(self, text: str) -> None:
        if "dashboard" in getattr(self, "pages", {}):
            self.pages["dashboard"].set_status(text)

    def launch_dota(self) -> None:
        cfg = self.cfg
        if launch_game(cfg["steam_path"], cfg["dota_app_id"]):
            self.set_status("Dota 2 запускается…")
        else:
            messagebox.showerror("Ошибка", f"Не найден Steam: {cfg['steam_path']}")

    def launch_cs2(self) -> None:
        cfg = self.cfg
        if launch_game(cfg["steam_path"], cfg["cs2_app_id"]):
            self.set_status("CS2 запускается…")
        else:
            messagebox.showerror("Ошибка", f"Не найден Steam: {cfg['steam_path']}")

    def _autodetect_steam(self) -> None:
        current = self.cfg.get("steam_path", "")
        if current and os.path.exists(current):
            return
        found = steam_detect.find_steam()
        if found:
            self.cfg["steam_path"] = found
            config_module.save_config(self.cfg)
            self.after(0, lambda: self.set_status(f"Steam найден автоматически: {found}"))

    def _maybe_open_browser(self) -> None:
        if self.cfg.get("steam_api_key") or self.cfg.get("first_run_browser_opened"):
            return
        self.cfg["first_run_browser_opened"] = True
        config_module.save_config(self.cfg)
        browser.open_api_key()

    def _on_live_players(self, info: dict) -> None:
        def apply():
            self.pages["live"].update_info(info)
            count = len(info.get("players", []))
            self.header_pill.configure(
                text=f"  LIVE: {count}  " if count else "  GSI: —  ",
                fg=theme.GREEN if count else theme.MUTED,
            )
        self.after(0, apply)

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
        running = bool(self.gsi_server and self.gsi_server._httpd)
        if hasattr(self, "sidebar_status"):
            self.sidebar_status.configure(
                text=f"GSI: порт {gsi_cfg['port']}" if running else "GSI: выключен",
                fg=theme.GREEN if running else theme.MUTED,
            )

    def _on_gsi_match(self, match) -> None:
        storage.upsert_match(self.matches, match)
        storage.save_matches(self.matches)

        def finish():
            self._refresh_tabs()
            self.show_page("matches")
            teams = ", ".join(match.teams) or "без команд"
            self.set_status(f"Матч CS2 завершён: {match.score} | {match.winner} | {teams}")

        self.after(0, finish)

    def _refresh_tabs(self) -> None:
        if hasattr(self, "pages"):
            for key in ("dashboard", "matches", "stats"):
                page = self.pages.get(key)
                if hasattr(page, "refresh"):
                    page.refresh()

    def fetch_dota(self) -> None:
        steam_id = self.cfg.get("my_steam_id", "")
        if not steam_id:
            messagebox.showinfo("OpenDota", "Укажите ваш Steam ID (64) в Настройках")
            return
        self.set_status("Загрузка матчей из OpenDota…")

        def worker():
            try:
                limit = int(self.cfg["opendota"].get("matches_limit", 20))
                found = fetch_recent(str(steam_id), self.team_map, limit)
                for match in found:
                    storage.upsert_match(self.matches, match)
                storage.save_matches(self.matches)
                self.after(0, lambda: self.set_status(f"Загружено матчей: {len(found)}"))
                self.after(0, self._refresh_tabs)
            except Exception as exc:
                self.after(0, lambda: self.set_status(f"Ошибка OpenDota: {exc}"))

        threading.Thread(target=worker, daemon=True).start()

    def fetch_cs2_steam(self) -> None:
        cfg = self.cfg
        if not cfg.get("steam_api_key") or not cfg.get("my_steam_id"):
            messagebox.showinfo("Steam API", "Укажите API-ключ и Steam ID в Настройках")
            return
        self.set_status("Загрузка статистики CS2 из Steam API…")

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
                self.after(0, lambda: self.set_status(
                    f"CS2 (Steam): {stats.kills} убийств, {stats.deaths} смертей, HS {stats.hs_percent}%"
                ))
                self.after(0, self._refresh_tabs)
            except Exception as exc:
                self.after(0, lambda: self.set_status(f"Ошибка Steam API: {exc}"))

        threading.Thread(target=worker, daemon=True).start()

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
