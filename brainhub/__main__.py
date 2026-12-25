"""Start the local BCI control lab."""

import argparse
import hmac
import json
import secrets
from contextlib import nullcontext
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .ao_lab import laboratory
from .control import Conflict, Hub
from .sync import EventSync

STATIC = Path(__file__).with_name("static")


class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, mime="application/json; charset=utf-8"):
        if not isinstance(data, bytes):
            data = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(data)

    def local_host(self):
        return self.headers.get("Host") in (
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        )

    def do_GET(self):
        if not self.local_host():
            return self.send(403, {"error": "Host lokal diperlukan."})
        if self.path == "/api/state":
            return self.send(200, self.server.hub.snapshot())
        assets = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/app.js": ("app.js", "text/javascript; charset=utf-8"),
            "/style.css": ("style.css", "text/css; charset=utf-8"),
        }
        if self.path not in assets:
            return self.send(404, {"error": "Tidak ditemukan."})
        name, mime = assets[self.path]
        data = (STATIC / name).read_bytes()
        if name == "index.html":
            data = data.replace(b"__LOCAL_TOKEN__", self.server.token.encode())
        self.send(200, data, mime)

    def do_POST(self):
        if (
            not self.local_host()
            or self.headers.get("Origin") != "http://" + self.headers["Host"]
            or not hmac.compare_digest(self.headers.get("X-Hub-Token", ""), self.server.token)
        ):
            return self.send(403, {"error": "Asal atau token sesi tidak cocok."})
        if self.path not in ("/api/input", "/api/reconnect", "/api/stream", "/api/calibrate"):
            return self.send(404, {"error": "Endpoint tidak dikenal."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 4096:
                raise ValueError("Payload JSON tidak valid.")
            event = json.loads(self.rfile.read(size))
            if not isinstance(event, dict):
                raise TypeError("Event harus berupa objek.")
            if self.path == "/api/reconnect":
                state = self.server.hub.reconnect()
            elif self.path == "/api/calibrate":
                state = self.server.hub.calibrate()
            elif self.path == "/api/stream":
                state = self.server.hub.tick(event)
            else:
                state = self.server.hub.input(event)
            self.send(200, state)
        except Conflict as error:
            self.send(409, {"error": str(error)})
        except (KeyError, TypeError, ValueError, AttributeError):
            self.send(400, {"error": "Format event tidak valid."})

    def log_message(self, fmt, *args):
        if len(args) > 1 and str(args[1]) != "200":
            super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--db", type=Path)
    modes.add_argument(
        "--ao-lab",
        type=Path,
        metavar="AO_BINARY",
        help="Jalankan AO 0.15.9 di repo sementara dengan agent ACP tiruan.",
    )
    parser.add_argument(
        "--codex", action="store_true", help="Aktifkan delegasi Codex melalui login CLI lokal."
    )
    args = parser.parse_args()
    if args.codex and not args.ao_lab:
        parser.error("--codex memerlukan --ao-lab")
    context = laboratory(args.ao_lab.resolve(), codex=args.codex) if args.ao_lab else nullcontext()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server, context as lab:
        database = lab.root / "lab.sqlite3" if lab else args.db or Path(".brainhub/lab.sqlite3")
        database.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        server.hub = Hub(database, lab=lab)
        sync = EventSync(server.hub) if lab else None
        server.token = secrets.token_urlsafe(32)
        mode = "AO + ACP tiruan" if lab else "simulasi lokal"
        if args.codex:
            mode += " + Codex CLI"
        print(f"Brainmaxxing · http://127.0.0.1:{server.server_port} · {mode}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if sync:
                sync.close()
            with server.hub.lock:
                server.hub.db.close()


if __name__ == "__main__":
    main()
