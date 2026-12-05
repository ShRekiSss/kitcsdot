"""Главный экран: сводка, форма, быстрые действия."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.analyzer import team_summaries
from . import help as help_ui
from . import theme
from .components import BarRow, FormStrip, KpiCard
from .widgets import RoundedButton, RoundedFrame


class DashboardPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=theme.BG)
        self.app = app

        kpis = tk.Frame(self, bg=theme.BG)
        kpis.pack(fill="x")
        self.kpi_matches = KpiCard(kpis, "Матчей", "0", help_key="kpi_matches")
        self.kpi_winrate = KpiCard(kpis, "Winrate", "—", theme.GREEN, "kpi_winrate")
        self.kpi_kda = KpiCard(kpis, "KDA", "—", theme.CYAN, "kpi_kda")
        self.kpi_live = KpiCard(kpis, "В сети", "0", theme.YELLOW, "kpi_live")
        for card in (self.kpi_matches, self.kpi_winrate, self.kpi_kda, self.kpi_live):
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        middle = tk.Frame(self, bg=theme.BG)
        middle.pack(fill="both", expand=True, pady=(12, 0))

        self.left = RoundedFrame(middle, radius=14)
        self.left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        self.left_body = self.left.body

        self.right = RoundedFrame(middle, radius=14, width=334)
        self.right.pack(side="right", fill="y")
        self.right_body = self.right.body

        self.bottom = RoundedFrame(self, radius=14, height=78)
        self.bottom.pack(fill="x", pady=(12, 0))
        self._build_actions(self.bottom.body)

    def _clear(self, frame):
        for child in frame.winfo_children():
            child.destroy()

    def _heading(self, parent, title: str, right_text: str = "", help_key: str | None = None):
        head = tk.Frame(parent, bg=theme.SURFACE)
        head.pack(fill="x", padx=16, pady=(14, 8))
        tk.Label(head, text=title, bg=theme.SURFACE, fg=theme.FG,
                 font=(theme.FONT, 12, "bold"), anchor="w").pack(side="left")
        if help_key:
            help_ui.badge(head, help_key, bg=theme.SURFACE).pack(side="left", padx=(4, 0))
        if right_text:
            tk.Label(head, text=right_text, bg=theme.SURFACE, fg=theme.MUTED,
                     font=(theme.FONT, 9)).pack(side="right")
        return head

    def _render_recent(self):
        self._clear(self.left_body)
        matches = sorted(self.app.matches, key=lambda m: m.date, reverse=True)
        self._heading(self.left_body, "Последние матчи", f"всего: {len(matches)}", "recent")
        strip = FormStrip(self.left_body)
        strip.pack(fill="x", padx=16)
        self._place_strip(strip, matches)

        rows = tk.Frame(self.left_body, bg=theme.SURFACE)
        rows.pack(fill="both", expand=True, padx=16, pady=(10, 14))
        if not matches:
            tk.Label(rows, text="Пока нет матчей. Запустите игру и обновите статистику.",
                     bg=theme.SURFACE, fg=theme.MUTED, font=(theme.FONT, 9)).pack(anchor="w")
            return
        for match in matches[:6]:
            self._recent_row(rows, match)

    def _place_strip(self, strip, matches):
        results = []
        for match in matches[:12]:
            if not match.teams:
                continue
            results.append(bool(match.winner and match.winner in match.teams))
        strip.set_results(results)

    def _recent_row(self, parent, match):
        row = tk.Frame(parent, bg=theme.SURFACE)
        row.pack(fill="x", pady=3)
        game = "Dota 2" if match.game == "dota" else ("CS2" if match.game == "cs2" else match.game)
        color = theme.GREEN if match.winner in match.teams else theme.MUTED
        tk.Label(row, text="●", bg=theme.SURFACE, fg=color,
                 font=(theme.FONT, 9)).pack(side="left", padx=(0, 6))
        tk.Label(row, text=f"{game}", bg=theme.SURFACE, fg=theme.MUTED,
                 font=(theme.FONT, 8, "bold"), width=6, anchor="w").pack(side="left")
        teams = " vs ".join(match.teams) or "—"
        tk.Label(row, text=teams, bg=theme.SURFACE, fg=theme.FG,
                 font=(theme.FONT, 9), anchor="w").pack(side="left", fill="x", expand=True)
        if match.score:
            tk.Label(row, text=match.score, bg=theme.SURFACE, fg=theme.FG,
                     font=(theme.FONT, 9, "bold")).pack(side="right", padx=(8, 0))
        tk.Label(row, text=match.date[:10], bg=theme.SURFACE, fg=theme.MUTED,
                 font=(theme.FONT, 8), width=10, anchor="e").pack(side="right")

    def _render_teams(self):
        self._clear(self.right_body)
        self._heading(self.right_body, "Команды", "winrate", "teams_winrate")
        body = tk.Frame(self.right_body, bg=theme.SURFACE)
        body.pack(fill="x", padx=16, pady=(0, 12))
        summaries = team_summaries(self.app.matches)
        if not summaries:
            tk.Label(body, text="Добавьте команды и игроков на вкладке «Команды».",
                     bg=theme.SURFACE, fg=theme.MUTED, justify="left", wraplength=270,
                     font=(theme.FONT, 9)).pack(anchor="w")
            return
        for s in sorted(summaries.values(), key=lambda x: -x.winrate)[:6]:
            bar = BarRow(body, s.name[:16], f"{s.winrate}%")
            bar.pack(fill="x", pady=4)
            bar.set(s.winrate / 100, f"{s.winrate}%",
                    theme.GREEN if s.winrate >= 50 else theme.RED)

    def _build_actions(self, parent):
        inner = tk.Frame(parent, bg=theme.SURFACE)
        inner.pack(fill="x", padx=18, pady=15)
        tk.Label(inner, text="Быстрый старт", bg=theme.SURFACE, fg=theme.FG,
                 font=(theme.FONT, 11, "bold")).pack(side="left", padx=(0, 16))
        RoundedButton(inner, "▶  Dota 2", self.app.launch_dota, "accent",
                      help_key="act_launch_dota").pack(side="left", padx=(0, 8))
        RoundedButton(inner, "▶  CS2", self.app.launch_cs2, "accent",
                      help_key="act_launch_cs2").pack(side="left", padx=(0, 8))
        RoundedButton(inner, "⟳  OpenDota", self.app.fetch_dota, "ghost",
                      help_key="act_fetch_dota").pack(side="left", padx=(0, 8))
        RoundedButton(inner, "⟳  Steam API", self.app.fetch_cs2_steam, "ghost",
                      help_key="act_fetch_cs2").pack(side="left")
        self.status = tk.Label(inner, text="", bg=theme.SURFACE, fg=theme.MUTED,
                               font=(theme.FONT, 9), anchor="e")
        self.status.pack(side="right")

    def set_status(self, text: str) -> None:
        self.status.configure(text=text)

    def refresh(self):
        matches = self.app.matches
        self.kpi_matches.set_value(str(len(matches)))
        with_teams = [m for m in matches if m.teams]
        if with_teams:
            wins = sum(1 for m in with_teams if m.winner in m.teams)
            rate = round(100 * wins / len(with_teams))
            self.kpi_winrate.set_value(f"{rate}%", theme.GREEN if rate >= 50 else theme.RED)
        else:
            self.kpi_winrate.set_value("—")
        kills = sum(p.kills for m in matches for p in m.players)
        deaths = sum(p.deaths for m in matches for p in m.players)
        assists = sum(p.assists for m in matches for p in m.players)
        self.kpi_kda.set_value(f"{(kills + assists) / max(1, deaths):.2f}")
        live = self.app.gsi_tracker.info.get("players", [])
        self.kpi_live.set_value(str(len(live)), theme.YELLOW if live else theme.MUTED)
        self._render_recent()
        self._render_teams()
