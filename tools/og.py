#!/usr/bin/env python3
"""Render 1200x630 social preview images into assets/img/og/ with headless Chrome.

Usage: python3 tools/og.py [name ...]   (needs Google Chrome; run after tools/cardfigs.py and before
build.py, which stamps each card's content hash onto its og:image URL so LinkedIn fetches the new image).
Names limit the run to those cards, e.g. `python3 tools/og.py avgo`, so the others are left byte for byte.

Every card's right side shows the page's own work: a paper figure, or for pages without one a chart
from tools/cardfigs.py. Only the home card carries the headshot. The left side is the page's room
masthead (tools/palettes.py), so a shared link shows the same colors as the page it opens.
"""
import csv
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


ONLY = set(sys.argv[1:])


def shoot(html_text, name):
    if ONLY and name not in ONLY:
        return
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


def case_chart(c):
    """Right panel for a case study: the year's close, the target, the call and the day it was hit,
    in the room's figure colors with the status green for the hit."""
    ch = c["chart"]
    with open(os.path.join(ROOT, "tools", "carddata", ch["prices"])) as fh:
        rows = [(r["date"], float(r["close"])) for r in csv.DictReader(fh)]
    lt = PAL.PALETTES[PAL.ROOMS["projects"]]["light"]
    ink, ink2, rule, mark, hit = lt["figInk"], lt["figInk2"], lt["rule"], SERIES["projects"][0], lt["ssrn"]
    from datetime import date
    (cd, cpx), (hd, hpx), pt = ch["call"], ch["hit"], ch["target"]
    W, H, L, R, T, B = 468, 388, 46, 14, 30, 30
    y0, y1 = ch["y"]
    start, end = date(int(rows[0][0][:4]), 1, 1), date.fromisoformat(ch["horizon_end"])
    X = lambda d: L + (date.fromisoformat(d) - start).days / (end - start).days * (W - L - R)
    Y = lambda v: T + (y1 - v) / (y1 - y0) * (H - T - B)
    days = [d for d, _ in rows].index(hd) - [d for d, _ in rows].index(cd)
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="font-family:JetBrains Mono,monospace">']
    o.append(f'<rect x="{X(cd):.1f}" y="{T}" width="{W - R - X(cd):.1f}" height="{H - T - B}" fill="{mark}" opacity="0.08"/>')
    for v in ch["ticks"]:
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{rule}"/>'
                 f'<text x="{L - 8}" y="{Y(v) + 5:.1f}" text-anchor="end" font-size="14" fill="{ink2}">{v}</text>')
    for m, lab in ((1, "JAN"), (4, "APR"), (7, "JUL"), (10, "OCT")):
        o.append(f'<text x="{X(date(start.year, m, 1).isoformat()):.1f}" y="{H - 8}" font-size="14" fill="{ink2}">{lab}</text>')
    o.append(f'<line x1="{X(cd):.1f}" x2="{W - R}" y1="{Y(pt):.1f}" y2="{Y(pt):.1f}" stroke="{mark}" stroke-width="2" stroke-dasharray="7 6"/>')
    o.append('<polyline fill="none" stroke="' + ink + '" stroke-width="2.4" stroke-linejoin="round" points="'
             + " ".join(f"{X(d):.1f},{Y(v):.1f}" for d, v in rows) + '"/>')
    o.append(f'<circle cx="{X(cd):.1f}" cy="{Y(cpx):.1f}" r="6" fill="#fff" stroke="{mark}" stroke-width="3"/>'
             f'<text x="{X(cd) - 10:.1f}" y="{Y(pt) - 12:.1f}" text-anchor="end" font-size="16" font-weight="700" fill="{mark}">PT {pt:.0f}</text>'
             f'<text x="{X(cd) - 10:.1f}" y="{Y(pt) + 10:.1f}" text-anchor="end" font-size="15" fill="{ink2}">CALL {cpx:.2f}</text>')
    o.append(f'<circle cx="{X(hd):.1f}" cy="{Y(hpx):.1f}" r="8" fill="{hit}" stroke="#fff" stroke-width="3"/>'
             f'<text x="{X(hd) + 14:.1f}" y="{Y(hpx) - 24:.1f}" font-size="16" font-weight="700" fill="{hit}">HIT {hpx:.2f}</text>'
             f'<text x="{X(hd) + 14:.1f}" y="{Y(hpx) - 6:.1f}" font-size="15" fill="{ink2}">DAY {days}</text></svg>')
    return (f'<div class="r chart"><div class="ct">{html.escape(c["outcome"]["status"])} in {days} trading days</div>'
            f'<div class="cs">{html.escape(c["ticker"])} daily close, {start.year}. Called at {cpx:.2f} on '
            f'{date.fromisoformat(cd).day} {date.fromisoformat(cd):%b}, target {pt:.0f} by {end:%b %Y}</div>{"".join(o)}</div>')


def nyc311_chart():
    """Right panel for the NYC 311 story: heat and hot water complaints by month, the finding the card states."""
    import json
    with open(os.path.join(ROOT, "assets", "data", "nyc311.json")) as fh:
        D = json.load(fh)
    i = D["families"].index("Heat & Hot Water")
    v = [sum(D["mb"][0][i][j][m] for j in range(len(D["boroughs"]))) for m in range(12)]
    f = D["findings"]
    lt = PAL.PALETTES[PAL.ROOMS["projects"]]["light"]
    ink2, rule, key = lt["figInk2"], lt["rule"], SERIES["projects"][0]
    W, H, L, R, T, B = 468, 388, 54, 10, 30, 30
    top = 100000 * (max(v) // 100000 + 1)
    cw = (W - L - R) / 12
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="font-family:JetBrains Mono,monospace">']
    for t in range(0, top + 1, top // 4):
        y = T + (H - T - B) * (1 - t / top)
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{rule}"/>'
                 f'<text x="{L - 8}" y="{y + 5:.1f}" text-anchor="end" font-size="14" fill="{ink2}">{f"{t // 1000}k" if t else "0"}</text>')
    for m, x in enumerate(v):
        h = (H - T - B) * x / top
        o.append(f'<rect x="{L + m * cw + cw * .14:.1f}" y="{H - B - h:.1f}" width="{cw * .72:.1f}" height="{max(h, 1.5):.1f}" rx="3" fill="{key}"/>')
    for m, lab in ((0, "JAN"), (3, "APR"), (6, "JUL"), (9, "OCT")):
        o.append(f'<text x="{L + m * cw + 2:.1f}" y="{H - 8}" font-size="14" fill="{ink2}">{lab}</text>')
    o.append("</svg>")
    return (f'<div class="r chart"><div class="ct">December runs {f["heat_dec_aug"]:.0f}x August</div>'
            f'<div class="cs">Heat and hot water complaints to NYC 311 by month, 2024</div>{"".join(o)}</div>')


def binrisk_chart():
    """Right panel for the binary-contract risk page: 99% VaR exception rates, engine against historical simulation."""
    import json
    with open(os.path.join(ROOT, "assets", "data", "binrisk.json")) as fh:
        D = json.load(fh)
    m = {(r["model"], r["side"]): r["rate"] for r in D["main"]}
    lt = PAL.PALETTES[PAL.ROOMS["projects"]]["light"]
    ink2, ink3, rule, key, mark = lt["figInk2"], lt["figInk2"], lt["rule"], SERIES["projects"][0], SERIES["projects"][0]
    W, H, L, R, T, B = 468, 388, 54, 10, 40, 56
    top = 0.025
    Y = lambda v: T + (H - T - B) * (1 - v / top)
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" style="font-family:JetBrains Mono,monospace">']
    for t in (0, 0.01, 0.02):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{rule}"/>'
                 f'<text x="{L - 8}" y="{Y(t) + 5:.1f}" text-anchor="end" font-size="14" fill="{ink2}">{t * 100:g}%</text>')
    groups = [("l", "LONG"), ("s", "SHORT")]
    gw = (W - L - R) / 2
    for g, (side, lab) in enumerate(groups):
        for k, (model, name, fill) in enumerate((("HS", "HIST. SIM.", "#9AA0AE"), ("BIN", "ENGINE", key))):
            v = m[(model, side)]
            x = L + g * gw + 26 + k * 82
            o.append(f'<rect x="{x:.1f}" y="{Y(v):.1f}" width="64" height="{Y(0) - Y(v):.1f}" rx="4" fill="{fill}"/>'
                     f'<text x="{x + 32:.1f}" y="{Y(v) - 8:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="{ink2 if model == "HS" else mark}">{v * 100:.2f}%</text>'
                     f'<text x="{x + 32:.1f}" y="{H - B + 20:.1f}" text-anchor="middle" font-size="12" fill="{ink2}">{name}</text>')
        o.append(f'<text x="{L + g * gw + gw / 2:.1f}" y="{H - 10}" text-anchor="middle" font-size="14" font-weight="700" fill="{ink2}">{lab}</text>')
    o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(0.01):.1f}" y2="{Y(0.01):.1f}" stroke="{mark}" stroke-width="2" stroke-dasharray="7 6"/>'
             "</svg>")
    n = D["n"]["nEvalDays"]
    return (f'<div class="r chart"><div class="ct">Closest of six models to 1%</div>'
            f'<div class="cs">Share of {n} contract-days its 99% VaR was exceeded. Dashed: the 1% target</div>{"".join(o)}</div>')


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
    for c in C.CASES:
        chip_html = f'<span class="chip ssrn">\u2713 {html.escape(c["outcome"]["status"])}, {html.escape(c["outcome"]["date"])}</span>'
        shoot(page("projects", chip_html, f'{c["short"]}: {c["rating"]}, target {c["chart"]["target"]:.0f}', c["card"], case_chart(c)), c["slug"])
    D311 = __import__("json").load(open(os.path.join(ROOT, "assets", "data", "nyc311.json")))["findings"]
    shoot(page("projects", '<span class="chip">Data story, NYC Open Data</span>', "What New York asked 311 for in 2024",
               f"{D311['rows']:,} service requests, read four ways: what, when, where and how fast.", nyc311_chart()), "nyc-311")
    shoot(page("projects", '<span class="chip">Risk engine, Polymarket and Kalshi</span>', "Market risk for contracts that pay $1 or nothing",
               f"A one-day VaR engine in log-odds with settlement jumps, backtested on {__import__('json').load(open(os.path.join(ROOT, 'assets', 'data', 'binrisk.json')))['n']['nEvalContracts']} resolved contracts.", binrisk_chart()), "binary-risk")
    for p in C.PAPERS:
        f0 = p["figures"][0][0]
        right = fig(f0) if not f0.startswith("svg:") else chart("research", p["slug"])
        kind = {"journal": "", "ssrn": " ssrn", "working": " working", "plain": " plain"}[p["chip_kind"]]
        shoot(page("research", f'<span class="chip{kind}">{html.escape(p["chip"])}</span>', p["short"], p["card_finding"], right), p["slug"])


if __name__ == "__main__":
    main()
