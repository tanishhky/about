"""One download count across every store that carries a project, as a badge.

GET /api/downloads?p=amber-signal           -> shields.io endpoint JSON: {"schemaVersion": 1, "label": "downloads", "message": "96", ...}
GET /api/downloads?p=amber-signal&detail=1  -> the same, plus each store's own count

Each store counts only its own downloads, so this asks all of them and adds the numbers:
  Open VSX               downloads (Antigravity IDE, Cursor, Windsurf and VSCodium install from here)
  VS Code Marketplace    installs, the figure on the store's own page (its download figure also counts updates)
  JetBrains Marketplace  downloads
  GitHub releases        downloads of the files attached to every release
A README shows it with https://img.shields.io/endpoint?url=https://tanishkyadav.me/api/downloads?p=<project>

The CDN keeps an answer for six hours. When a store does not answer, the reply is an error and is
not cached: the badge never shows a total with a store left out, and the last good total stays served.
Optional environment variable: SHARE_GITHUB_TOKEN, used only to read public release counts at a higher
rate limit; without it, or if GitHub refuses it, the request goes unauthenticated.
Standard library only.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler

PROJECTS = {
    "amber-signal": {
        "openvsx": "tanishhky/amber-signal",
        "vscode": "tanishhky.amber-signal",
        "jetbrains": 37360,
        "github": "tanishhky/amber-signal",
        "color": "FB8B1E",       # the theme's amber
        "labelColor": "070B16",  # the theme's midnight band
    },
}
UA = "tanishkyadav-downloads"
CACHE = "public, s-maxage=21600, stale-while-revalidate=604800, stale-if-error=604800"


def fetch(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read())


def openvsx(name):
    return int(fetch(f"https://open-vsx.org/api/{name}")["downloadCount"])


def vscode(item):
    body = json.dumps({"filters": [{"criteria": [{"filterType": 7, "value": item}]}], "flags": 256}).encode()
    d = fetch("https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery", body,
              {"Content-Type": "application/json", "Accept": "application/json;api-version=7.2-preview.1"})
    stats = {s["statisticName"]: s["value"] for s in d["results"][0]["extensions"][0]["statistics"]}
    return int(stats["install"])


def jetbrains(plugin_id):
    return int(fetch(f"https://plugins.jetbrains.com/api/plugins/{plugin_id}")["downloads"])


def github(repo):
    url = f"https://api.github.com/repos/{repo}/releases?per_page=100"
    plain = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("SHARE_GITHUB_TOKEN", "").strip()
    try:
        releases = fetch(url, headers={**plain, "Authorization": f"Bearer {token}"} if token else plain)
    except urllib.error.HTTPError as e:
        if not token or e.code not in (401, 403):
            raise
        releases = fetch(url, headers=plain)
    return sum(int(a["download_count"]) for r in releases for a in r.get("assets", []))


STORES = {"openvsx": openvsx, "vscode": vscode, "jetbrains": jetbrains, "github": github}


def attempt(fn, arg):
    for tries in (1, 2):
        try:
            return fn(arg)
        except Exception:  # any failure means this store gave no count
            if tries == 2:
                return None


def counts(project):
    wanted = {k: project[k] for k in STORES if k in project}
    with ThreadPoolExecutor(len(wanted)) as pool:
        jobs = {k: pool.submit(attempt, STORES[k], v) for k, v in wanted.items()}
        return {k: j.result() for k, j in jobs.items()}


def short(n):
    for size, unit in ((1_000_000, "M"), (1_000, "k")):
        if n >= size:
            return f"{n / size:.1f}".rstrip("0").rstrip(".") + unit
    return str(n)


class handler(BaseHTTPRequestHandler):
    def reply(self, status, obj, cache):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", cache)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("X-Robots-Tag", "noindex")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        name = q.get("p", [""])[0]
        project = PROJECTS.get(name)
        if not project:
            return self.reply(404, {"error": f"unknown project; known: {', '.join(PROJECTS)}"}, "no-store")
        found = counts(project)
        missing = sorted(k for k, v in found.items() if v is None)
        if missing:
            return self.reply(502, {"error": f"no answer from {', '.join(missing)}"}, "no-store")
        total = sum(found.values())
        body = {"schemaVersion": 1, "label": "downloads", "message": short(total),
                "color": project["color"], "labelColor": project["labelColor"], "cacheSeconds": 21600}
        if q.get("detail", [""])[0] == "1":
            body["total"], body["stores"] = total, found
        self.reply(200, body, CACHE)

    def log_message(self, *args):
        pass
