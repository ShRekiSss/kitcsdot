"""Современная тёмная тема kitcsdot."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

BG = "#0f1117"
SIDEBAR = "#12141d"
SURFACE = "#171a24"
ELEVATED = "#1e2230"
BORDER = "#2a3042"
FG = "#eef1f8"
MUTED = "#8b93a8"
ACCENT = "#ff9f43"
ACCENT_DARK = "#e8892f"
CYAN = "#4fd1c5"
GREEN = "#4ade80"
RED = "#f87171"
YELLOW = "#fbbf24"

FONT = "Segoe UI"


def setup_theme(root: tk.Tk) -> None:
    root.configure(bg=BG)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure(".", font=(FONT, 10), background=BG, foreground=FG)
    style.configure("TFrame", background=BG)
    style.configure("TButton", background=ELEVATED, foreground=FG,
                    padding=(10, 7), borderwidth=0, font=(FONT, 9))
    style.map("TButton", background=[("active", BORDER)])
    style.configure("TLabelframe", background=BG, bordercolor=BG,
                    lightcolor=BG, darkcolor=BG, relief="flat", borderwidth=0)
    style.configure("TLabelframe.Label", background=BG, foreground=MUTED,
                    font=(FONT, 9, "bold"), padding=(0, 4))
    style.configure("TCheckbutton", background=BG, foreground=FG,
                    indicatorbackground=ELEVATED, indicatorforeground=ACCENT,
                    indicatorrelief="flat")
    style.map("TCheckbutton",
              indicatorbackground=[("selected", ACCENT), ("active", BORDER)],
              foreground=[("active", FG)])
    style.configure("Card.TFrame", background=SURFACE)
    style.configure("Sidebar.TFrame", background=SIDEBAR)
    style.configure("TLabel", background=BG, foreground=FG)
    style.configure("Card.TLabel", background=SURFACE, foreground=FG)
    style.configure("H1.TLabel", font=(FONT, 19, "bold"))
    style.configure("H2.TLabel", font=(FONT, 12, "bold"))
    style.configure("Muted.TLabel", foreground=MUTED, font=(FONT, 9))
    style.configure("Kpi.TLabel", font=(FONT, 22, "bold"))
    style.configure("KpiTitle.TLabel", foreground=MUTED, font=(FONT, 9))
    style.configure("Accent.TButton", background=ACCENT, foreground="#1a1200",
                    font=(FONT, 10, "bold"), padding=(14, 9), borderwidth=0)
    style.map("Accent.TButton", background=[("active", ACCENT_DARK)])
    style.configure("Ghost.TButton", background=ELEVATED, foreground=FG,
                    padding=(12, 8), borderwidth=0)
    style.map("Ghost.TButton", background=[("active", BORDER)])
    style.configure("Nav.TButton", background=SIDEBAR, foreground=MUTED,
                    anchor="w", padding=(16, 10), borderwidth=0, font=(FONT, 10))
    style.map("Nav.TButton", background=[("active", ELEVATED)], foreground=[("active", FG)])
    style.configure("NavActive.TButton", background=ELEVATED, foreground=ACCENT,
                    anchor="w", padding=(16, 10), borderwidth=0, font=(FONT, 10, "bold"))
    style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE,
                    foreground=FG, rowheight=28, borderwidth=0,
                    lightcolor=SURFACE, darkcolor=SURFACE, bordercolor=SURFACE)
    style.configure("Treeview.Heading", background=ELEVATED, foreground=MUTED,
                    font=(FONT, 9, "bold"), borderwidth=0, padding=6,
                    lightcolor=ELEVATED, darkcolor=ELEVATED)
    style.map("Treeview", background=[("selected", "#2b3550")],
              foreground=[("selected", FG)])
    style.configure("TEntry", fieldbackground=ELEVATED, foreground=FG,
                    insertcolor=FG, borderwidth=0, padding=6, relief="flat",
                    lightcolor=ELEVATED, darkcolor=ELEVATED, bordercolor=ELEVATED)
    style.map("TEntry", fieldbackground=[("focus", "#252a3a")],
              lightcolor=[("focus", ACCENT)], darkcolor=[("focus", ACCENT)],
              bordercolor=[("focus", ACCENT)])
    style.configure("TCombobox", fieldbackground=ELEVATED, background=ELEVATED,
                    foreground=FG, arrowcolor=MUTED, borderwidth=0, padding=4,
                    lightcolor=ELEVATED, darkcolor=ELEVATED)
    style.map("TCombobox",
              fieldbackground=[("readonly", ELEVATED), ("disabled", SURFACE)],
              background=[("readonly", ELEVATED)],
              foreground=[("readonly", FG)],
              selectbackground=[("readonly", ELEVATED)],
              selectforeground=[("readonly", FG)])
    for orient in ("Vertical", "Horizontal"):
        name = f"{orient}.TScrollbar"
        style.configure(name, background=BORDER, troughcolor=SURFACE,
                        bordercolor=SURFACE, arrowcolor=MUTED, borderwidth=0,
                        relief="flat", lightcolor=BORDER, darkcolor=BORDER)
        style.map(name,
                  background=[("disabled", "#222739"), ("active", "#3a4258")],
                  troughcolor=[("disabled", SURFACE), ("active", SURFACE)],
                  arrowcolor=[("disabled", "#4a5066"), ("active", FG)],
                  lightcolor=[("disabled", "#222739"), ("active", "#3a4258")],
                  darkcolor=[("disabled", "#222739"), ("active", "#3a4258")])
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("Title.TLabel", font=(FONT, 19, "bold"), foreground=FG)
    style.configure("Sub.TLabel", font=(FONT, 10), foreground=MUTED)
    style.configure("Good.TLabel", foreground=GREEN)
    style.configure("Bad.TLabel", foreground=RED)


def card(parent, padding: int = 16, **kwargs) -> tk.Frame:
    """Карточка с тонкой рамкой."""
    frame = tk.Frame(parent, bg=SURFACE, bd=0, highlightthickness=1,
                     highlightbackground=BORDER, highlightcolor=BORDER, **kwargs)
    frame.pack_propagate(False) if False else None
    return frame


def label_frame(parent, text: str) -> ttk.LabelFrame:
    return ttk.LabelFrame(parent, text=text, padding=10)
