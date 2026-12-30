import json
import secrets
import time
from http.cookies import SimpleCookie, CookieError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock

from .data import create_database, overview

STATIC = Path(__file__).resolve().parents[1] / "frontend"
FILES = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
         "/style.css": ("style.css", "text/css")}
TTL = 3600


class Academy(ThreadingHTTPServer):
    def __init__(self, port=8000):
        super().__init__(("127.0.0.1", port), Handler)
        self.db = create_database()
        self.codes = {secrets.token_urlsafe(12): uid for uid in (1, 2, 3)}
        self.sessions = {}
        self.lock = Lock()

    def server_close(self):
        super().server_close()
        if hasattr(self, "db"):
            self.db.close()


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, mime="application/json", cookie=None):
        if isinstance(body, dict):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def dispatch(self):
        host = f"127.0.0.1:{self.server.server_port}"
        if self.headers.get("Host") != host or self.headers.get("Origin", "http://" + host) != "http://" + host:
            return self.reply(403, {"error": "Invalid origin"})
        if self.command == "GET" and self.path in FILES:
            filename, mime = FILES[self.path]
            return self.reply(200, (STATIC / filename).read_bytes(), mime)
        if "?" in self.path:
            return self.reply(400, {"error": "Query parameters are not supported"})
        cookies = SimpleCookie()
        cookies.load(self.headers.get("Cookie", ""))
        token = cookies["academy"].value if "academy" in cookies else ""
        if self.command == "POST":
            if self.headers.get_content_type() != "application/json":
                return self.reply(415, {"error": "Expected JSON"})
            if self.path == "/api/logout":
                with self.server.lock:
                    self.server.sessions.pop(token, None)
                return self.reply(200, {}, cookie="academy=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict")
            if self.path == "/api/login":
                return self.login(token)
        if self.command == "GET" and self.path == "/api/assessments":
            with self.server.lock:
                uid, expiry = self.server.sessions.get(token, (None, 0))
                if expiry <= time.monotonic():
                    self.server.sessions.pop(token, None)
                    return self.reply(401, {"error": "Sign in required"})
                result = overview(self.server.db, uid)
            if result is None:
                return self.reply(403, {"error": "Manager access required"})
            return self.reply(200, result)
        self.reply(404, {"error": "Route not found"})

    def login(self, old_token):
        size = int(self.headers.get("Content-Length", "0"))
        if not 0 < size <= 512:
            raise ValueError
        payload = json.loads(self.rfile.read(size))
        if not isinstance(payload, dict) or set(payload) != {"code"} or not isinstance(payload["code"], str):
            raise ValueError
        uid = self.server.codes.get(payload["code"])
        if not uid:
            return self.reply(401, {"error": "Invalid code"})
        token = secrets.token_urlsafe(32)
        now = time.monotonic()
        with self.server.lock:
            sessions = self.server.sessions
            for key, (_, expiry) in list(sessions.items()):
                if expiry <= now or key == old_token:
                    del sessions[key]
            sessions[token] = (uid, now + TTL)
        self.reply(200, {}, cookie=f"academy={token}; Path=/; Max-Age={TTL}; HttpOnly; SameSite=Strict")

    def do_GET(self):
        try:
            self.dispatch()
        except (ValueError, CookieError):
            self.reply(400, {"error": "Invalid request"})
        except Exception:
            self.log_error("Request failed")
            self.reply(500, {"error": "Request failed"})

    do_POST = do_GET


if __name__ == "__main__":
    with Academy() as server:
        print("http://127.0.0.1:8000 — local demo access codes", flush=True)
        for code, uid in server.codes.items():
            print({1: "Product Design", 2: "Engineering", 3: "Employee"}[uid], code, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
