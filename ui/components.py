"""Переиспользуемые UI-компоненты в стиле kitcsdot."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from . import help as help_ui
from . import theme
from .widgets import RoundedFrame


class KpiCard(RoundedFrame):
    """Скруглённая карточка с большой цифрой и подписью."""

    def __init__(self, parent, title: str, value: str = "—", accent: str = theme.ACCENT,
                 help_key: str | None = None):
        super().__init__(parent, radius=14, height=104)
        self.accent = accent
        body = self.body
        top = tk.Frame(body, bg=theme.SURFACE)
        top.pack(fill="x", padx=16, pady=(14, 0))
        dot = tk.Canvas(top, width=8, height=8, bg=theme.SURFACE, highlightthickness=0)
        dot.pack(side="left", padx=(0, 8))
        dot.create_oval(0, 0, 8, 8, fill=accent, outline="")
        tk.Label(top, text=title.upper(), bg=theme.SURFACE, fg=theme.MUTED,
                 font=(theme.FONT, 8, "bold"), anchor="w").pack(side="left")
        if help_key:
            help_ui.badge(top, help_key, bg=theme.SURFACE).pack(side="left", padx=(4, 0))
        self.value = tk.Label(body, text=value, bg=theme.SURFACE, fg=theme.FG,
                              font=(theme.FONT, 24, "bold"), anchor="w")
        self.value.pack(fill="x", padx=16, pady=(4, 0))

    def set_value(self, text: str, color: str | None = None) -> None:
        self.value.configure(text=text, fg=color or theme.FG)


class Pill(tk.Label):
    def __init__(self, parent, text: str, fg: str = theme.MUTED, bg: str = theme.ELEVATED):
        super().__init__(parent, text=f"  {text}  ", bg=bg, fg=fg,
                         font=(theme.FONT, 8, "bold"), padx=6, pady=3)


def section(parent, title: str, subtitle: str = "") -> tk.Frame:
    frame = tk.Frame(parent, bg=theme.BG)
    tk.Label(frame, text=title, bg=theme.BG, fg=theme.FG,
             font=(theme.FONT, 13, "bold"), anchor="w").pack(fill="x")
    if subtitle:
        tk.Label(frame, text=subtitle, bg=theme.BG, fg=theme.MUTED,
                 font=(theme.FONT, 9), anchor="w").pack(fill="x", pady=(2, 0))
    return frame


class BarRow(tk.Frame):
    """Горизонтальный бар: имя, полоса, значение."""

    def __init__(self, parent, label: str, value: str = ""):
        super().__init__(parent, bg=theme.SURFACE)
        tk.Label(self, text=label, bg=theme.SURFACE, fg=theme.FG,
                 font=(theme.FONT, 9), anchor="w", width=16).pack(side="left")
        self.canvas = tk.Canvas(self, height=10, bg=theme.SURFACE, highlightthickness=0)
        self.canvas.pack(side="left", fill="x", expand=True, padx=(6, 6))
        self.value = tk.Label(self, text=value, bg=theme.SURFACE, fg=theme.MUTED,
                              font=(theme.FONT, 8), width=6, anchor="e")
        self.value.pack(side="right")

    def set(self, ratio: float, text: str, color: str = theme.ACCENT) -> None:
        self.update_idletasks()
        width = max(20, self.canvas.winfo_width())
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 2, width, 9, fill=theme.ELEVATED, outline="")
        self.canvas.create_rectangle(0, 2, int(width * max(0.0, min(1.0, ratio))), 9,
                                     fill=color, outline="")
        self.value.configure(text=text)


class FormStrip(tk.Frame):
    """Последние результаты: зелёные/красные квадраты."""

    def __init__(self, parent, cell: int = 22):
        super().__init__(parent, bg=theme.SURFACE)
        self.cell = cell
        self.canvas = tk.Canvas(self, height=cell + 4, bg=theme.SURFACE,
                                highlightthickness=0)
        self.canvas.pack(fill="x")

    def set_results(self, results) -> None:
        self.canvas.delete("all")
        for i, won in enumerate(list(results)[:12]):
            x = i * (self.cell + 6)
            color = theme.GREEN if won else theme.RED
            self.canvas.create_rectangle(x, 2, x + self.cell, 2 + self.cell,
                                         fill=color, outline="")


class DarkCombo(tk.Menubutton):
    """Тёмный выпадающий список (надёжнее ttk.Combobox на Windows)."""

    def __init__(self, parent, variable, values=None, width=16, command=None):
        super().__init__(parent, textvariable=variable, bg=theme.ELEVATED, fg=theme.FG,
                         activebackground=theme.BORDER, activeforeground=theme.FG,
                         relief="flat", anchor="w", padx=10, pady=5, width=width,
                         font=(theme.FONT, 9), highlightthickness=1,
                         highlightbackground=theme.BORDER, cursor="hand2")
        self.variable = variable
        self.command = command
        self.menu = tk.Menu(self, tearoff=0, bg=theme.ELEVATED, fg=theme.FG,
                            activebackground=theme.ACCENT, activeforeground="#1a1200",
                            font=(theme.FONT, 9), bd=0)
        self.configure(menu=self.menu)
        self.set_values(values or [])

    def set_values(self, values) -> None:
        self.menu.delete(0, "end")
        for value in values:
            self.menu.add_command(label=value, command=lambda v=value: self._pick(v))

    def _pick(self, value) -> None:
        self.variable.set(value)
        if self.command:
            self.command(value)


def styled_tree(parent, columns, height: int = 10):
    """Treeview + скроллбар в общем стиле. columns: {key: (title, width, anchor)}"""
    wrapper = tk.Frame(parent, bg=theme.SURFACE)
    tree = ttk.Treeview(wrapper, columns=list(columns), show="headings", height=height)
    for key, (title, width, anchor) in columns.items():
        tree.heading(key, text=title)
        tree.column(key, width=width, anchor=anchor)
    scroll = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    return wrapper, tree
