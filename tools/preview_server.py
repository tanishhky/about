"""Local preview server: serves the site the way Vercel does (clean URLs).

    python3 tools/preview_server.py [port]        default port 8792

It can also show any page in a candidate palette from assets/css/palettes.css
without touching the built HTML. The palette and mode come from the query
string (?palette=cyanotype&mode=dark), or else from the cookies of the same
names, which the palette picker at /preview/ sets, so links clicked inside a
previewed page keep the palette.
"""
import http.cookies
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
        jar = http.cookies.SimpleCookie(self.headers.get("Cookie", ""))
        pick = {}
        for key in ("palette", "mode"):
            if key in q:
                pick[key] = q[key][0]
            elif key in jar:
                pick[key] = jar[key].value
        return pick

    def _html_file(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if path.startswith("/preview"):
            return None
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
        pick = self._choice()
        palette = pick.get("palette", "")
        if palette and palette != "current":
            mode = "dark" if pick.get("mode") == "dark" else "light"
            html = html.replace("<html ", f'<html data-palette="{palette}" data-theme="{mode}" ', 1)
            link = '<link rel="stylesheet" href="/assets/css/palettes.css?dev">'
            html = html.replace("</head>", link + "</head>", 1)
            # site.js (deferred) clears data-theme when nothing is stored; DOMContentLoaded runs after it.
            html = html.replace("</body>", f'<script>document.addEventListener("DOMContentLoaded",function(){{document.documentElement.setAttribute("data-theme","{mode}")}})</script></body>', 1)
        elif pick.get("mode") in ("light", "dark"):
            mode = pick["mode"]
            html = html.replace("<html ", f'<html data-theme="{mode}" ', 1)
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
    print(f"http://localhost:{port}/preview/")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
