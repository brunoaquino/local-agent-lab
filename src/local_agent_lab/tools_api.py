from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Mapping
from urllib.parse import urlparse

from local_agent_lab.catalog import dispatch, load_catalog, tool_specs


class ToolsAPI:
    """In-process HTTP server for the fake tool catalog."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 0,
        catalog: Mapping[str, Any] | None = None,
    ) -> None:
        self._catalog = dict(catalog) if catalog is not None else load_catalog()
        handler = _build_handler(self._catalog)
        self._server = ThreadingHTTPServer((host, port), handler)
        self._thread = None

    @property
    def base_url(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    def start(self) -> str:
        from threading import Thread

        self._thread = Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self.base_url

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        if self._thread is not None:
            self._thread.join(timeout=2)
            self._thread = None

    def __enter__(self) -> ToolsAPI:
        self.start()
        return self

    def __exit__(self, *exc: object) -> None:
        self.stop()


def serve_forever(host: str = "0.0.0.0", port: int = 8080) -> None:
    api = ToolsAPI(host=host, port=port)
    print(f"fake tool API listening on {api.base_url}", flush=True)
    try:
        api._server.serve_forever()
    except KeyboardInterrupt:
        api.stop()


def _build_handler(catalog: Mapping[str, Any]) -> type[BaseHTTPRequestHandler]:
    class ToolsHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:
            return

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if path == "/health":
                self._write(200, {"status": "ok"})
                return
            if path == "/tools":
                self._write(200, {"tools": tool_specs()})
                return
            self._write(404, {"error": "not_found", "path": path})

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            prefix = "/tools/"
            if not path.startswith(prefix) or path == prefix:
                self._write(404, {"error": "not_found", "path": path})
                return
            name = path[len(prefix) :]
            if "/" in name or not name:
                self._write(404, {"error": "not_found", "path": path})
                return
            length = int(self.headers.get("Content-Length", "0") or "0")
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8") or "{}")
            except json.JSONDecodeError:
                self._write(400, {"error": "invalid_json"})
                return
            if not isinstance(payload, dict):
                self._write(400, {"error": "invalid_arguments", "field": "body"})
                return
            status, body = dispatch(name, payload, catalog)
            self._write(status, body)

        def _write(self, status: int, body: Mapping[str, Any]) -> None:
            encoded = json.dumps(body, ensure_ascii=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

    return ToolsHandler
