"""Стабильные пути для данных приложения (в т.ч. внутри onefile .exe)."""
from __future__ import annotations

import os
import sys


def user_data_dir() -> str:
    """Папка для config.json / matches.json.

    В onefile-сборке PyInstaller ``__file__`` указывает во временную папку
    ``_MEIxxxx``, которая удаляется при выходе. Поэтому данные храним в
    ``%APPDATA%\\kitcsdot``, а при запуске из исходников — рядом с проектом.
    """
    if getattr(sys, "frozen", False):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        path = os.path.join(base, "kitcsdot")
    else:
        path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(path, exist_ok=True)
    return path
