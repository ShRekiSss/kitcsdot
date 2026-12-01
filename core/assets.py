"""Пути к ассетам (работает и из исходников, и внутри .exe)."""
from __future__ import annotations

import os
import sys


def asset_path(name: str) -> str:
    base = getattr(sys, "_MEIPASS", None)
    if not base:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "assets", name)
