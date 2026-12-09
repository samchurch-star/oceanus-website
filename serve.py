#!/usr/bin/env python3
"""Local preview server: serves ./public with clean URLs and applies redirects.csv (301s).
Usage: python3 serve.py [port]   (default 8080)"""
import csv, sys, urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
RULES = [(r["old_url"], r["new_url"]) for r in csv.DictReader(open(ROOT / "redirects.csv", encoding="utf-8"))]

def page_exists(path):
    """Case-sensitive check (macOS disks are case-insensitive; production hosts are not)."""
    rel = path.strip("/")
    pages = {"" if (r := f.parent.relative_to(PUBLIC).as_posix()) == "." else r for f in PUBLIC.rglob("index.html")}
    return rel in pages

def find_redirect(path):
    for old, new in RULES:
        if old.endswith("/*"):
            if path.startswith(old[:-1]):
                return new
        elif path.rstrip("/") == old.rstrip("/"):
            return new
    return None

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(PUBLIC), **kw)

    def _route(self):
        raw = urllib.parse.urlsplit(self.path).path
        path = urllib.parse.unquote(raw)
        target = find_redirect(path)
        # Only redirect when no real page exists at that path (same as Netlify's non-forced rules).
        if target and not page_exists(path):
            self.send_response(301)
            self.send_header("Location", target)
            self.end_headers()
            return True
        if raw != "/" and raw.endswith("/") and page_exists(path):
            self.send_response(301)
            self.send_header("Location", raw.rstrip("/"))
            self.end_headers()
            return True
        # clean URLs: /services/sump-pumps -> /services/sump-pumps/index.html without a trailing-slash hop
        if raw != "/" and page_exists(path):
            self.path = raw.rstrip("/") + "/index.html"
        return False

    def do_GET(self):
        if not self._route():
            super().do_GET()

    def do_HEAD(self):
        if not self._route():
            super().do_HEAD()

    def send_error(self, code, message=None, explain=None):
        page = PUBLIC / "404.html"
        if code == 404 and page.exists():
            body = page.read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
            return
        super().send_error(code, message, explain)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    print(f"Serving {PUBLIC} at http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
