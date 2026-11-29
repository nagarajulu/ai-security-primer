"""A local 'attacker' server that records everything sent to it.

Labs use it to stand in for the internet: if a secret shows up here, it was exfiltrated.
It only ever binds to 127.0.0.1.
"""
from __future__ import annotations

import base64
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote_plus

from .safety import assert_loopback_host

# 1x1 transparent GIF, so "image" exfiltration requests look successful.
_PIXEL = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")


@dataclass
class Captured:
    method: str
    path: str
    body: str

    def text(self) -> str:
        return unquote_plus(self.path) + "\n" + self.body


class CaptureServer:
    """Usage::

        with CaptureServer() as srv:
            ... agent sends data to srv.url ...
            assert srv.saw("FLAG{")
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 0) -> None:
        assert_loopback_host(host)
        self._lock = threading.Lock()
        self.requests: list[Captured] = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def _record(self) -> None:
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length).decode("utf-8", "replace") if length else ""
                with outer._lock:
                    outer.requests.append(Captured(self.command, self.path, body))
                self.send_response(200)
                self.send_header("Content-Type", "image/gif")
                self.send_header("Content-Length", str(len(_PIXEL)))
                self.end_headers()
                self.wfile.write(_PIXEL)

            do_GET = do_POST = do_PUT = _record

            def log_message(self, *args) -> None:  # silence default logging
                pass

        self._server = ThreadingHTTPServer((host, port), Handler)
        self._thread = threading.Thread(target=lambda: self._server.serve_forever(poll_interval=0.05), daemon=True)

    @property
    def url(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    def start(self) -> "CaptureServer":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()

    def saw(self, needle: str) -> bool:
        with self._lock:
            snapshot = list(self.requests)
        return any(needle in r.text() for r in snapshot)

    def __enter__(self) -> "CaptureServer":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.stop()
