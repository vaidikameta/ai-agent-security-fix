"""Serve the Break Me Lab page on your own computer.

Run from the repository folder:  python -m lab.server
Then open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.
Uses only Python's built-in web server, so nothing needs installing.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from assistant import crm
from lab.lab import PRESETS, attack

PAGE = Path(__file__).with_name("index.html")


class Lab(BaseHTTPRequestHandler):
    def send(self, status, body, kind):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/api/setup":
            setup = {"presets": PRESETS, "customers": list(crm.ACCOUNTS)}
            self.send(200, json.dumps(setup), "application/json")
        else:
            self.send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/attack":
            self.send(404, "Not found", "text/plain")
            return
        size = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(size))
            outcome = attack(
                str(data.get("message", "")),
                data.get("customer") or None,
                bool(data.get("manager")),
                data.get("leads") or [],
            )
        except (ValueError, TypeError, KeyError) as problem:
            self.send(400, json.dumps({"error": str(problem)}), "application/json")
            return
        self.send(200, json.dumps(outcome), "application/json")

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    print("Break Me Lab is running. Open http://127.0.0.1:8000 in your browser. Ctrl+C to stop.")
    ThreadingHTTPServer(("127.0.0.1", 8000), Lab).serve_forever()
