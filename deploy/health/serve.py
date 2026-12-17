#!/usr/bin/env python3
"""Минимальный /healthz для процессов профиля test, пока их задачи не заменили образ."""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def main() -> None:
    port = int(os.environ["DAAS_HEALTH_PORT"])
    name = os.environ.get("DAAS_HEALTH_NAME", "health")
    body_mode = os.environ.get("DAAS_HEALTH_BODY", "text")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path != "/healthz":
                self.send_response(404)
                self.end_headers()
                return
            if body_mode == "json":
                payload = json.dumps({"status": "ok"}).encode("utf-8")
                content_type = "application/json"
            else:
                payload = b"ok"
                content_type = "text/plain"
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("X-Daas-Service", name)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, fmt: str, *args: object) -> None:
            return

    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
