"""Local preview server: serves the site the way Vercel does (clean URLs).

    python3 tools/preview_server.py [port]        default port 8792

Add ?mode=light or ?mode=dark to force a theme, for screenshots; otherwise
the page follows the system setting and its own toggle, as on the live site.
"""
import http.server
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _choice(self):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        return {"mode": q["mode"][0]} if "mode" in q else {}

    def _html_file(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        rel = path.strip("/") or "index"
        for cand in (ROOT / rel, ROOT / f"{rel}.html", ROOT / rel / "index.html"):
            if cand.is_file() and cand.suffix == ".html":
                return cand
        if "." not in rel.rsplit("/", 1)[-1]:
            return ROOT / "404.html"
        return None

    def do_GET(self):
        page = self._html_file()
        if page is None:
            return super().do_GET()
        html = page.read_text(encoding="utf-8")
        mode = self._choice().get("mode")
        if mode in ("light", "dark"):
            html = html.replace("<html ", f'<html data-theme="{mode}" ', 1)
            # site.js (deferred) clears data-theme when nothing is stored; DOMContentLoaded runs after it.
            html = html.replace("</body>", f'<script>document.addEventListener("DOMContentLoaded",function(){{document.documentElement.setAttribute("data-theme","{mode}")}})</script></body>', 1)
        body = html.encode("utf-8")
        self.send_response(404 if page.name == "404.html" else 200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8792
    print(f"http://localhost:{port}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
