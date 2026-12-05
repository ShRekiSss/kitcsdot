"""Локальный HTTP-сервер для GSI CS2 (принимает живой JSON от игры)."""
from __future__ import annotations

import json
import os
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

MAX_BODY = 1024 * 1024  # 1 MiB: GSI-пакеты обычно < 100 КБ

GSI_CFG_TEMPLATE = '''"LauncherStats"
{{
  "uri" "http://127.0.0.1:{port}{path}"
  "timeout" "5.0"
  "buffer"  "0.1"
  "throttle" "0.1"
  "heartbeat" "30.0"
  "data"
  {{
    "provider" "1"
    "map" "1"
    "round" "1"
    "player_id" "1"
    "player_state" "1"
    "player_weapons" "1"
    "allplayers_id" "1"
    "allplayers_state" "1"
    "allplayers_match_stats" "1"
  }}
}}
'''


def normalize_path(path: str) -> str:
    """GSI-путь должен быть абсолютным путём URL без query-строки."""
    text = str(path or "").strip()
    if not text:
        text = "/cs2"
    if not text.startswith("/"):
        text = "/" + text
    return urllib.parse.urlsplit(text).path


class GSIServer:
    """Слушает POST-запросы от CS2 и отдаёт payload в колбэк."""

    def __init__(self, port: int, path: str, on_payload: Callable[[dict], None]):
        self.port = int(port)
        self.path = normalize_path(path)
        self.on_payload = on_payload
        self.last_payload: dict = {}
        self.last_error: str = ""
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def is_running(self) -> bool:
        return self._httpd is not None

    def start(self) -> None:
        if self._httpd:
            return
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _respond(self, code: int, payload: dict) -> None:
                body = json.dumps(payload).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):  # noqa: N802
                if urllib.parse.urlsplit(self.path).path != outer.path:
                    self._respond(404, {"ok": False, "error": "unknown path"})
                    return
                raw_length = self.headers.get("Content-Length", "")
                try:
                    length = int(raw_length)
                except (TypeError, ValueError):
                    self._respond(400, {"ok": False, "error": "invalid content length"})
                    return
                if length <= 0 or length > MAX_BODY:
                    self._respond(413, {"ok": False, "error": "payload too large"})
                    return
                try:
                    payload = json.loads(self.rfile.read(length).decode("utf-8"))
                    if not isinstance(payload, dict):
                        raise ValueError("payload is not an object")
                except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
                    outer.last_error = str(exc)
                    self._respond(400, {"ok": False, "error": "invalid json"})
                    return
                try:
                    outer.last_payload = payload
                    outer.on_payload(payload)
                except Exception as exc:
                    outer.last_error = str(exc)
                    self._respond(500, {"ok": False, "error": "handler failed"})
                    return
                self._respond(200, {"ok": True})

            def do_GET(self):  # noqa: N802
                """Простая проверка «сервер жив» (удобно для диагностики)."""
                self._respond(200, {
                    "ok": True, "path": outer.path,
                    "last_error": outer.last_error,
                })

            def log_message(self, *args):
                pass

        self._httpd = ThreadingHTTPServer(("127.0.0.1", self.port), Handler)
        self.port = self._httpd.server_address[1]  # актуальный порт, если передан 0
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._httpd:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None

    @staticmethod
    def write_cfg(directory: str, port: int, path: str) -> str:
        """Пишет gamestate_integration_launcher.cfg в папку cfg CS2."""
        os.makedirs(directory, exist_ok=True)
        target = os.path.join(directory, "gamestate_integration_launcher.cfg")
        with open(target, "w", encoding="utf-8") as f:
            f.write(GSI_CFG_TEMPLATE.format(port=port, path=normalize_path(path)))
        return target
