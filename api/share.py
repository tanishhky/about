"""Share links for one person, made from the hidden page /share.

POST /api/share  {"who": "...", "page": "/ratewalk", "via": "LinkedIn"}  -> {"code", "url", "reused"}
GET  /api/share  -> {"shares": [...]}, newest first

Both need "Authorization: Bearer <SHARE_KEY>". Each person gets one code; sharing another
page with the same person reuses it, so the traffic report groups what they open. Rows go
to shares.csv in a private GitHub repo; Tanishk's Mac pulls them into its tracking registry
(SecondBrain scripts/track.py sync), which is how the report learns who a code belongs to.
The URL itself names no one: /s/<code> redirects with utm_campaign=<code> (tools/build.py).

Vercel environment variables:
  SHARE_KEY           passphrase typed once per device on /share
  SHARE_GITHUB_TOKEN  fine-grained token: Contents read and write on SHARE_REPO only
  SHARE_REPO          optional, default tanishhky/site-shares
Standard library only. Never log names.
"""
import base64
import csv
import hmac
import io
import json
import os
import re
import secrets
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler

ALPHABET = "23456789abcdefghjkmnpqrstvwxyz"  # same as track.py and the /s/ redirect pattern
CODE_LEN = 6
FIELDS = ["code", "who", "via", "pages", "created"]
FILE = "shares.csv"
SITE = "https://tanishkyadav.me"
PAGE = re.compile(r"(/[a-z0-9-]+){0,3}")  # "" is home; "/ratewalk"; "/research/ratewalk"


def github(method, path, token, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ.get('SHARE_REPO', 'tanishhky/site-shares')}/contents/{path}",
        method=method, data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "tanishkyadav-share"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read() or b"{}")


# What a GitHub refusal means here (shares.csv always exists, so 404 is an access problem).
GITHUB_HINT = {
    401: "the GitHub token is wrong or expired: renew it and update SHARE_GITHUB_TOKEN on Vercel",
    403: "the GitHub token can read but not write: give it Contents read and write",
    404: "the GitHub token cannot see the site-shares repo: give it access to that repo, Contents read and write",
}


def refusal(code):
    return f"GitHub {code}: {GITHUB_HINT[code]}." if code in GITHUB_HINT else f"GitHub {code}."


def load(token):
    f = github("GET", FILE, token)
    text = base64.b64decode(f["content"]).decode("utf-8")
    return list(csv.DictReader(io.StringIO(text))), f["sha"]


def save(token, rows, sha, message):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in FIELDS})
    body = {"message": message, "content": base64.b64encode(out.getvalue().encode("utf-8")).decode()}
    if sha:
        body["sha"] = sha
    github("PUT", FILE, token, body)


def link(code, page):
    return f"{SITE}/s/{code}{page}"


def listing(rows):
    """Rows for the page, newest first, each with its base link."""
    out = [dict(r, url=link(r["code"], "")) for r in rows]
    out.sort(key=lambda r: r["created"], reverse=True)
    return out


def upsert(rows, who, via, page):
    """Add or reuse this person's code. Returns (code, reused, changed)."""
    for r in rows:
        if r["who"].lower() == who.lower():
            pages = [p for p in r["pages"].split("; ") if p]
            if (page or "/") in pages:
                return r["code"], True, False
            r["pages"] = "; ".join(pages + [page or "/"])
            return r["code"], True, True
    taken = {r["code"] for r in rows}
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LEN))
        if code not in taken and not code.startswith("li"):
            break
    rows.append({"code": code, "who": who, "via": via, "pages": page or "/",
                 "created": datetime.now(timezone.utc).date().isoformat()})
    return code, False, True


class handler(BaseHTTPRequestHandler):
    def reply(self, status, obj):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def token(self):
        """The GitHub token if the request carries the right key, else None (and a reply sent)."""
        # Values pasted into Vercel can carry a stray space or line break.
        key = os.environ.get("SHARE_KEY", "").strip()
        gh = os.environ.get("SHARE_GITHUB_TOKEN", "").strip()
        if not key or not gh:
            self.reply(503, {"error": "Share links are not set up yet: SHARE_KEY and SHARE_GITHUB_TOKEN are missing on Vercel."})
            return None
        got = self.headers.get("Authorization", "").strip()
        if not hmac.compare_digest(got.encode(), f"Bearer {key}".encode()):
            self.reply(401, {"error": "Wrong passphrase."})
            return None
        return gh

    def do_GET(self):
        gh = self.token()
        if not gh:
            return
        try:
            rows, _ = load(gh)
        except urllib.error.HTTPError as e:
            return self.reply(502, {"error": f"Could not read the share log ({refusal(e.code)})"})
        except (urllib.error.URLError, KeyError, ValueError):
            return self.reply(502, {"error": "Could not reach the share log."})
        self.reply(200, {"shares": listing(rows)})

    def do_POST(self):
        gh = self.token()
        if not gh:
            return
        try:
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(min(n, 4096)) or b"{}")
        except ValueError:
            return self.reply(400, {"error": "Bad request."})
        who = " ".join(str(data.get("who", "")).split())[:80]
        via = " ".join(str(data.get("via", "")).split())[:40]
        page = str(data.get("page", "")).strip().rstrip("/").lower()
        if not who:
            return self.reply(400, {"error": "Say who the link is for."})
        if not PAGE.fullmatch(page):
            return self.reply(400, {"error": "Unknown page."})
        for attempt in range(3):  # the file's sha guards against two saves at once
            try:
                rows, sha = load(gh)
                code, reused, changed = upsert(rows, who, via, page)
                if changed:
                    save(gh, rows, sha, f"share {code}")
                # The list goes back too: GitHub can serve the old file for a moment after a write.
                return self.reply(200, {"code": code, "url": link(code, page), "reused": reused,
                                        "shares": listing(rows)})
            except urllib.error.HTTPError as e:
                if e.code in (409, 422) and attempt < 2:
                    continue
                return self.reply(502, {"error": f"Could not save the link ({refusal(e.code)})"})
            except (urllib.error.URLError, KeyError, ValueError):
                return self.reply(502, {"error": "Could not reach the share log."})
