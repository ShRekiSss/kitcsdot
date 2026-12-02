"""Локальный HTTP-сервер для GSI CS2 (принимает живой JSON от игры)."""
from __future__ import annotations

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable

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


class GSIServer:
    """Слушает POST-запросы от CS2 и отдаёт payload в колбэк."""

    def __init__(self, port: int, path: str, on_payload: Callable[[dict], None]):
        self.port = int(port)
        self.path = path
        self.on_payload = on_payload
        self.last_payload: dict = {}
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._httpd:
            return
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):  # noqa: N802
                try:
                    length = int(self.headers.get("Content-Length", 0))
                    payload = json.loads(self.rfile.read(length).decode("utf-8"))
                    outer.last_payload = payload
                    outer.on_payload(payload)
                    self.send_response(200)
                except Exception:
                    self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"ok":true}')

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
            self._thread = None

    @staticmethod
    def write_cfg(directory: str, port: int, path: str) -> str:
        """Пишет gamestate_integration_launcher.cfg в папку cfg CS2."""
        os.makedirs(directory, exist_ok=True)
        target = os.path.join(directory, "gamestate_integration_launcher.cfg")
        with open(target, "w", encoding="utf-8") as f:
            f.write(GSI_CFG_TEMPLATE.format(port=port, path=path))
        return target
