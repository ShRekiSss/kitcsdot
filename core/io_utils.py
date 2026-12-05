"""Надёжная запись JSON: временный файл + атомарная замена."""
from __future__ import annotations

import json
import os
import tempfile
from typing import Any


def atomic_write_json(path: str, data: Any) -> None:
    """Пишет JSON через временный файл, чтобы не испортить данные при сбое.

    На Windows ``os.replace`` атомарно заменяет существующий файл, поэтому
    лаунчер не останется с половиной конфига/истории после падения.
    """
    directory = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".kitcsdot-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def backup_broken(path: str) -> str:
    """Сохраняет битый файл рядом с основным, чтобы данные можно было вернуть."""
    if not os.path.exists(path):
        return ""
    target = f"{path}.corrupt"
    index = 1
    while os.path.exists(target):
        target = f"{path}.corrupt.{index}"
        index += 1
    try:
        os.replace(path, target)
    except OSError:
        return ""
    return target
