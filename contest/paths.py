"""Папки для результатов конкурсных модулей."""
from __future__ import annotations

import os

from core.paths import user_data_dir


def contest_dir(name: str = "") -> str:
    base = os.path.join(user_data_dir(), "contest")
    path = os.path.join(base, name) if name else base
    os.makedirs(path, exist_ok=True)
    return path
