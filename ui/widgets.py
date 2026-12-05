"""Кастомные скруглённые виджеты для аккуратного визуала."""
from __future__ import annotations

import tkinter as tk

from . import help as help_ui
from . import theme


def _round_rect(canvas, x1, y1, x2, y2, r, **kwargs):
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def _bg_of(widget, default: str = theme.BG) -> str:
    try:
        return widget.cget("bg")
    except Exception:
        return default


class RoundedFrame(tk.Canvas):
    """Скруглённая карточка. Детей класть в .body."""

    def __init__(self, parent, radius: int = 16, pad: int = 0,
                 bg: str = theme.SURFACE, border: str = theme.BORDER, **kwargs):
        self._parent_bg = _bg_of(parent)
        kwargs.setdefault("width", 1)
        super().__init__(parent, bg=self._parent_bg, highlightthickness=0,
                         bd=0, **kwargs)
        self.radius = radius
        self.pad = pad
        self.card_bg = bg
        self.border = border
        self.body = tk.Frame(self, bg=bg)
        self._window = self.create_window(pad, pad, anchor="nw", window=self.body)
        self.bind("<Configure>", self._redraw)

    def _redraw(self, _event=None):
        self.delete("card")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        _round_rect(self, 1, 1, w - 1, h - 1, self.radius,
                    fill=self.card_bg, outline=self.border, width=1, tags="card")
        self.tag_lower("card")
        self.coords(self._window, self.pad, self.pad)
        self.itemconfigure(self._window, width=max(1, w - 2 * self.pad),
                           height=max(1, h - 2 * self.pad))


class RoundedButton(tk.Canvas):
    """Кнопка со скруглением и hover-эффектом."""

    STYLES = {
        "accent": (theme.ACCENT, "#1a1200", theme.ACCENT_DARK),
        "ghost": (theme.ELEVATED, theme.FG, "#2b3142"),
        "quiet": (theme.SURFACE, theme.MUTED, theme.ELEVATED),
        "danger": (theme.ELEVATED, theme.RED, "#3a2230"),
    }

    def __init__(self, parent, text: str, command=None, kind: str = "ghost",
                 width: int | None = None, height: int = 36, radius: int = 10,
                 help_key: str | None = None):
        self.text = text
        self.command = command
        self.kind = kind
        self.radius = radius
        self.bg = _bg_of(parent)
        fill, fg, hover = self.STYLES.get(kind, self.STYLES["ghost"])
        self.fill, self.fg, self.hover = fill, fg, hover
        w = width or (len(text) * 8 + 34)
        super().__init__(parent, width=w, height=height, bg=self.bg,
                         highlightthickness=0, bd=0, cursor="hand2")
        self._draw(fill)
        self.bind("<Button-1>", lambda _e: self.command and self.command())
        self.bind("<Enter>", lambda _e: self._draw(self.hover))
        self.bind("<Leave>", lambda _e: self._draw(self.fill))
        if help_key:
            help_ui.attach(self, help_key)

    def _draw(self, fill):
        self.delete("all")
        w, h = int(self.cget("width")), int(self.cget("height"))
        _round_rect(self, 1, 1, w - 1, h - 1, self.radius,
                    fill=fill, outline=fill)
        self.create_text(w // 2, h // 2, text=self.text, fill=self.fg,
                         font=(theme.FONT, 9, "bold"))


class NavItem(tk.Canvas):
    """Пункт сайдбара с иконкой и скруглённой подсветкой."""

    def __init__(self, parent, icon: str, text: str, command=None, width: int = 208,
                 help_key: str | None = None):
        super().__init__(parent, width=width, height=40, bg=theme.SIDEBAR,
                         highlightthickness=0, bd=0, cursor="hand2")
        self.icon = icon
        self.text = text
        self.command = command
        self.width = width
        self.active = False
        self._draw()
        self.bind("<Button-1>", lambda _e: self.command and self.command())
        self.bind("<Enter>", lambda _e: self._hover(True))
        self.bind("<Leave>", lambda _e: self._hover(False))
        if help_key:
            help_ui.attach(self, help_key)

    def _hover(self, state):
        if not self.active:
            self._draw(hover=state)

    def set_active(self, active: bool):
        self.active = active
        self._draw()

    def _draw(self, hover: bool = False):
        self.delete("all")
        if self.active:
            _round_rect(self, 2, 2, self.width - 2, 38, 10,
                        fill=theme.ELEVATED, outline=theme.ELEVATED)
            color = theme.ACCENT
        elif hover:
            _round_rect(self, 2, 2, self.width - 2, 38, 10,
                        fill="#191c27", outline="#191c27")
            color = theme.FG
        else:
            color = theme.MUTED
        self.create_text(20, 20, text=self.icon, fill=color,
                         font=(theme.FONT, 11), anchor="w")
        self.create_text(50, 20, text=self.text, fill=color,
                         font=(theme.FONT, 10, "bold" if self.active else "normal"),
                         anchor="w")


class SectionCard(RoundedFrame):
    """Карточка с заголовком и телом .content."""

    def __init__(self, parent, title: str, hint: str = "", radius: int = 14,
                 help_key: str | None = None, **kwargs):
        super().__init__(parent, radius=radius, **kwargs)
        head = tk.Frame(self.body, bg=theme.SURFACE)
        head.pack(fill="x", padx=18, pady=(15, 10))
        tk.Label(head, text=title, bg=theme.SURFACE, fg=theme.FG,
                 font=(theme.FONT, 11, "bold"), anchor="w").pack(side="left")
        if help_key:
            help_ui.badge(head, help_key, bg=theme.SURFACE).pack(side="left", padx=(4, 0))
        if hint:
            tk.Label(head, text=hint, bg=theme.SURFACE, fg=theme.MUTED,
                     font=(theme.FONT, 8), anchor="e").pack(side="right")
        self.head = head
        self.content = tk.Frame(self.body, bg=theme.SURFACE)
        self.content.pack(fill="both", expand=True, padx=18, pady=(0, 16))
