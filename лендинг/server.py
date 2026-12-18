"""Локальная версия Morph Fit. Запуск через python server.py."""
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import sqlite3
import smtplib, ssl
from datetime import datetime, timezone
from email.message import EmailMessage
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("MORPH_DB", Path.home() / ".morph-fit" / "access.sqlite3"))
MAIL_ONLY = os.environ.get("MORPH_MAIL_ONLY") == "1"
ORIGIN = os.environ.get("MORPH_ORIGIN", "")


def notify(email, version):
    """Send only to the configured operator mailbox over authenticated TLS."""
    host = os.environ["SMTP_HOST"]
    message = EmailMessage()
    message["From"] = os.environ["SMTP_FROM"]
    message["To"] = os.environ["MORPH_NOTIFY_TO"]
    message["Subject"] = "Новая заявка Morph Fit"
    message.set_content(f"Электронная почта заявителя: {email}\nСогласие на приглашение, редакция {version}\nВремя UTC {datetime.now(timezone.utc).isoformat()}")
    with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=15) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        smtp.send_message(message)
def settings():
    source = (ROOT / "operator.js").read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(source.split("=", 1)[1].lstrip())[0]


def init_db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS applications (
          email TEXT PRIMARY KEY, consent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          consent_version TEXT NOT NULL, campaign TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS totals (
          source TEXT PRIMARY KEY, count INTEGER NOT NULL)""")
        db.commit()


class Site(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Не записываем IP и URL.

    def end_headers(self):
        if ORIGIN and self.headers.get("Origin") == ORIGIN:
            self.send_header("Access-Control-Allow-Origin", ORIGIN)
            self.send_header("Vary", "Origin")
        super().end_headers()

    def do_OPTIONS(self):
        if self.path != "/api/access" or not ORIGIN or self.headers.get("Origin") != ORIGIN:
            return self.send_error(403)
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlsplit(self.path).path.lstrip("/") or "index.html"
        if not re.fullmatch(r"((?:index|privacy|consent)\.html|(?:features|ui-kit|access|faq|legal)\.css|(?:access|operator)\.js|(?:fonts|assets)/[A-Za-z0-9_-]+\.(?:png|svg|otf|ttf))", path):
            return self.send_error(404)
        file = ROOT / path
        if not file.is_file():
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "application/octet-stream")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(file.stat().st_size))
        self.end_headers()
        self.wfile.write(file.read_bytes())

    def do_POST(self):
        if self.path != "/api/access":
            return self.send_error(404)
        if ORIGIN and self.headers.get("Origin") != ORIGIN:
            return self.send_error(403)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 8192:
                return self.send_error(400)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or data.get("consent") is not True:
                return self.send_error(400)
            email = data.get("email")
            if not isinstance(email, str) or len(email)>254 or not re.fullmatch(r"[^\s@]+@[^\s@.]+(?:\.[^\s@.]+)+",email):
                return self.send_error(400)
            config = settings()
            if data.get("version") != config["version"]:
                return self.send_error(409)
            if config["draft"] and not email.lower().endswith("@example.com"):
                return self.send_error(403)
            if not config["draft"] and not all(os.environ.get(key) for key in
                    ("SMTP_HOST", "SMTP_FROM", "SMTP_USER", "SMTP_PASSWORD", "MORPH_NOTIFY_TO", "MORPH_ORIGIN")):
                return self.send_error(503)
            if MAIL_ONLY:
                if not config["draft"]:
                    notify(email, config["version"])
            else:
                source = data.get("source")
                if source not in ("vk", "yandex"):
                    source = "other"
                with closing(sqlite3.connect(DB)) as db:
                    inserted = db.execute("INSERT INTO applications(email, consent_version, campaign) VALUES(?,?,?) ON CONFLICT(email) DO NOTHING",
                                          (email.lower(), config["version"], "{}"))
                    if inserted.rowcount:
                        if not config["draft"]:
                            notify(email, config["version"])
                        db.execute("INSERT INTO totals VALUES(?,1) ON CONFLICT(source) DO UPDATE SET count=count+1", (source,))
                    db.commit()
        except (ValueError, UnicodeError):
            return self.send_error(400)
        except (sqlite3.Error, smtplib.SMTPException, OSError, KeyError):
            return self.send_error(503)
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        self.wfile.write(b'{"saved":true}')


if __name__ == "__main__":
    if not MAIL_ONLY:
        init_db()
    ThreadingHTTPServer((os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "4238"))), Site).serve_forever()
