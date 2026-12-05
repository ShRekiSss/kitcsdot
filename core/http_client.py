"""Минимальный HTTP-клиент на стандартной библиотеке (без зависимостей)."""
from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Optional

USER_AGENT = "kitcsdot/0.2 (+Dota 2 / CS2 launcher)"
RETRY_STATUS = {408, 425, 429, 500, 502, 503, 504}


class HTTPClientError(RuntimeError):
    """Ошибка запроса, понятная пользователю (без traceback в UI)."""


def get_json(url: str, params: Optional[dict] = None, timeout: int = 15,
             retries: int = 2, backoff: float = 0.6) -> Any:
    """GET + JSON с ретраями на временные ошибки и внятными сообщениями.

    ``retries`` — число дополнительных попыток. Задержка растёт:
    0.6s, 1.2s, 2.4s ... Это спасает от 429/5xx OpenDota и Steam API.
    """
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )

    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8-sig")
            try:
                return json.loads(raw)
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                raise HTTPClientError(f"Некорректный JSON от {urllib.parse.urlsplit(url).netloc}") from exc
        except urllib.error.HTTPError as exc:
            if exc.code in RETRY_STATUS and attempt < retries:
                time.sleep(backoff * (2 ** attempt))
                continue
            raise HTTPClientError(f"HTTP {exc.code}: {exc.reason or url}") from exc
        except (urllib.error.URLError, socket.timeout, TimeoutError, OSError) as exc:
            if attempt < retries:
                time.sleep(backoff * (2 ** attempt))
                continue
            reason = getattr(exc, "reason", exc)
            raise HTTPClientError(f"Нет связи с {urllib.parse.urlsplit(url).netloc}: {reason}") from exc
    raise HTTPClientError(f"Не удалось получить данные: {url}")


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
