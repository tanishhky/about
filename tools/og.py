#!/usr/bin/env python3
"""Render 1200x630 social preview images into assets/img/og/ with headless Chrome.

Usage: python3 tools/og.py   (needs Google Chrome; run after tools/cardfigs.py and before build.py,
which stamps each card's content hash onto its og:image URL so LinkedIn fetches the new image)

Every card's right side shows the page's own work: a paper figure, or for pages without one a chart
from tools/cardfigs.py. Only the home card carries the headshot. The left side is the page's room
masthead (tools/palettes.py), so a shared link shows the same colors as the page it opens.
"""
import html
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import content as C  # noqa: E402
import palettes as PAL  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = os.path.join(ROOT, "assets", "img", "og")
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&family=Newsreader:ital,opsz,wght@0,6..72,500;1,6..72,400&display=swap">'
CSS = """
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;font-family:Inter,sans-serif;display:flex;overflow:hidden}
.l{flex:1;position:relative;padding:64px 56px 56px 72px;display:flex;flex-direction:column;background:var(--texture),var(--bg);box-shadow:var(--edge);color:var(--ink)}
.r{width:520px;background:var(--mat);border-left:1px solid var(--rule);display:grid;place-items:center;padding:28px}
.r img{width:100%;height:auto;max-height:560px;object-fit:contain}
.r.chart{display:flex;flex-direction:column;justify-content:flex-start;place-items:stretch;padding:30px 26px 16px 26px}
.r.chart .ct{font-family:Newsreader,serif;font-weight:500;font-size:28px;line-height:1.15;color:var(--fig-ink)}
.r.chart .cs{font-size:17px;line-height:1.35;color:var(--fig-ink-2);margin-top:6px}
.r.chart svg{width:100%;height:auto;margin-top:6px}
.chip{align-self:flex-start;font-family:'JetBrains Mono',monospace;font-size:20px;padding:6px 14px;border-radius:999px;background:var(--surface);color:var(--voice);box-shadow:inset 0 0 0 1px var(--rule)}
.chip.ssrn{background:var(--ssrn-bg);color:var(--ssrn)}.chip.working{background:var(--working-bg);color:var(--working)}.chip.plain{background:var(--surface);color:var(--ink-2)}
h1{font-family:Newsreader,serif;font-weight:500;font-size:54px;line-height:1.08;letter-spacing:-.015em;margin-top:26px}
p{font-size:25px;line-height:1.4;color:var(--ink-2);margin-top:22px}
.foot{margin-top:auto;display:flex;justify-content:space-between;align-items:end;font-size:22px;color:var(--ink-3)}
.foot b{font-family:Newsreader,serif;font-weight:500;font-size:30px;color:var(--ink)}
.key{display:inline-flex;gap:5px;margin-right:12px;vertical-align:2px}.key i{width:11px;height:11px;border-radius:2px}
.bar{position:absolute;left:0;top:0;bottom:0;width:10px;background:var(--key)}
"""

# Chart series by room: the first is the page's own result, the second its comparison.
SERIES = {"research": ("#17457A", "#C0371A"), "thesis": ("#1A5A43", "#B02A33"),
          "projects": ("#C2650A", "#2F4A8A"), "press": ("#7A1D2C", "#80611A")}


def room_vars(room):
    pal = PAL.PALETTES[PAL.ROOMS[room]]
    m, lt = pal["mast"], pal["light"]
    v = {"bg": m["bg"], "ink": m["ink"], "ink-2": m["ink2"], "ink-3": m["ink3"], "voice": m["voice"], "key": m["key"],
         "rule": m["rule"], "surface": m["surface"], "ssrn": m["ssrn"], "ssrn-bg": m["ssrnBg"], "working": m["working"],
         "working-bg": m["workingBg"], "mat": lt["figMat"], "fig-ink": lt["figInk"], "fig-ink-2": lt["figInk2"],
         "texture": pal["texture"], "edge": pal["edge"]}
    return ":root{" + "".join(f"--{k}:{val};" for k, val in v.items()) + "}"


KEY = '<span class="key">' + "".join(f'<i style="background:{PAL.PALETTES[PAL.ROOMS[r]]["mast"]["key"]}"></i>' for r in ("research", "thesis", "projects", "press")) + "</span>"



def page(room, chip_html, title, text, right_html):
    return f"""<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{room_vars(room)}{CSS}</style></head>
<body><div class="l"><div class="bar"></div>{chip_html}<h1>{html.escape(title)}</h1><p>{html.escape(text)}</p>
<div class="foot"><b>Tanishk Yadav</b><span>{KEY}tanishkyadav.me</span></div></div>{right_html}</body></html>"""


def shoot(html_text, name):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, dir=ROOT) as f:
        f.write(html_text)
        tmp = f.name
    out = os.path.join(OUT, name + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,630",
                    "--virtual-time-budget=6000", f"--screenshot={out}", "file://" + tmp],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(tmp)
    print("wrote", os.path.relpath(out, ROOT))


def card_chart(room, slug, title, sub):
    """Right panel with a chart from tools/cardfigs.py, inlined so its text uses the page fonts and its
    series take the room's colors (cardfigs draws them in #6d28a8 and #2a9d8f)."""
    with open(os.path.join(ROOT, "assets", "img", "cards", slug + ".svg")) as fh:
        svg = fh.read()
    svg = svg[svg.index("<svg"):]
    mine, other = SERIES[room]
    lt = PAL.PALETTES[PAL.ROOMS[room]]["light"]
    for old, new in (("#6d28a8", mine), ("#2a9d8f", other), ("#16161a", lt["figInk"])):
        svg = svg.replace(old, new)
    return f'<div class="r chart"><div class="ct">{html.escape(title)}</div><div class="cs">{html.escape(sub)}</div>{svg}</div>'


def chart_captions():
    with open(os.path.join(ROOT, "tools", "carddata", "facts.json")) as fh:
        f = json.load(fh)
    cf, ps, th = f["chronofund"], f["pinsight"], f["thesis"]
    from datetime import date
    fmt = lambda iso: f"{date.fromisoformat(iso[:10]).day} {date.fromisoformat(iso[:10]):%b %Y}"
    return {
        "chronofund": ("When annual reports became knowable",
                       f"{cf['n']:,} 10-K filings from {cf['companies']} companies, {cf['first']} to {cf['last']}, "
                       "dated to the SEC acceptance timestamp"),
        "regime-aware": ("Drawdown from peak, 2008 to 2026",
                         "Strategy net of 2/15 fees with a high-water mark, against SPY"),
        "pinsight": ("SPY risk-neutral density",
                     f"Options expiring {fmt(ps['expiry'])}, quotes at the {fmt(ps['last_quote'])} close, "
                     "fitted by PinSight"),
        "driftedge": ("No evidence, no position",
                      "Entry at 35c, target 60c, stop 20c. DriftEdge's own estimator and sizer on hypothetical trades"),
        "regime-detection": ("Traded on what it knew",
                             "Sharpe ratio, 2009 to 2025, with the timing fixed: the overlay against a constant mix at its 39% average exposure, and SPY"),
        "india-state-debt": ("Growth against the cost of debt",
                             "India's 28 states combined, FY2012-13 to FY2023-24: nominal GSDP growth and the effective "
                             "interest rate on debt. RBI data"),
        "thesis": ("Federal interest outlays as a share of receipts",
                   f"Fiscal years {th['first']} to {th['last']}. Public OMB data via FRED; context, not a thesis result"),
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    fig = lambda f: f'<div class="r"><img src="file://{ROOT}/assets/img/research/{f}.png"></div>'
    headshot = f'<div class="r" style="padding:0"><img src="file://{ROOT}/assets/img/headshot-720.jpg" style="width:100%;height:100%;max-height:none;object-fit:cover"></div>'
    cap = chart_captions()
    chart = lambda room, slug: card_chart(room, slug, *cap[slug])
    shoot(page("research", '<span class="chip">MS Financial Engineering, NYU, 2027</span>', C.HERO["tagline"],
               "Rates, equity factors, volatility and market structure. Two SSRN preprints, two working papers, and an MS thesis on the US sovereign debt doom loop.",
               headshot), "home")
    shoot(page("thesis", '<span class="chip">MS thesis, in progress</span>', "The U.S. Sovereign Debt Doom Loop",
               "A point-in-time framework for identification, market pricing, and policy response. Advisor: Prof. David Shimko.",
               chart("thesis", "thesis")), "thesis")
    for pr in C.PROJECTS:
        shoot(page("projects", f'<span class="chip">{html.escape(pr["tag"])}</span>', pr["short"], pr["lede"], chart("projects", pr["slug"])), pr["slug"])
    for p in C.PAPERS:
        f0 = p["figures"][0][0]
        right = fig(f0) if not f0.startswith("svg:") else chart("research", p["slug"])
        kind = {"journal": "", "ssrn": " ssrn", "working": " working", "plain": " plain"}[p["chip_kind"]]
        shoot(page("research", f'<span class="chip{kind}">{html.escape(p["chip"])}</span>', p["short"], p["card_finding"], right), p["slug"])


if __name__ == "__main__":
    main()
