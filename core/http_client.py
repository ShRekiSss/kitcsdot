"""Минимальный HTTP-клиент на стандартной библиотеке (без зависимостей)."""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from typing import Any, Optional


def get_json(url: str, params: Optional[dict] = None, timeout: int = 15) -> Any:
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "DotaCS-Launcher/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def steam64_to_steam32(steam64: str | int) -> str:
    """Перевод Steam64 ID в Steam32 (account_id, нужен OpenDota)."""
    try:
        return str(int(steam64) - 76561197960265728)
    except (ValueError, TypeError):
        return ""


def steam32_to_steam64(steam32: str | int) -> str:
    try:
        return str(int(steam32) + 76561197960265728)
    except (ValueError, TypeError):
        return ""
