"""Тёмная тема иhelpers для ttk."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

BG = "#1b1d29"
PANEL = "#272a3a"
FG = "#f2f3f7"
ACCENT = "#ffa347"   # кошачий оранжевый
GREEN = "#5fd38d"
RED = "#ff6b6b"
MUTED = "#a6abc0"


def setup_theme(root: tk.Tk) -> None:
    root.configure(bg=BG)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=FG)
    style.configure("TButton", background=PANEL, foreground=FG, padding=6)
    style.map("TButton", background=[("active", ACCENT)])
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED, padding=(12, 6))
    style.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", FG)])
    style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=FG)
    style.configure("Treeview.Heading", background=PANEL, foreground=FG)
    style.configure("TEntry", fieldbackground=PANEL, foreground=FG)
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground=ACCENT)
    style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground=MUTED)
    style.configure("Good.TLabel", foreground=GREEN)
    style.configure("Bad.TLabel", foreground=RED)


def label_frame(parent, text: str) -> ttk.LabelFrame:
    frame = ttk.LabelFrame(parent, text=text, padding=10)
    return frame
