"""Local-only status viewer for a synthetic, single-slot task."""
import argparse
import json
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import time
import webbrowser


class Task:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.state, self.number, self.progress = "idle", 0, 0
        self.started = self.deadline = 0
        self.events = []

    def record(self, state):
        self.state = state
        self.events.append({"run": self.number, "state": state})
        self.events = self.events[-12:]

    def snapshot(self):
        now = self.clock()
        if self.state == "running":
            self.progress = min(100, max(0, int((now - self.started) / 8 * 100)))
            if self.progress == 100:
                self.record("succeeded")
        elif self.state == "cancelling" and now >= self.deadline:
            self.record("cancelled")
        return {"state": self.state, "run": self.number, "progress": self.progress,
                "slotOccupied": self.state in ("running", "cancelling"),
                "events": list(self.events)}

    def command(self, action):
        self.snapshot()
        if action == "start" and self.state not in ("running", "cancelling"):
            self.number += 1
            self.progress, self.started = 0, self.clock()
            self.record("running")
        elif action == "cancel" and self.state == "running":
            self.deadline = self.clock() + 0.7
            self.record("cancelling")
        else:
            return False
        return True


PAGE = Path(__file__).with_name("index.html").read_text(encoding="utf-8")


def make_server(port, task=None):
    task = Task() if task is None else task
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send(self, status, content, kind="application/json"):
            if kind == "application/json":
                content = json.dumps(content)
            raw = content.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(raw)

        def allowed(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.allowed():
                return self.send(403, {"error": "Invalid host"})
            if self.path == "/":
                self.send(200, PAGE.replace("__DEMO_TOKEN__", token), "text/html")
            elif self.path == "/api/status":
                self.send(200, task.snapshot())
            else:
                self.send(404, {"error": "Not found"})

        def do_POST(self):
            if not self.allowed() or not secrets.compare_digest(
                self.headers.get("X-Demo-Token", ""), token
            ):
                return self.send(403, {"error": "Invalid request"})
            action = {"/api/start": "start", "/api/cancel": "cancel"}.get(self.path)
            if not action:
                return self.send(404, {"error": "Not found"})
            self.send(200 if task.command(action) else 409, task.snapshot())

    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="open the default browser")
    args = parser.parse_args()
    with make_server(args.port) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"Open {url} (Ctrl+C to stop)", flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
