#!/usr/bin/env python3
"""Build the static site from tools/content.py.

Usage: python3 tools/build.py
Writes index.html, research.html, research/*.html, thesis.html, cv.html, writing.html,
404.html, sitemap.xml, robots.txt and vercel.json into the repository root.
No dependencies beyond the Python standard library.
"""
import csv
import datetime
import hashlib
import html
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import content as C  # noqa: E402
import palettes as PAL  # noqa: E402

VERSION = "20261215c"
S = C.SITE
BASE = S["base"]


def e(text):
    """Escape text and keep short statistics on one line (t = -3.6, 0.51 to 0.89)."""
    out = html.escape(text, quote=True)
    out = re.sub(r"\b([tp]) = (-?\d)", r"\1&nbsp;=&nbsp;\2", out)
    out = re.sub(r"(\d) (to|vs) (-?\d)", r"\1&nbsp;\2&nbsp;\3", out)
    out = re.sub(r"(-?\d[\d.,]*%?) (pts|bp|pp)\b", r"\1&nbsp;\2", out)
    return out


# ------------------------------------------------------------------ icons
ICON = {
    "pdf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M12 11v6m0 0-2.5-2.5M12 17l2.5-2.5"/></svg>',
    "code": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="m8 7-5 5 5 5M16 7l5 5-5 5"/></svg>',
    "ext": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg>',
}
MOON = '<svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
SUN = '<svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'

NAV = [("Research", "/research"), ("Thesis", "/thesis"), ("Projects", "/projects"), ("CV", "/cv"), ("Writing", "/writing")]
# Each page lives in a room; the room picks the palette (tools/palettes.py).
# Share-link codes: the alphabet of SecondBrain scripts/track.py (no 0, 1, i, l, o, u), six characters.
SHARE_CODE = "[2-9a-hjkmnp-tv-z]{6}"


# ------------------------------------------------------------------ layout
def versioned(asset):
    """Append a short content hash so link-preview caches (LinkedIn, Slack, X) fetch a changed image."""
    path = os.path.join(ROOT, asset.lstrip("/"))
    if not os.path.exists(path):
        return asset
    with open(path, "rb") as fh:
        return f"{asset}?v={hashlib.sha256(fh.read()).hexdigest()[:10]}"


def ga_tags():
    return f"""<script>try{{var q=location.search;if(/[?&]notrack=1(&|$)/.test(q))localStorage.setItem("notrack","1");if(/[?&]notrack=0(&|$)/.test(q))localStorage.removeItem("notrack");if(localStorage.getItem("notrack")==="1")window["ga-disable-{S["ga"]}"]=true}}catch(e){{}}</script>
<script async src="https://www.googletagmanager.com/gtag/js?id={S["ga"]}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{S["ga"]}");</script>
"""


# People whose names link to their own page wherever they appear in visible page text.
PEOPLE_LINKS = [
    (re.compile(r"(?:Prof\.(?: |&nbsp;)+)?(?:David(?: |&nbsp;)+)?Shimko\b"), S["shimko"]),
    (re.compile(r"Muhideen(?: |&nbsp;)+Ogunlowo\b"), S["ogunlowo"]),
    (re.compile(r"Aditya(?: |&nbsp;)+Shah\b"), S["ashah"]),
    (re.compile(r"Tianze(?: |&nbsp;)+Xia\b"), S["txia"]),
    (re.compile(r"Rohit(?: |&nbsp;)+Kakumani\b"), S["rkakumani"]),
]


def link_people(html_text):
    """Link each person in PEOPLE_LINKS in text nodes only: never inside a tag, a link, a script, a style or an SVG."""
    depth = {"a": 0, "script": 0, "style": 0, "svg": 0}
    out = []
    for part in re.split(r"(<[^>]+>)", html_text):
        m = re.match(r"<(/?)([a-zA-Z]+)", part)
        if m:
            tag = m.group(2).lower()
            if tag in depth and not part.endswith("/>"):
                depth[tag] = max(0, depth[tag] + (-1 if m.group(1) else 1))
        elif not any(depth.values()):
            for rx, href in PEOPLE_LINKS:
                part = rx.sub(lambda mm: f'<a href="{href}">{mm.group(0)}</a>', part)
        out.append(part)
    return "".join(out)


def layout(path, title, description, body, og_image="/assets/img/og/home.png", og_type="website", extra_head="", active=None,
           analytics=True):
    url = BASE + (path if path != "/" else "/")
    room = PAL.room_of(active)
    band = PAL.PALETTES[PAL.ROOMS[room]]["mast"]["bg"]
    nav = "".join(
        f'<li><a href="{href}" data-room="{PAL.room_of(label)}"{" aria-current=\"page\"" if active == label else ""}>{label}</a></li>' for label, href in NAV
    )
    body = body.replace('<section class="paper-head"', f'<section class="paper-head mast z-{room}"', 1)
    body = link_people(body)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
<meta name="author" content="Tanishk Yadav">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Tanishk Yadav">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{versioned(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{band}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap">
<link rel="stylesheet" href="/assets/css/site.css?v={VERSION}">
<script>try{{var t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
{extra_head}{ga_tags() if analytics else ""}</head>
<body class="z-{room}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header mast z-{room}">
  <div class="wrap nav-wrap">
    <a class="brand" href="/">Tanishk Yadav</a>
    <nav class="primary-nav" aria-label="Primary"><ul>{nav}</ul></nav>
    <div class="nav-actions">
      <a class="btn btn-small" href="{S["resume"]}">Resume</a>
      <button class="theme-toggle" type="button" aria-label="Switch theme">{MOON}{SUN}</button>
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-row">
    <span>&copy; {date.today().year} Tanishk Yadav. New York, NY.</span>
    <nav aria-label="Footer">
      <a href="mailto:{S["email"]}">Email</a><a href="{S["linkedin"]}">LinkedIn</a><a href="{S["github"]}">GitHub</a><a href="{S["ssrn"]}">SSRN</a><a href="{S["scholar"]}">Google Scholar</a>
    </nav>
  </div>
</footer>
<script src="/assets/js/site.js?v={VERSION}" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ components
def picture(name, alt, cls="", sizes="100vw", loading="lazy"):
    return (
        f'<picture><source srcset="/assets/img/research/{name}.webp" type="image/webp">'
        f'<img src="/assets/img/research/{name}.png" alt="{e(alt)}" class="{cls}" loading="{loading}" decoding="async"></picture>'
    )


def chip(p):
    return f'<span class="chip chip-{p["chip_kind"]}">{e(p["chip"])}</span>'


def regime_svg():
    det = ["CUSUM on z-scored returns", "Cross-sector correlation", "Market breadth", "Return skewness"]
    rows = []
    for i, d in enumerate(det):
        y = 20 + i * 62
        rows.append(f'<rect class="box" x="10" y="{y}" width="240" height="46" rx="9"/><text class="label" x="130" y="{y + 28}" text-anchor="middle">{d}</text>')
        rows.append(f'<path class="arrow" d="M250 {y + 23} C 300 {y + 23}, 300 136, 330 136"/>')
    return f"""<svg class="schematic" viewBox="0 0 900 280" role="img" aria-label="Four stress detectors feed a max-of-top-2 consensus, which drives sector baskets and a de-risking overlay">
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
{''.join(rows)}
<rect class="box-accent" x="330" y="96" width="230" height="80" rx="11"/>
<text class="label" x="445" y="128" text-anchor="middle">Max-of-top-2 consensus</text>
<text class="label-sm" x="445" y="151" text-anchor="middle">acts only when two detectors agree</text>
<path class="arrow" d="M560 136 H 610" marker-end="url(#ah)"/>
<rect class="box" x="612" y="40" width="278" height="76" rx="11"/>
<text class="label" x="751" y="72" text-anchor="middle">Sector baskets</text>
<text class="label-sm" x="751" y="95" text-anchor="middle">GARCH-t volatility terciles, OU half-life</text>
<rect class="box" x="612" y="156" width="278" height="76" rx="11"/>
<text class="label" x="751" y="188" text-anchor="middle">Capital-preservation overlay</text>
<text class="label-sm" x="751" y="211" text-anchor="middle">de-risk to implicit cash</text>
<path class="arrow" d="M751 116 V 154" marker-end="url(#ah)"/>
</svg>"""


def thesis_svg():
    return """<svg class="schematic" viewBox="0 0 980 350" role="img" aria-label="Thesis architecture: Treasury auctions and macro vintages feed a debt book and a real-time data layer, which drive two macro engines that answer three questions">
<defs><marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="arrowhead" d="M0 0 10 5 0 10z"/></marker></defs>
<rect class="box" x="10" y="30" width="230" height="84" rx="11"/>
<text class="label" x="125" y="64" text-anchor="middle">11,000+ Treasury auctions</text>
<text class="label-sm" x="125" y="88" text-anchor="middle">since 1979, bond by bond</text>
<rect class="box" x="10" y="160" width="230" height="84" rx="11"/>
<text class="label" x="125" y="194" text-anchor="middle">61 macro series</text>
<text class="label-sm" x="125" y="218" text-anchor="middle">read point in time</text>
<path class="arrow" d="M240 72 H 272" marker-end="url(#ah2)"/>
<path class="arrow" d="M240 202 H 272" marker-end="url(#ah2)"/>
<rect class="box" x="274" y="30" width="216" height="84" rx="11"/>
<text class="label" x="382" y="64" text-anchor="middle">Debt book</text>
<text class="label-sm" x="382" y="88" text-anchor="middle">effective interest cost, rollover</text>
<rect class="box" x="274" y="160" width="216" height="84" rx="11"/>
<text class="label" x="382" y="194" text-anchor="middle">Real-time data layer</text>
<text class="label-sm" x="382" y="218" text-anchor="middle">as of every historical date</text>
<path class="arrow" d="M490 72 C 515 72, 515 137, 538 137" marker-end="url(#ah2)"/>
<path class="arrow" d="M490 202 C 515 202, 515 137, 538 137" marker-end="url(#ah2)"/>
<rect class="box-accent" x="540" y="84" width="236" height="106" rx="11"/>
<text class="label" x="658" y="118" text-anchor="middle">Two macro engines</text>
<text class="label-sm" x="658" y="142" text-anchor="middle">vector autoregression and</text>
<text class="label-sm" x="658" y="161" text-anchor="middle">regime-switching HMM, on</text>
<text class="label-sm" x="658" y="180" text-anchor="middle">common random numbers</text>
<path class="arrow" d="M776 137 C 794 137, 794 52, 812 52" marker-end="url(#ah2)"/>
<path class="arrow" d="M776 137 H 812" marker-end="url(#ah2)"/>
<path class="arrow" d="M776 137 C 794 137, 794 222, 812 222" marker-end="url(#ah2)"/>
<rect class="box" x="814" y="26" width="156" height="52" rx="9"/><text class="label" x="892" y="57" text-anchor="middle">Identification</text>
<rect class="box" x="814" y="111" width="156" height="52" rx="9"/><text class="label" x="892" y="142" text-anchor="middle">Market pricing</text>
<rect class="box" x="814" y="196" width="156" height="52" rx="9"/><text class="label" x="892" y="227" text-anchor="middle">Policy response</text>
<text class="label-sm" x="490" y="300" text-anchor="middle">Every assumption tested out of sample or stated as a literature range; invariance tests bar lookahead; infeasible paths are reported, never clipped.</text>
</svg>"""


def figure(fig_id, caption, n, loading="lazy"):
    if fig_id == "svg:regime":
        inner = regime_svg()
    else:
        inner = picture(fig_id, caption, loading=loading)
    return f'<figure class="figure">{inner}<figcaption><span class="fig-no">Figure {n}.</span> {e(caption)}</figcaption></figure>'


def thumb(p):
    fid = p["figures"][0][0]
    inner = regime_svg() if fid == "svg:regime" else picture(fid, p["figures"][0][1])
    return f'<div class="thumb">{inner}</div>'


def paper_card(p, thumbnail=True):
    links = [f'<a href="/research/{p["slug"]}">Read the paper</a>', f'<a href="{p["pdf"]}">PDF</a>']
    return f"""<article class="card z-research">
  {f'<a href="/research/{p["slug"]}" tabindex="-1" aria-hidden="true">{thumb(p)}</a>' if thumbnail else ''}
  <div class="card-body">
    <div class="card-meta">{chip(p)}<span>{e(p["date"])}</span></div>
    <h3><a href="/research/{p["slug"]}">{e(p["short"])}</a></h3>
    <p>{e(p["card_finding"])}</p>
    <div class="card-links">{"".join(links)}</div>
  </div>
</article>"""


def project_card(pr):
    return f"""<article class="card z-projects">
  <div class="card-body">
    <div class="card-meta"><span class="chip chip-plain">{e(pr["tag"])}</span></div>
    <h3><a href="/projects/{pr["slug"]}">{e(pr["short"])}</a></h3>
    <p>{e(pr["card"])}</p>
    <div class="card-links"><a href="/projects/{pr["slug"]}">See the project</a></div>
  </div>
</article>"""


def systems():
    """PROJECTS that are systems (not data studies), in SYSTEM_ORDER."""
    by = {pr["slug"]: pr for pr in C.PROJECTS if pr["slug"] not in C.DATA_STUDY_SLUGS}
    assert set(by) == set(C.SYSTEM_ORDER), "every system needs a place in SYSTEM_ORDER"
    return [by[s] for s in C.SYSTEM_ORDER]


def studies():
    return [pr for pr in C.PROJECTS if pr["slug"] in C.DATA_STUDY_SLUGS]


def nyc311_card():
    f = nyc311_data()["findings"]
    return project_card({"slug": "nyc-311", "tag": "Data story", "short": "NYC 311 in 2024",
                         "card": f"{f['rows']:,} service requests to New York's 311 line, read four ways. Heat complaints in December "
                                 f"run {f['heat_dec_aug']:.0f}x August, and the Bronx's slower closes come from what it reports: at "
                                 f"Queens' mix its median falls from {f['bronx_median_h']:.1f} to {f['bronx_median_at_queens_mix_h']:.1f} hours."})


def work_shelf(sh):
    h, trs = sh["head"], []
    for r in sh["rows"]:
        nm = f'<a href="{r["href"]}">{e(r["name"])}</a>' if r.get("href") else f'<span>{e(r["name"])}</span>'
        trs.append(f'<tr><td class="sd">{e(r["date"])}</td><td><span class="tcode">{e(r["code"])}</span></td>'
                   f'<td class="sn">{nm}<small>{e(r["sub"])}</small></td><td class="sw">{e(r["what"])}</td></tr>')
    return (f'<div class="shelf-wrap"><table class="shelf work"><thead><tr><th>{e(h[0])}</th><th aria-label="Type"></th>'
            f'<th>{e(h[1])}</th><th>{e(h[2])}</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>')


def any_card(slug):
    if slug == "nyc-311":
        return nyc311_card()
    if slug == "binary-risk":
        return binrisk_card()
    for p in C.PAPERS:
        if p["slug"] == slug:
            return paper_card(p, thumbnail=False)
    for pr in C.PROJECTS:
        if pr["slug"] == slug:
            return project_card(pr)
    for c in C.CASES:
        if c["slug"] == slug:
            return case_card(c)
    raise KeyError(slug)


def contact_section():
    return f"""<section class="contact" id="contact">
  <div class="wrap contact-grid">
    <div>
      <p class="kicker">Contact</p>
      <h2>Hiring for quantitative research in 2027?</h2>
      <p class="muted" style="margin-top:14px">I am graduating in May 2027 and looking for full-time quantitative research roles. The fastest way to reach me is email.</p>
      <div class="actions" style="margin-top:22px">
        <a class="btn btn-primary" href="mailto:{S["email"]}">{ICON["mail"]} {S["email"]}</a>
        <a class="btn" href="{S["resume"]}">{ICON["pdf"]} Resume (PDF)</a>
      </div>
    </div>
    <ul class="link-list">
      <li><a href="{S["linkedin"]}">LinkedIn <span class="mono">in/tanishkyadav</span></a></li>
      <li><a href="{S["github"]}">GitHub <span class="mono">tanishhky</span></a></li>
      <li><a href="{S["ssrn"]}">SSRN author page <span class="mono">author=8715020</span></a></li>
      <li><a href="{S["scholar"]}">Google Scholar <span class="mono">profile</span></a></li>
    </ul>
  </div>
</section>"""


def person_jsonld():
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Tanishk Yadav",
        "url": BASE + "/",
        "image": BASE + "/assets/img/headshot-720.jpg",
        "email": "mailto:" + S["email"],
        "jobTitle": "MS Financial Engineering candidate",
        "affiliation": {"@type": "CollegeOrUniversity", "name": "New York University"},
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "New York University"},
            {"@type": "CollegeOrUniversity", "name": "SRM University-AP"},
        ],
        "knowsAbout": ["Quantitative finance", "Time-series econometrics", "Fixed income", "Volatility", "Factor models", "Point-in-time data engineering"],
        "sameAs": [S["linkedin"], S["github"], S["ssrn"], S["scholar"]],
    }
    # Google's ProfilePage markup: the home page is about one person, the site's owner.
    page = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "dateModified": datetime.date.today().isoformat(),
        "mainEntity": {k: v for k, v in data.items() if k != "@context"},
    }
    head = '<script type="application/ld+json">' + json.dumps(page) + "</script>\n"
    token = S.get("google_site_verification", "")
    if token:
        head = f'<meta name="google-site-verification" content="{e(token)}">\n' + head
    return head


# ------------------------------------------------------------------ pages
def page_home():
    H = C.HERO
    feat = C.PAPERS[0]
    others = C.PAPERS[1:]
    stats = "".join(f'<a class="stat" href="/{room}" data-room="{room}"><div class="stat-num">{e(n)}</div><div class="stat-label">{e(l)}</div></a>' for n, l, room in H["stats"])
    pillars = "".join(f'<div class="pillar"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in C.THESIS["pillars"])
    scale = "".join(f'<div class="stat"><div class="stat-num">{e(n)}</div><div class="stat-label">{e(l)}</div></div>' for n, l in C.THESIS["scale"])
    home_work = binrisk_card() + "".join(project_card(pr) for pr in systems()) + nyc311_card() + "".join(project_card(pr) for pr in studies())
    principles = "".join(f'<div class="principle"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in C.PRINCIPLES)
    exp = C.EXPERIENCE[0]
    posts = "".join(
        f'<article class="card"><div class="card-body"><div class="card-meta"><span class="chip chip-plain">{e(p["venue"])}</span><span>{e(p["date"])}</span></div>'
        f'<h3><a href="{p["url"]}">{e(p["title"])}</a></h3><p>{e(p["summary"])}</p></div></article>'
        for p in C.POSTS[:2]
    )
    body = f"""
<section class="hero mast z-research">
  <div class="wrap hero-grid">
    <div>
      <p class="kicker">{e(H["kicker"])}</p>
      <h1>Tanishk Yadav</h1>
      <p class="tagline">{e(H["tagline"])}</p>
      <p class="lede">{H["lede_html"]}</p>
      <p class="seeking">{e(H["seeking"])}</p>
      <div class="actions">
        <a class="btn btn-primary" href="/research/{feat["slug"]}">Read the featured paper {ICON["arrow"]}</a>
        <a class="btn" href="{S["resume"]}">{ICON["pdf"]} Resume</a>
        <a class="btn" href="mailto:{S["email"]}">{ICON["mail"]} Email</a>
      </div>
    </div>
    <div class="portrait-wrap">
      <picture><source srcset="/assets/img/headshot-720.webp" type="image/webp"><img class="portrait" src="/assets/img/headshot-720.jpg" alt="Portrait of Tanishk Yadav" width="720" height="720" fetchpriority="high"></picture>
    </div>
  </div>
  <div class="wrap"><div class="stats">{stats}</div></div>
</section>

<section id="latest">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Featured research</p><h2>Start with this paper</h2></div></div>
    <article class="card feature">
      <a class="thumb" href="/research/{feat["slug"]}" tabindex="-1" aria-hidden="true">{picture(feat["figures"][0][0], feat["figures"][0][1], loading="eager")}</a>
      <div class="card-body">
        <div class="card-meta">{chip(feat)}<span>{e(feat["date"])}</span></div>
        <h3><a href="/research/{feat["slug"]}">{e(feat["short"])}</a></h3>
        <p class="question">{e(feat["question"])}</p>
        <p class="finding">{e(feat["card_finding"])}</p>
        <div class="actions">
          <a class="btn btn-primary" href="/research/{feat["slug"]}">Read the paper {ICON["arrow"]}</a>
          <a class="btn" href="{feat["pdf"]}">{ICON["pdf"]} PDF</a>
        </div>
      </div>
    </article>
  </div>
</section>

<section id="research">
  <div class="wrap">
    <div class="section-head">
      <div><p class="kicker">Research</p><h2>Papers, each with its code</h2>
      <p>One more SSRN preprint, two working papers, and one paper whose results I withdrew. Every result is out of sample, and every paper reports what did not work.</p></div>
      <a class="section-link" href="/research">All research {ICON["arrow"].replace('<svg', '<svg style="width:15px;height:15px;display:inline;vertical-align:-2px"')}</a>
    </div>
    <div class="grid-2">{"".join(paper_card(p) for p in others)}</div>
  </div>
</section>

<section class="band mast z-thesis" id="thesis">
  <div class="wrap">
    <p class="kicker">Master's thesis, in progress</p>
    <h2 class="thesis-title">{e(C.THESIS["title"])}</h2>
    <p>{e(C.THESIS["meta"])}</p>
    <div class="pillars">{pillars}</div>
    <div class="scale">{scale}</div>
    <div class="actions"><a class="btn btn-primary" href="/thesis">About the thesis {ICON["arrow"]}</a></div>
  </div>
</section>

<section class="zone z-projects" id="projects">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Projects</p><h2>Calls, and the engineering underneath</h2>
    <p>A case study makes one call and shows what happened. The systems are the engines and live tools behind the papers.</p></div>
    <a class="section-link" href="/projects">All projects {ICON["arrow"].replace('<svg', '<svg style="width:15px;height:15px;display:inline;vertical-align:-2px"')}</a></div>
    <div class="case-strip">{"".join(case_card(c) for c in C.CASES[:3])}</div>
    <div class="grid-2">{home_work}</div>
  </div>
</section>

<section id="principles">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">How I work</p><h2>Three rules every project follows</h2></div></div>
    <div class="grid-3 principles">{principles}</div>
  </div>
</section>

<section class="zone z-press" id="teaching">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Teaching and experience</p><h2>{e(exp["org"])}</h2></div>
    <a class="section-link" href="/cv">Full CV {ICON["arrow"].replace('<svg', '<svg style="width:15px;height:15px;display:inline;vertical-align:-2px"')}</a></div>
    <div class="timeline">
      {"".join(f'<div class="tl-item"><div class="tl-when">{e(w)}</div><div><h3>{e(r)}</h3></div></div>' for r, w in exp["roles"])}
    </div>
    <ul class="prose" style="margin-top:22px">{"".join(f"<li>{e(pt)}</li>" for pt in exp["points"])}</ul>
  </div>
</section>

<section class="zone z-press" id="writing">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Writing</p><h2>Notes and teardowns</h2></div>
    <a class="section-link" href="/writing">All writing {ICON["arrow"].replace('<svg', '<svg style="width:15px;height:15px;display:inline;vertical-align:-2px"')}</a></div>
    <div class="grid-2">{posts}</div>
  </div>
</section>

{contact_section()}
"""
    return layout(
        "/",
        "Tanishk Yadav: Quantitative Research",
        "MS Financial Engineering at New York University (May 2027). Point-in-time quantitative research across rates, equity factors, volatility and market structure: two SSRN preprints, two working papers, and an MS thesis on the US sovereign debt doom loop.",
        body,
        extra_head=person_jsonld(),
    )


def corrections_section():
    short = {p["slug"]: p["short"] for p in C.PAPERS}
    rows = "".join(
        f'''<li><span class="when">{e(c["date"])}</span><div>
<h3><a href="/research/{c["slug"]}">{e(short[c["slug"]])}</a><span class="kind">{e(c["kind"])}</span></h3>
<p><span class="tag">Claim</span><span>{e(c["claim"])}</span></p>
<p><span class="tag">Why</span><span>{e(c["why"])}</span></p>
<p><span class="tag">Now</span><span>{e(c["now"])}</span></p></div></li>'''
        for c in C.CORRECTIONS)
    return f'''<section id="corrections">
  <div class="wrap">
    <p class="kicker">Corrections</p>
    <h2>What did not survive</h2>
    <p class="lede" style="margin-top:12px">Every claim I have withdrawn, retracted or replaced, newest first, with the reason and what stands now. Each paper page says the same.</p>
    <ol class="corrections">{rows}</ol>
  </div>
</section>'''


def page_research_index():
    items = "".join(paper_card(p) for p in C.PAPERS)
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <p class="kicker">Research</p>
    <h1>Research</h1>
    <p class="lede" style="margin-top:16px">Five papers across market structure, rates, factor investing, volatility, and risk overlays. Each links its full PDF and its code. Status words are exact: SSRN preprints and working papers are not peer reviewed. The regime-detection paper's results are withdrawn, and every correction is listed below.</p>
  </div>
</section>
<section style="padding-top:8px;border-top:0">
  <div class="wrap"><div class="grid-2">{items}</div></div>
</section>
{corrections_section()}
<section class="band mast z-thesis">
  <div class="wrap">
    <p class="kicker">In progress</p>
    <h2 class="thesis-title">{e(C.THESIS["title"])}</h2>
    <p>{e(C.THESIS["meta"])}</p>
    <div class="actions" style="margin-top:22px"><a class="btn btn-primary" href="/thesis">About the thesis {ICON["arrow"]}</a></div>
  </div>
</section>
"""
    return layout("/research", "Research: Tanishk Yadav",
                  "Papers by Tanishk Yadav on S&P 500 sector connectedness, Fed-decision forecasting, volatility-managed factors, the variance risk premium, and regime detection, each with PDF and code.",
                  body, active="Research")


def citation_meta(p):
    tags = [
        ("citation_title", p["title"]),
        ("citation_author", "Yadav, Tanishk"),
        ("citation_publication_date", p["pub_date"]),
        ("citation_pdf_url", BASE + p["pdf"]),
        ("citation_abstract_html_url", BASE + "/research/" + p["slug"]),
        ("citation_language", "en"),
    ]
    if p["chip_kind"] == "working":
        tags.append(("citation_technical_report_institution", "NYU Tandon School of Engineering"))
    for k in p["keywords"]:
        tags.append(("citation_keywords", k))
    meta = "".join(f'<meta name="{k}" content="{e(v)}">\n' for k, v in tags)
    ld = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": p["title"][:110],
        "name": p["title"],
        "author": {"@type": "Person", "name": "Tanishk Yadav", "url": BASE + "/"},
        "datePublished": p["pub_date"].replace("/", "-"),
        "abstract": p["abstract"],
        "keywords": ", ".join(p["keywords"]),
        "url": BASE + "/research/" + p["slug"],
        "encoding": {"@type": "MediaObject", "contentUrl": BASE + p["pdf"], "encodingFormat": "application/pdf"},
        "creativeWorkStatus": p["chip"],
    }
    return meta + '<script type="application/ld+json">' + json.dumps(ld) + "</script>\n"


def page_paper(p):
    others = [q for q in C.PAPERS if q["slug"] != p["slug"]]
    actions = [f'<a class="btn btn-primary" href="{p["pdf"]}">{ICON["pdf"]} Download PDF</a>']
    if p["ssrn"]:
        actions.append(f'<a class="btn" href="{p["ssrn"]}">{ICON["ext"]} SSRN</a>')
    actions.append(f'<a class="btn" href="{p["code"]}">{ICON["code"]} Code</a>')
    actions.append('<a class="btn" href="#cite">Cite</a>')
    results = "".join(f'<div class="result"><div class="result-num">{e(n)}</div><div class="result-label">{e(l)}</div></div>' for n, l in p["results"])
    figs = p["figures"]
    first_fig = figure(figs[0][0], figs[0][1], 1, loading="eager")
    rest_figs = "".join(f'<div style="margin-top:28px">{figure(f, c, i + 2)}</div>' for i, (f, c) in enumerate(figs[1:]))
    tags = "".join(f'<span class="chip chip-plain">{e(k)}</span>' for k in p["keywords"])
    jel = f'<p class="small" style="margin-top:12px">JEL: {e(p["jel"])}</p>' if p["jel"] else ""
    bib_id = "bib-" + p["slug"]
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <p class="crumbs"><a href="/research">Research</a> / {e(p["short"])}</p>
    <div class="card-meta">{chip(p)}<span class="status-line">{e(p["status"])}</span></div>
    <h1>{e(p["title"])}</h1>
    <p class="byline"><a href="/">Tanishk Yadav</a>, NYU Tandon School of Engineering, {e(p["date"])}</p>
    <div class="actions">{"".join(actions)}</div>
  </div>
</section>
<section style="padding-top:0;border-top:0">
  <div class="wrap">
    <p class="question narrow">{e(p["question"])}</p>
    <div class="block"><h2>Key results</h2><div class="results n{len(p["results"])}">{results}</div></div>
    <div class="block">{first_fig}</div>
    <div class="block"><h2>Abstract</h2><p class="abstract">{e(p["abstract"])}</p></div>
    {f'<div class="block">{rest_figs}</div>' if rest_figs else ''}
    <div class="block prose"><h2>Methods</h2><ul>{"".join(f"<li>{e(m)}</li>" for m in p["methods"])}</ul></div>
    <div class="block prose"><h2>What it does not show</h2><ul>{"".join(f"<li>{e(l)}</li>" for l in p["limits"])}</ul></div>
    <div class="block"><div class="tags">{tags}</div>{jel}</div>
    <div class="block" id="cite">
      <h2>Cite</h2>
      <details class="cite" open><summary>BibTeX</summary><pre id="{bib_id}">{e(p["bibtex"])}</pre>
      <div class="copy-row"><button class="btn btn-small" type="button" data-copy="{bib_id}" hidden>Copy BibTeX</button></div></details>
    </div>
    <div class="block">
      <div class="author-box">
        <picture><source srcset="/assets/img/headshot-720.webp" type="image/webp"><img src="/assets/img/headshot-720.jpg" alt="" loading="lazy"></picture>
        <div>
          <h3>Tanishk Yadav</h3>
          <p>MS Financial Engineering at New York University, graduating May 2027, and looking for full-time quantitative research roles. My master's thesis measures, in real time, when US debt dynamics turn self-reinforcing.</p>
          <div class="actions"><a class="btn btn-small btn-primary" href="/">See all my work</a><a class="btn btn-small" href="/thesis">The thesis</a><a class="btn btn-small" href="{S["resume"]}">Resume</a></div>
        </div>
      </div>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">More research</p><h2>Other papers</h2></div></div>
    <div class="grid-2">{"".join(paper_card(q) for q in others)}</div>
  </div>
</section>
"""
    return layout(f"/research/{p['slug']}", f"{p['short']}: Tanishk Yadav", p["card_finding"], body,
                  og_image=f"/assets/img/og/{p['slug']}.png", og_type="article", extra_head=citation_meta(p), active="Research")


def page_projects_index():
    secs = [("cases", "Case studies"), ("systems", "Systems"), ("data", "Data studies")] + [(sh["id"], sh["kicker"]) for sh in C.WORK_SHELVES]
    jump = "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in secs)
    shelves = "".join(f"""<section id="{sh['id']}">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">{e(sh['kicker'])}</p><h2>{e(sh['title'])}</h2></div></div>
    {work_shelf(sh)}
  </div>
</section>
""" for sh in C.WORK_SHELVES)
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <p class="kicker">Projects</p>
    <h1>Projects</h1>
    <p class="lede" style="margin-top:16px">Case studies first: each makes one call and shows what happened, judged by the call's own test. Then the systems behind the research, the data studies, course projects on real companies and markets, and the tools I use every day.</p>
    <nav class="jump" aria-label="Sections">{jump}</nav>
  </div>
</section>
<section style="padding-top:8px;border-top:0" id="cases">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Case studies</p><h2>Calls and what happened</h2></div></div>
    {case_shelf()}
  </div>
</section>
<section id="systems">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Systems</p><h2>Engines and live systems</h2></div></div>
    <div class="grid-2">{binrisk_card()}{"".join(project_card(pr) for pr in systems())}</div>
  </div>
</section>
<section id="data">
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Data studies</p><h2>Public data, read closely</h2></div></div>
    <div class="grid-2">{nyc311_card()}{"".join(project_card(pr) for pr in studies())}</div>
  </div>
</section>
{shelves}
<section>
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Research</p><h2>The papers these systems support</h2></div>
    <a class="section-link" href="/research">All research</a></div>
    <div class="grid-2">{"".join(paper_card(p) for p in C.PAPERS[:2])}</div>
  </div>
</section>
"""
    return layout("/projects", "Projects: Tanishk Yadav",
                  "Case studies with dated outcomes, point-in-time data engines, live paper-trading systems, data studies of NYC 311 and India's state debt, valuation course projects and tools by Tanishk Yadav.",
                  body, active="Projects")


def page_project(pr):
    facts = "".join(f'<div class="result"><div class="result-num">{e(n)}</div><div class="result-label">{e(l)}</div></div>' for n, l in pr["facts"])
    extra = "".join(f'<a class="btn" href="{u}">{ICON["ext"]} {e(t)}</a>' for t, u in pr["extra_links"])
    related = "".join(any_card(r) for r in pr["related"])
    figs = "".join(f'<div class="block">{figure(f, c, i + 1, loading="eager" if i == 0 else "lazy")}</div>'
                   for i, (f, c) in enumerate(pr.get("figures", [])))
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <p class="crumbs"><a href="/projects">Projects</a> / {e(pr["short"])}</p>
    <div class="card-meta"><span class="chip chip-plain">{e(pr["tag"])}</span></div>
    <h1>{e(pr["name"])}</h1>
    <p class="byline"><a href="/">Tanishk Yadav</a>, New York University</p>
    <div class="actions"><a class="btn btn-primary" href="{pr["github"]}">{ICON["code"]} Code on GitHub</a>{extra}</div>
  </div>
</section>
<section style="padding-top:0;border-top:0">
  <div class="wrap">
    <p class="question narrow">{e(pr["lede"])}</p>
    <div class="block"><h2>Key facts</h2><div class="results n{len(pr["facts"])}">{facts}</div></div>{figs}
    <div class="block prose"><h2>How it works</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in pr["points"])}</ul></div>
    <div class="block prose"><h2>Built with</h2><p>{e(pr["stack"])}</p></div>
    <div class="block prose"><h2>What it does not show</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in pr["limits"])}</ul></div>
    <div class="block">
      <div class="author-box">
        <picture><source srcset="/assets/img/headshot-720.webp" type="image/webp"><img src="/assets/img/headshot-720.jpg" alt="" loading="lazy"></picture>
        <div>
          <h3>Tanishk Yadav</h3>
          <p>MS Financial Engineering at New York University, graduating May 2027, and looking for full-time quantitative research roles. My master's thesis measures, in real time, when US debt dynamics turn self-reinforcing.</p>
          <div class="actions"><a class="btn btn-small btn-primary" href="/">See all my work</a><a class="btn btn-small" href="/thesis">The thesis</a><a class="btn btn-small" href="{S["resume"]}">Resume</a></div>
        </div>
      </div>
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Related</p><h2>Related work</h2></div></div>
    <div class="grid-2">{related}</div>
  </div>
</section>
"""
    return layout(f"/projects/{pr['slug']}", f"{pr['short']}: Tanishk Yadav", pr["card"], body,
                  og_image=f"/assets/img/og/{pr['slug']}.png", active="Projects")


# ------------------------------------------------------------------ case studies
# A case page is the Projects room with the call and its outcome in the masthead, then the
# evidence in bordered panels. Every color is a room token (classes in site.css), so the page
# follows light and dark mode like the rest of the site.
CHECK = "✓"


def author_box():
    return f"""    <div class="block">
      <div class="author-box">
        <picture><source srcset="/assets/img/headshot-720.webp" type="image/webp"><img src="/assets/img/headshot-720.jpg" alt="" loading="lazy"></picture>
        <div>
          <h3>Tanishk Yadav</h3>
          <p>MS Financial Engineering at New York University, graduating May 2027, and looking for full-time quantitative research roles. My master's thesis measures, in real time, when US debt dynamics turn self-reinforcing.</p>
          <div class="actions"><a class="btn btn-small btn-primary" href="/">See all my work</a><a class="btn btn-small" href="/thesis">The thesis</a><a class="btn btn-small" href="{S["resume"]}">Resume</a></div>
        </div>
      </div>
    </div>"""


def case_prices(c):
    with open(os.path.join(ROOT, "tools", "carddata", c["chart"]["prices"])) as fh:
        return [(r["date"], float(r["close"])) for r in csv.DictReader(fh)]


def day_mon(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b}".upper()


def case_check(c):
    """The outcome tiles must agree with the price file: the hit close, the day count, the move."""
    rows = case_prices(c)
    closes, dates = dict(rows), [r[0] for r in rows]
    (cd, cpx), (hd, hpx), pt = c["chart"]["call"], c["chart"]["hit"], c["chart"]["target"]
    tiles = dict(c["outcome"]["tiles"])
    assert closes[hd] == hpx and hpx >= pt, f"{c['slug']}: hit close must match the price file and reach the target"
    assert not any(v >= pt for d, v in rows if cd < d < hd), f"{c['slug']}: the hit date must be the first close at the target"
    assert str(dates.index(hd) - dates.index(cd)) == tiles["Trading days"], f"{c['slug']}: trading-day count"
    assert tiles["Close"] == f"{hpx:.2f}" and tiles["Move from call"] == f"+{(hpx / cpx - 1) * 100:.1f}%", f"{c['slug']}: tiles"
    return rows, dates.index(hd) - dates.index(cd)


def case_chart(c):
    """Daily close with the call, the target and the hit. Hover data rides in a JSON script tag."""
    ch = c["chart"]
    rows, days = case_check(c)
    (cd, cpx), (hd, hpx), pt = ch["call"], ch["hit"], ch["target"]
    W, H, L, R, T, B = 1000, 340, 48, 96, 22, 34
    pw, ph = W - L - R, H - T - B
    y0, y1 = ch["y"]
    start, end = date(int(rows[0][0][:4]), 1, 1), date.fromisoformat(ch["horizon_end"])
    span = (end - start).days
    X = lambda s: L + (date.fromisoformat(s) - start).days / span * pw
    Y = lambda v: T + (y1 - v) / (y1 - y0) * ph
    o = [f'<svg class="cc" viewBox="0 0 {W} {H}" role="img" aria-labelledby="cc-t-{c["slug"]}" data-l="{L}" data-pw="{pw}" '
         f'data-t="{T}" data-ph="{ph}" data-y0="{y0}" data-y1="{y1}" data-start="{start.isoformat()}" data-span="{span}" data-w="{W}">'
         f'<title id="cc-t-{c["slug"]}">{e(ch["caption"])}</title>']
    o.append(f'<rect class="band" x="{X(cd):.1f}" y="{T}" width="{L + pw - X(cd):.1f}" height="{ph}"/>')
    for v in ch["ticks"]:
        o.append(f'<line class="grid" x1="{L}" x2="{L + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
                 f'<text x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}</text>')
    for m in range(1, 13):
        d1 = date(start.year, m, 1)
        o.append(f'<text x="{X(d1.isoformat()) + 2:.1f}" y="{H - 10}">{d1:%b}</text>'.replace(f">{d1:%b}<", f">{d1:%b}<".upper()))
    o.append(f'<text class="bandlbl" x="{L + pw - 8}" y="{T + 16}" text-anchor="end">{"12-month horizon to " + f"{end:%b %Y}"}</text>'
             .replace(f"12-month horizon to {end:%b %Y}", f"12-MONTH HORIZON TO {end:%b %Y}".upper()))
    o.append(f'<line class="tgt" x1="{X(cd):.1f}" x2="{L + pw}" y1="{Y(pt):.1f}" y2="{Y(pt):.1f}"/>'
             f'<text class="mk strong" x="{L + pw + 8}" y="{Y(pt) + 4:.1f}">PT {pt:.2f}</text>')
    o.append('<polyline class="line" points="' + " ".join(f"{X(d):.1f},{Y(v):.1f}" for d, v in rows) + '"/>')
    cx, cy = X(cd), Y(cpx)
    ly = Y(y1 - 50)
    o.append(f'<line class="cl" x1="{cx:.1f}" x2="{cx:.1f}" y1="{T}" y2="{T + ph}"/><circle class="dot-call" cx="{cx:.1f}" cy="{cy:.1f}" r="5"/>'
             f'<text class="mk strong" x="{cx - 10:.1f}" y="{ly:.1f}" text-anchor="end">CALL {day_mon(cd)}</text>'
             f'<text class="ink" x="{cx - 10:.1f}" y="{ly + 16:.1f}" text-anchor="end">{e(c["rating"])} AT {cpx:.2f}</text>')
    hx, hy = X(hd), Y(hpx)
    o.append(f'<circle class="dot-hit" cx="{hx:.1f}" cy="{hy:.1f}" r="6.5"/>'
             f'<text class="hit strong" x="{hx + 13:.1f}" y="{hy - 14:.1f}">TARGET HIT {day_mon(hd)}</text>'
             f'<text class="ink" x="{hx + 13:.1f}" y="{hy + 2:.1f}">CLOSE {hpx:.2f}, DAY {days}</text>')
    o.append(f'<line class="xh" x1="0" x2="0" y1="{T}" y2="{T + ph}" visibility="hidden"/><circle class="xd" r="4.5" visibility="hidden"/>'
             f'<rect class="hit-area" x="{L}" y="{T}" width="{pw}" height="{ph}"/></svg>')
    data = json.dumps([[d, v] for d, v in rows], separators=(",", ":"))
    return "".join(o) + f'<script type="application/json" class="cc-data">{data}</script>'


def valuation_svg(c):
    vals, (_, spot), pt, (_, hit) = c["valuation"], c["chart"]["call"], c["chart"]["target"], c["chart"]["hit"]
    W, L, R, T, rowh = 1000, 290, 36, 40, 34
    H = T + rowh * len(vals) + 22
    lo = 25 * int(min([v for _, v in vals] + [spot]) // 25)
    hi = 25 * (int(max(hit, pt) // 25) + 1)
    X = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    o = [f'<svg class="cc vp" viewBox="0 0 {W} {H}" role="img" aria-label="{len(vals)} valuation methods against the spot price, the target and the hit">']
    for v in range(lo, hi + 1, 25):
        o.append(f'<text x="{X(v):.1f}" y="16" text-anchor="middle">{v}</text>')
    for i, (name, v) in enumerate(vals):
        y = T + rowh * i + 8
        o.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{y}" y2="{y}"/>'
                 f'<text class="name" x="{L - 16}" y="{y + 5}" text-anchor="end">{e(name)}</text>')
    for v, cls, tcls, lab, anc in ((spot, "ref", "", f"SPOT {spot:.2f}", "start"), (pt, "tgt", "mk strong", f"PT {pt:.0f}", "end"),
                                   (hit, "refh", "hit strong", f"HIT {hit:.2f}", "start")):
        o.append(f'<line class="{cls}" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="26" y2="{H - 18}"/>'
                 f'<text class="{tcls}" x="{X(v) + (6 if anc == "start" else -6):.1f}" y="{H - 4}" text-anchor="{anc}">{lab}</text>')
    for i, (name, v) in enumerate(vals):
        y = T + rowh * i + 8
        o.append(f'<circle class="vdot" cx="{X(v):.1f}" cy="{y}" r="6"><title>{e(name)}: {v}</title></circle>'
                 f'<text class="ink" x="{X(v) + 12:.1f}" y="{y + 4}">{v}</text>')
    return "".join(o) + "</svg>"


def outcome_panel(c):
    o = c["outcome"]
    tiles = "".join(f'<div><span class="ot-l">{e(l)}</span><span class="ot-v">{e(v)}</span></div>' for l, v in o["tiles"])
    return f"""<aside class="outcome" aria-label="Outcome">
        <div class="oh"><span class="olbl">Outcome</span><span class="chip chip-hit">{CHECK} {e(o["status"])}</span></div>
        <div class="odate">{e(o["date"])}</div>
        <div class="otiles">{tiles}</div>
        <p class="onote">{e(o["note"])}</p>
      </aside>"""


def case_card(c):
    o = c["outcome"]
    return f"""<article class="card z-projects case-card">
  <div class="card-body">
    <div class="card-meta"><span class="chip chip-plain">Case study</span><span class="tcode">{e(c["code"])}</span><span class="mono">{e(c["ticker"])}</span></div>
    <h3><a href="/projects/{c["slug"]}">{e(c["name"])}</a></h3>
    <p>{e(c["card"])}</p>
    <div class="card-links"><a href="/projects/{c["slug"]}">See the case</a><a href="{c["report"]}">Report (PDF)</a></div>
  </div>
  <div class="case-card-out">
    <span class="chip chip-hit">{CHECK} {e(o["status"])}</span>
    <span class="cco-v">{e(dict(o["tiles"])["Close"])}</span>
    <span class="cco-l">close on {e(o["date"])}, against a {e(c["target"])} target</span>
  </div>
</article>"""


def case_shelf():
    rows = [(f'/projects/{c["slug"]}', c["shelf"]["date"], c["code"], c["short"], c["shelf"]["sub"], c["shelf"]["call"],
             c["shelf"]["what"], c["shelf"]["status"]) for c in C.CASES]
    rows += [(None, b["date"], b["code"], b["short"], b["sub"], b["call"], b["what"], b["status"]) for b in C.BRIEFS]
    rows.sort(key=lambda r: datetime.datetime.strptime(r[1], "%d %b %Y"), reverse=True)
    trs = []
    for href, d, code, name, sub, call, what, st in rows:
        nm = f'<a href="{href}">{e(name)}</a>' if href else f"<span>{e(name)}</span>"
        trs.append(f'<tr><td class="sd">{e(d)}</td><td><span class="tcode">{e(code)}</span></td><td class="sn">{nm}<small>{e(sub)}</small></td>'
                   f'<td class="sm">{e(call)}</td><td class="sm">{e(what)}</td><td><span class="chip chip-hit">{CHECK} {e(st)}</span></td></tr>')
    return ('<div class="shelf-wrap"><table class="shelf"><thead><tr><th>Date</th><th aria-label="Type"></th><th>Case</th>'
            f'<th>Call</th><th>What happened</th><th>Status</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>')


def page_case(c):
    chips = "".join(f'<span class="tchip">{e(x)}</span>' for x in c["chips"])
    thesis = "".join(f'<li><span class="n">0{i}</span><p><strong>{e(a)}</strong> {e(b)}</p></li>' for i, (a, b) in enumerate(c["thesis"], 1))
    risks = "".join(f'<tr><td>{e(n)}</td><td>{e(p)}</td><td>{e(i)}</td></tr>' for n, p, i in c["risks"])
    mine = "".join(f"<p>{e(x)}</p>" for x in c["my_part"])
    related = "".join(any_card(r) for r in c["related"])
    body = f"""
<section class="paper-head">
  <div class="wrap case-head">
    <p class="crumbs"><a href="/projects">Projects</a> / <a href="/projects#cases">Case studies</a> / {e(c["short"])}</p>
    <div class="tband"><span class="tcode">{e(c["code"])}</span><span class="ttk">{e(c["ticker"])}</span><span class="tiss">{e(c["issuer"])}</span><span class="tsp"></span>{chips}</div>
    <div class="case-hero">
      <div class="call">
        <p class="kicker">The call</p>
        <p class="callrow"><span class="rating">{e(c["rating"])}</span><span class="ptbig">PT {e(c["target"])}</span></p>
        <p class="callline">{e(c["call_line"])}</p>
        <h1>{e(c["title"])}</h1>
        <p class="lede">{e(c["lede"])}</p>
        <div class="actions"><a class="btn btn-primary" href="{c["report"]}">{ICON["pdf"]} Read the report</a><a class="btn" href="{c["github"]}">{ICON["code"]} Code and model on GitHub</a></div>
      </div>
      {outcome_panel(c)}
    </div>
  </div>
</section>
<section class="case-body">
  <div class="wrap">
    <div class="cpanel"><div class="cph"><span>Price, {c["chart"]["call"][0][:4]}, daily close, USD</span><span class="cph-r">Hover for values</span></div>
      <div class="cpb case-chart">{case_chart(c)}<div class="cc-tip" hidden></div></div>
      <p class="cpcap">{e(c["chart"]["caption"])}</p></div>
    <div class="cgrid">
      <div class="cpanel"><div class="cph"><span><b>01</b>Thesis</span></div><div class="cpb"><ol class="cthesis">{thesis}</ol></div></div>
      <div class="cpanel"><div class="cph"><span><b>02</b>What we said could break it</span></div><div class="cpb">
        <table class="ctable"><thead><tr><th>Risk we named</th><th>Probability</th><th>Impact</th></tr></thead><tbody>{risks}</tbody></table></div></div>
    </div>
    <div class="cpanel"><div class="cph"><span><b>03</b>Valuation, {len(c["valuation"])} methods</span><span class="cph-r">{e(c["valuation_note"])}</span></div>
      <div class="cpb case-chart">{valuation_svg(c)}</div></div>
    <div class="cgrid">
      <div class="cpanel"><div class="cph"><span><b>04</b>My part</span></div><div class="cpb cmine"><p class="cbyline">{e(c["byline"])}</p>{mine}</div></div>
      <div class="cpanel"><div class="cph"><span><b>05</b>Files</span></div><div class="cpb cfiles">
        <a href="{c["report"]}"><span class="fk">PDF</span>{e(c["report_label"])}</a>
        <a href="{c["github"]}"><span class="fk">GH</span>Code, Excel model and data on GitHub</a></div></div>
    </div>
    <p class="cdisc">{e(c["disclaimer"])}</p>
{author_box()}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Related</p><h2>Related work</h2></div></div>
    <div class="grid-2">{related}</div>
  </div>
</section>
"""
    return layout(f"/projects/{c['slug']}", f"{c['short']}: Tanishk Yadav", c["card"], body,
                  og_image=f"/assets/img/og/{c['slug']}.png", active="Projects")


# ------------------------------------------------------------------ NYC 311 data story
# A static page over assets/data/nyc311.json (tools/nyc311_data.py). Charts are drawn in the browser by
# assets/js/nyc311.js so the filters can recut them; every sentence's numbers come from the JSON's
# "findings", and the claims the prose makes are asserted here before the page is written.
def nyc311_data():
    with open(os.path.join(ROOT, "assets", "data", "nyc311.json")) as fh:
        return json.load(fh)


def page_nyc311():
    D = nyc311_data()
    f, fams, bors, r = D["findings"], D["families"], D["boroughs"], D["resp"]
    bx, qn = bors.index("Bronx"), bors.index("Queens")
    noise, heat = fams.index("Noise"), fams.index("Heat & Hot Water")
    # the claims in the "how fast" panel
    assert abs(r["fam_bor"][noise][bx] - r["fam_bor"][noise][qn]) < 0.25, "noise closes in about the same time"
    assert r["fam_bor"][heat][bx] < r["fam_bor"][heat][qn], "heat closes faster in the Bronx"
    assert f["bronx_median_h"] > 3 * f["queens_median_h"]
    gap = f["bronx_median_h"] - f["queens_median_h"]
    assert f["bronx_median_h"] - f["bronx_median_at_queens_mix_h"] > 0.5 * gap, "mix explains most of the gap"
    others = [x for i, x in enumerate(f["seasonal_ratio"]) if i != heat]
    assert max(others) < 3 < f["seasonal_ratio"][heat], "only heat swings more than 3x"
    go = lambda name, label: f'<button type="button" class="fgo" data-go-fam="{fams.index(name)}">{e(label)}</button>'
    pct = lambda x: f"{x * 100:.0f}%"
    mb = D["mb"]
    tot = [[sum(mb[0][i][j]) + sum(mb[1][i][j]) for j in range(len(bors))] for i in range(len(fams))]
    order = sorted(range(len(fams)), key=lambda i: -sum(tot[i]))
    table = "".join(f'<tr><td>{e(fams[i])}</td>' + "".join(f"<td>{tot[i][j]:,}</td>" for j in range(len(bors)))
                    + f"<td>{sum(tot[i]):,}</td></tr>" for i in order)
    fam_chips = "".join(f'<button type="button" class="fchip" data-fam="{i}" aria-pressed="false">{e(x)}</button>' for i, x in enumerate(fams))
    bor_chips = "".join(f'<button type="button" class="fchip" data-bor="{j}" aria-pressed="false">{e(x)}</button>' for j, x in enumerate(bors))
    tiles = [("Requests", f"{f['rows']:,}"), ("Complaint types", str(f["types"])), ("Agencies", str(f["agencies"])), ("ZIP codes", str(f["zips"]))]
    tiles_html = "".join(f'<div><span class="ot-l">{e(l)}</span><span class="ot-v">{e(v)}</span></div>' for l, v in tiles)

    def panel(n, title, finding, chart_id, note="", extra=""):
        fnd = f'<p class="find"><span>Finding</span>{finding}</p>' if finding else ""
        nt = f'<p class="cpcap">{note}</p>' if note else ""
        return (f'<div class="cpanel"><div class="cph"><span><b>{n:02d}</b>{e(title)}</span><span class="cph-r" data-for="{chart_id}"></span></div>'
                f'<div class="cpb">{fnd}<div class="case-chart" id="{chart_id}"><div class="cc-tip" hidden></div></div>{extra}</div>{nt}</div>')

    body = f"""
<section class="paper-head">
  <div class="wrap case-head">
    <p class="crumbs"><a href="/projects">Projects</a> / <a href="/projects#data">Data studies</a> / NYC 311</p>
    <div class="tband"><span class="tcode">DATA</span><span class="ttk">NYC 311</span><span class="tiss">Calendar 2024 · NYC Open Data</span><span class="tsp"></span><span class="tchip">FRE-GY 6191, NYU</span><span class="tchip">pandas, Plotly Dash</span></div>
    <div class="case-hero">
      <div class="call">
        <p class="kicker">Data story</p>
        <h1 class="story-h1">What New York asked 311 for in 2024</h1>
        <p class="lede">Every service request New Yorkers filed with 311 in 2024: {f['rows']:,} of them, across {f['types']} complaint types and {f['agencies']} city agencies. I grouped them into nine families you can hold in your head and read them four ways: what, when, where and how fast.</p>
        <div class="actions"><a class="btn btn-primary" href="#explore">Explore the data</a><a class="btn" href="#method">How it was built</a></div>
      </div>
      <aside class="outcome neutral" aria-label="The data">
        <div class="oh"><span class="olbl">The data</span><span class="chip chip-plain">2024</span></div>
        <div class="otiles">{tiles_html}</div>
        <p class="onote">{pct(f['closed_share'])} of requests have a usable close time. One Bronx coordinate with {f['burst_rows']:,} reports is set aside. The switch below puts it back.</p>
      </aside>
    </div>
  </div>
</section>
<section class="case-body" id="explore">
  <div class="wrap" id="nyc311" data-src="{versioned("/assets/data/nyc311.json")}">
    <div class="fbar" role="group" aria-label="Filters">
      <div class="frow"><span class="flbl">Family</span><button type="button" class="fchip" data-fam="-1" aria-pressed="true">All</button>{fam_chips}</div>
      <div class="frow"><span class="flbl">Borough</span><button type="button" class="fchip" data-bor="-1" aria-pressed="true">All</button>{bor_chips}
        <label class="fswitch"><input type="checkbox" id="f-burst"> Include the Bronx burst</label></div>
      <p class="fsum" id="f-sum" aria-live="polite"></p>
    </div>
    {panel(1, "What people asked for", f"{e(f['busiest_family'])} is the biggest family, with {pct(f['busiest_family_share'])} of all requests. Click a bar to filter every chart below.", "c-what",
           extra='<details class="cite"><summary>Requests by family and borough (table)</summary><div class="tbl-wrap"><table class="ctable dtable"><thead><tr><th>Family</th>'
                 + "".join(f"<th>{e(b)}</th>" for b in bors) + f'<th>Total</th></tr></thead><tbody>{table}</tbody></table></div></details>')}
    {panel(2, "When in the year", f"Heat and hot water complaints in December run {f['heat_dec_aug']}x August. No other family moves more than 3x between its busiest and quietest month. " + go("Heat & Hot Water", "Show heat only"), "c-month")}
    {panel(3, "When in the week", f"{pct(f['noise_night_share'])} of noise complaints come in between 10pm and 4am. Weekends carry {pct(f['noise_weekend_share'])} of noise, against {pct(f['all_weekend_share'])} of all requests. " + go("Noise", "Show noise only"), "c-week")}
    {panel(4, "Where", f"The Bronx files {pct(f['bronx_share_all'])} of the city's requests but {pct(f['bronx_share_heat'])} of its heat and hot water complaints and {pct(f['bronx_share_housing'])} of its housing repairs. " + go("Heat & Hot Water", "Map heat"), "c-map", note="Each square is about 650 metres across. The stronger the color, the more requests (log scale). The map shows all five boroughs whatever the borough filter says.")}
    {panel(5, "How fast it gets closed", f"The Bronx's median request takes {f['bronx_median_h']:.1f} hours to close, Queens' {f['queens_median_h']:.1f}. Most of the gap is what each borough reports: {pct(f['bronx_heat_housing_share'])} of Bronx requests are heat or housing repairs, which take days, against {pct(f['queens_heat_housing_share'])} in Queens. Give the Bronx Queens' mix of requests and its median falls to {f['bronx_median_at_queens_mix_h']:.1f} hours. Like for like, noise takes about an hour in both, and heat closes faster in the Bronx.", "c-speed",
           note="Median hours from opening to closing, on a log scale. Requests that never closed are left out.")}
    {panel(6, "Every ZIP code", f"A busier ZIP does not wait longer. Across the {f['zips_shown']} ZIPs with at least 500 requests, the rank correlation between volume and median wait is {f['zip_rank_corr']:.2f}.", "c-zip",
           note="Each dot is a ZIP code. Hover for its biggest complaint. Both axes are on a log scale.")}
    {panel(7, "A data problem worth catching", f"{f['burst_rows']:,} residential-noise reports came from a single Bronx coordinate: {pct(f['burst_share_of_noise'])} of all noise complaints. {f['burst_mobile_share'] * 100:.2f}% came through the mobile app and {pct(f['burst_from_sept_share'])} arrived from September on, up to {f['burst_max_day']:,} in one day. The data does not say why, so every chart leaves it out until you switch it on.", "c-burst",
           note="Daily reports from that one coordinate, 2024.")}
    <div class="cpanel" id="method"><div class="cph"><span><b>08</b>How it was built</span></div><div class="cpb cmine">
      <p class="cbyline">Final project for FRE-GY 6191, Financial Technology Visualization Lab, New York University, fall 2026.</p>
      <p>Source: {e(D['source'])}. {f['rows']:,} rows after dropping requests with no borough.</p>
      <p>The 196 complaint types fold into nine families by complaint type and the agency that handles it. Close times come from the created and closed timestamps, and a close before the open is treated as missing.</p>
      <p>The course version is a Jupyter notebook with 12 exploratory graphics and a six-chart Plotly Dash app. This page redraws the same tables as plain SVG, so it loads instantly and needs no server.</p>
    </div></div>
{author_box()}
  </div>
</section>
"""
    js = f'<script src="{versioned("/assets/js/nyc311.js")}" defer></script>'
    return layout("/projects/nyc-311", "NYC 311 in 2024: Tanishk Yadav",
                  f"{f['rows']:,} NYC 311 service requests from 2024, read four ways: what, when, where and how fast.",
                  body, og_image="/assets/img/og/nyc-311.png", active="Projects", extra_head=js)


# ------------------------------------------------------------------ binary-contract market risk
# /projects/binary-risk, the FRE-GY 7801 project. Data: assets/data/binrisk.json, built by tools/binrisk_data.py
# from the binary-book-risk repo (its results/ CSVs, report/data files and the report's generated number
# macros). Charts are SVG drawn here; marks carry data-tip text for the hover in site.js. Every claim the
# prose makes is asserted against the data before the page is written.
BR_MODELS = [("HS", "Historical simulation"), ("N", "Normal, EWMA volatility"), ("FHS-P", "Filtered HS in price"),
             ("FHS-X", "Log-odds diffusion"), ("BIN-S", "+ scheduled settlement"), ("BIN", "+ settlement hazard")]


def binrisk_data():
    with open(os.path.join(ROOT, "assets", "data", "binrisk.json")) as fh:
        return json.load(fh)


def br_pct(x, d=2):
    return f"{x * 100:.{d}f}%"


def br_money(x):
    return f"${abs(x):,.0f}"


def br_backtest(D):
    """Exception rate of 99% VaR with its day-clustered interval, long and short, against the 1% target."""
    rows = {(r["model"], r["side"]): r for r in D["main"]}
    W, L, T, rh = 1000, 236, 44, 40
    H = T + rh * len(BR_MODELS) + 36
    lo, hi = 0.005, 0.025
    o = [f'<svg viewBox="0 0 {W} {H}" class="cc" role="img" aria-label="Exception rate of 99% VaR by model, long and short">']
    for i, (m, name) in enumerate(BR_MODELS):
        y = T + i * rh + rh / 2
        o.append(f'<text x="{L - 14}" y="{y + 5:.0f}" text-anchor="end" class="name{" sel" if m == "BIN" else ""}">{e(name)}</text>')
    for side, title, x0, x1 in (("l", "LONG ONE SHARE", 252, 580), ("s", "SHORT ONE SHARE", 650, 976)):
        X = lambda v, x0=x0, x1=x1: x0 + (v - lo) / (hi - lo) * (x1 - x0)
        o.append(f'<text x="{x0}" y="18" class="ink strong">{title}</text>')
        for t in (0.005, 0.01, 0.015, 0.02, 0.025):
            o.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T - 8}" y2="{H - 30}" class="grid"/>'
                     f'<text x="{X(t):.1f}" y="{H - 10}" text-anchor="middle">{t * 100:g}%</text>')
        o.append(f'<line x1="{X(0.01):.1f}" x2="{X(0.01):.1f}" y1="{T - 8}" y2="{H - 30}" class="tgt"/>')
        if side == "l":
            o.append(f'<text x="{X(0.01) + 6:.1f}" y="{T - 12}" class="mk">TARGET 1%</text>')
        for i, (m, name) in enumerate(BR_MODELS):
            r, y = rows[(m, side)], T + i * rh + rh / 2
            tip = f"{name}, {'long' if side == 'l' else 'short'}: {br_pct(r['rate'])} of days ({br_pct(r['lo'])} to {br_pct(r['hi'])})"
            o.append(f'<g data-tip="{e(tip)}"><rect x="{x0}" y="{y - rh / 2:.0f}" width="{x1 - x0}" height="{rh}" class="hitrow"/>'
                     f'<line x1="{X(r["lo"]):.1f}" x2="{X(r["hi"]):.1f}" y1="{y:.0f}" y2="{y:.0f}" class="ci"/>'
                     f'<circle cx="{X(r["rate"]):.1f}" cy="{y:.0f}" r="{7 if m == "BIN" else 5.5}" class="{"dot-focus" if m == "BIN" else "dot-rest"}"/></g>')
    o.append("</svg>")
    return "".join(o)


def br_settle(D):
    """Exception rate on scheduled-settlement days, long and short, by model."""
    rows = {(r["model"], r["side"]): r for r in D["regime"] if r["group"] == "scheduled resolution"}
    W, L, T, rh, R = 1000, 236, 40, 46, 70
    H = T + rh * len(BR_MODELS) + 30
    top = 0.45
    X = lambda v: L + v / top * (W - L - R)
    o = [f'<svg viewBox="0 0 {W} {H}" class="cc" role="img" aria-label="Exception rate on scheduled-settlement days by model">',
         f'<rect x="{L}" y="8" width="14" height="10" rx="2" class="bar-l"/><text x="{L + 20}" y="18" class="ink">Long</text>'
         f'<rect x="{L + 90}" y="8" width="14" height="10" rx="2" class="bar-s"/><text x="{L + 110}" y="18" class="ink">Short</text>']
    for t in (0, 0.1, 0.2, 0.3, 0.4):
        o.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T - 6}" y2="{H - 26}" class="grid"/>'
                 f'<text x="{X(t):.1f}" y="{H - 8}" text-anchor="middle">{t * 100:.0f}%</text>')
    for i, (m, name) in enumerate(BR_MODELS):
        y = T + i * rh
        o.append(f'<text x="{L - 14}" y="{y + rh / 2 + 2:.0f}" text-anchor="end" class="name{" sel" if m == "BIN" else ""}">{e(name)}</text>')
        for k, side in enumerate(("l", "s")):
            r = rows[(m, side)]
            yy, w = y + 6 + k * 17, max(X(r["rate"]) - L, 1.5)
            tip = f"{name}, {'long' if side == 'l' else 'short'}: exceeded on {br_pct(r['rate'])} of {r['n']:,} settlement days"
            o.append(f'<g data-tip="{e(tip)}"><rect x="{L}" y="{yy:.0f}" width="{w:.1f}" height="14" rx="3" class="bar-{side}"/>'
                     f'<text x="{L + w + 6:.1f}" y="{yy + 11:.0f}" class="val">{br_pct(r["rate"])}</text></g>')
    o.append("</svg>")
    return "".join(o)


def br_fomc(D):
    """Hourly one-day 99% VaR for 10,000 shares of Kalshi's 'Cut 25bps' before the 18 Sep 2024 decision."""
    F = D["fomc"]
    W, L, R = 1000, 70, 20
    pT, pH, dT, dH = 30, 90, 160, 220
    H = dT + dH + 40
    X = lambda hd: L + (hd + 8) / 8 * (W - L - R)
    Yp = lambda v: pT + (1 - v) * pH
    Yd = lambda v: dT + (1 - v / 7000) * dH
    o = [f'<svg viewBox="0 0 {W} {H}" class="cc" role="img" aria-label="Hourly VaR before the September 2024 FOMC decision">',
         f'<rect x="{X(-1):.1f}" y="{pT}" width="{X(0) - X(-1):.1f}" height="{dT + dH - pT}" class="band"/>',
         f'<text x="{X(-1) - 8:.1f}" y="{pT + 12}" text-anchor="end" class="ink">DECISION INSIDE THE 24-HOUR HORIZON</text>']
    for v in (0, 0.5, 1):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Yp(v):.1f}" y2="{Yp(v):.1f}" class="grid"/><text x="{L - 8}" y="{Yp(v) + 4:.1f}" text-anchor="end">{v:g}</text>')
    o.append(f'<text x="{L}" y="{pT - 10}" class="ink">PRICE OF "CUT 25 BP"</text>')
    for v in (0, 2000, 4000, 6000):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Yd(v):.1f}" y2="{Yd(v):.1f}" class="grid"/><text x="{L - 8}" y="{Yd(v) + 4:.1f}" text-anchor="end">{f"{v // 1000}k" if v else "0"}</text>')
    o.append(f'<text x="{L}" y="{dT - 10}" class="ink">ONE-DAY 99% VAR AND REALIZED 24-HOUR LOSS, DOLLARS</text>')
    for d in range(-8, 1):
        o.append(f'<text x="{X(d):.1f}" y="{H - 14}" text-anchor="middle">{d}</text>')
    o.append(f'<text x="{W - R}" y="{H - 0}" text-anchor="end">DAYS BEFORE THE DECISION</text>')
    pts = lambda col, Y: " ".join(f"{X(r[0]):.1f},{Y(r[col]):.1f}" for r in F)
    o.append(f'<polyline points="{pts(1, Yp)}" class="line"/>')
    o.append(f'<polyline points="{pts(2, Yd)}" class="ln-hs"/><polyline points="{pts(3, Yd)}" class="ln-fx"/><polyline points="{pts(4, Yd)}" class="ln-bin"/>')
    for r in F:
        if r[5] > 0:
            o.append(f'<circle cx="{X(r[0]):.1f}" cy="{Yd(r[5]):.1f}" r="2.6" class="loss"/>')
    # legend row
    lx = L + 380
    o.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{dT - 14}" y2="{dT - 14}" class="ln-bin"/><text x="{lx + 28}" y="{dT - 10}" class="ink">Engine (BIN)</text>'
             f'<line x1="{lx + 140}" x2="{lx + 162}" y1="{dT - 14}" y2="{dT - 14}" class="ln-hs"/><text x="{lx + 168}" y="{dT - 10}" class="ink">Hist. sim.</text>'
             f'<line x1="{lx + 260}" x2="{lx + 282}" y1="{dT - 14}" y2="{dT - 14}" class="ln-fx"/><text x="{lx + 288}" y="{dT - 10}" class="ink">Log-odds</text>'
             f'<circle cx="{lx + 380}" cy="{dT - 14}" r="3" class="loss"/><text x="{lx + 388}" y="{dT - 10}" class="ink">Loss</text>')
    step = (X(F[1][0]) - X(F[0][0]))
    for r in F:
        h = -r[0] * 24
        tip = (f"{h:.0f} h before: price {r[1]:.3f} · VaR: engine {br_money(r[4])}, hist. sim. {br_money(r[2])}, log-odds {br_money(r[3])}"
               + (f" · loss {br_money(r[5])}" if r[5] > 0 else ""))
        o.append(f'<rect x="{X(r[0]) - step / 2:.1f}" y="{pT}" width="{step:.1f}" height="{dT + dH - pT}" class="hitrow" data-tip="{e(tip)}"/>')
    o.append("</svg>")
    return "".join(o)


def br_basel(D):
    """Exceptions of the favourite book's 99% VaR in the trailing 250 days, against the Basel zones."""
    B = D["basel"]
    W, L, R, T, Hp = 1000, 60, 90, 20, 260
    H = T + Hp + 34
    t0, t1 = B[0][0], B[-1][0]
    X = lambda t: L + (t - t0) / (t1 - t0) * (W - L - R)
    Y = lambda v: T + (1 - v / 35) * Hp
    o = [f'<svg viewBox="0 0 {W} {H}" class="cc" role="img" aria-label="Basel traffic light for the favourite book">']
    for v in (0, 10, 20, 30):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/><text x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}</text>')
    o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(5):.1f}" y2="{Y(5):.1f}" class="cl"/><text x="{W - R + 6}" y="{Y(5) + 4:.1f}">YELLOW 5</text>'
             f'<line x1="{L}" x2="{W - R}" y1="{Y(10):.1f}" y2="{Y(10):.1f}" class="cl"/><text x="{W - R + 6}" y="{Y(10) + 4:.1f}">RED 10</text>')
    for yr in (2025, 2026):
        if t0 <= yr <= t1:
            o.append(f'<text x="{X(yr):.1f}" y="{H - 10}" text-anchor="middle">{yr}</text><line x1="{X(yr):.1f}" x2="{X(yr):.1f}" y1="{T + Hp}" y2="{T + Hp + 5}" class="grid"/>')
    for col, cls in ((1, "ln-hs"), (2, "ln-fx"), (3, "ln-bin")):
        o.append(f'<polyline points="{" ".join(f"{X(r[0]):.1f},{Y(r[col]):.1f}" for r in B)}" class="{cls}"/>')
    lx = L + 10
    o.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{T + 6}" y2="{T + 6}" class="ln-hs"/><text x="{lx + 28}" y="{T + 10}" class="ink">Hist. sim.</text>'
             f'<line x1="{lx + 120}" x2="{lx + 142}" y1="{T + 6}" y2="{T + 6}" class="ln-fx"/><text x="{lx + 148}" y="{T + 10}" class="ink">Independent outcomes</text>'
             f'<line x1="{lx + 330}" x2="{lx + 352}" y1="{T + 6}" y2="{T + 6}" class="ln-bin"/><text x="{lx + 358}" y="{T + 10}" class="ink">Event factor (EVT)</text>')
    step = X(B[1][0]) - X(B[0][0])
    for r in B:
        yr = int(r[0]); day = (r[0] - yr) * 365.25
        d = datetime.date(yr, 1, 1) + datetime.timedelta(days=int(day))
        tip = f"Window to {d.day} {d:%b %Y}: hist. sim. {r[1]}, independent {r[2]}, event factor {r[3]} exceptions"
        o.append(f'<rect x="{X(r[0]) - step / 2:.1f}" y="{T}" width="{step:.1f}" height="{Hp}" class="hitrow" data-tip="{e(tip)}"/>')
    o.append("</svg>")
    return "".join(o)


def page_binrisk():
    D = binrisk_data()
    n = D["n"]
    main = {(r["model"], r["side"]): r for r in D["main"]}
    shown = [m for m, _ in BR_MODELS]
    # claims in the prose
    for side in "ls":
        gap = {m: abs(main[(m, side)]["rate"] - 0.01) for m in shown}
        assert min(gap, key=gap.get) == "BIN", f"BIN is closest to 1% ({side})"
        assert main[("BIN", side)]["rate"] < main[("HS", side)]["rate"]
    ok_es = [m for m in shown if all(main[(m, sd)]["z2lo"] <= 0 for sd in "ls")]
    assert ok_es == ["BIN"], ok_es
    reg = {(r["group"], r["model"], r["side"]): r for r in D["regime"]}
    nojump = [reg[("scheduled resolution", m, sd)]["rate"] for m in ("HS", "N", "FHS-P", "FHS-X") for sd in "ls"]
    bin_set = [reg[("scheduled resolution", "BIN", sd)]["rate"] for sd in "ls"]
    n_set = reg[("scheduled resolution", "BIN", "l")]["n"]
    assert max(bin_set) < 0.01 < min(nojump)
    assert n["fomcExcJHS"] == n["fomcNJ"] and n["fomcExcJBIN"] == "0"
    lim = {(r["venue"], r["rule"]): r for r in D["limits"]}
    l0, lj = lim[("all", "none")], lim[("all", "jump_var")]
    assert lj["es975"] > l0["es975"] and lj["worst_day"] > l0["worst_day"]
    bk = {(r["book"], r["settle"]): r for r in D["books"]}
    lad = bk[("ladder", True)]
    assert lad["EVT"] < 0.01 < lad["IND"]

    tiles = [("Engine, long", br_pct(main[("BIN", "l")]["rate"])), ("Engine, short", br_pct(main[("BIN", "s")]["rate"])),
             ("Hist. sim., long", br_pct(main[("HS", "l")]["rate"])), ("Hist. sim., short", br_pct(main[("HS", "s")]["rate"]))]
    tiles_html = "".join(f'<div><span class="ot-l">{e(a)}</span><span class="ot-v">{e(b)}</span></div>' for a, b in tiles)
    books = [("ladder", "Ladder"), ("spread", "Spread"), ("basket", "Basket"), ("shortfield", "Short field")]
    book_rows = "".join(f'<tr><td>{e(nm)}</td>' + "".join(f'<td>{br_pct(bk[(b, j)][m])}</td>' for j in (False, True) for m in ("HS", "IND", "EVT"))
                        + "</tr>" for b, nm in books)
    rules = [(("all", "none"), "None"), (("all", "concentration"), "Concentration"), (("all", "resolution"), "Resolution"),
             (("all", "jump_var"), "Jump VaR"), (("all", "all"), "All three")]
    lim_rows = "".join(f'<tr><td>{e(nm)}</td><td>{br_money(lim[k]["mean_gross"])}</td><td>{br_money(lim[k]["worst_day"])}</td>'
                       f'<td>{br_money(lim[k]["q01"])}</td><td>{br_money(lim[k]["es975"])}</td></tr>' for k, nm in rules)

    def panel(num, title, finding, chart, right="", note=""):
        fnd = f'<p class="find"><span>Finding</span>{finding}</p>' if finding else ""
        nt = f'<p class="cpcap">{note}</p>' if note else ""
        return (f'<div class="cpanel"><div class="cph"><span><b>{num:02d}</b>{e(title)}</span><span class="cph-r">{e(right)}</span></div>'
                f'<div class="cpb">{fnd}{chart}</div>{nt}</div>')

    chart = lambda svg: f'<div class="case-chart br-chart">{svg}<div class="cc-tip" hidden></div></div>'
    body = f"""
<section class="paper-head">
  <div class="wrap case-head">
    <p class="crumbs"><a href="/projects">Projects</a> / <a href="/projects#systems">Systems</a> / Binary-contract risk</p>
    <div class="tband"><span class="tcode">RISK</span><span class="ttk">BINARY VAR</span><span class="tiss">Polymarket and Kalshi · {e(n['evalStart'])} to {e(n['evalEnd'])}</span><span class="tsp"></span><span class="tchip">FRE-GY 7801, NYU</span><span class="tchip">Solo project</span></div>
    <div class="case-hero">
      <div class="call">
        <p class="kicker">Risk engine</p>
        <h1 class="story-h1">Market risk for contracts that pay one dollar or nothing</h1>
        <p class="lede">A prediction-market contract settles at 0 or 1, usually on a date fixed in advance, and contracts on one event are tied together. I built a one-day risk engine that moves prices in log-odds, mixes in settlement with a probability estimated from past data, and links contracts through their event, then backtested it on {e(n['nEvalDays'])} contract-days from {e(n['nEvalContracts'])} resolved contracts.</p>
        <div class="actions"><a class="btn btn-primary" href="/papers/yadav-2026-binary-contract-risk.pdf">Read the report (PDF)</a><a class="btn" href="#backtest">See the backtest</a></div>
      </div>
      <aside class="outcome" aria-label="The backtest">
        <div class="oh"><span class="olbl">99% VaR, days exceeded</span><span class="chip chip-hit">{CHECK} Closest to 1%</span></div>
        <div class="otiles">{tiles_html}</div>
        <p class="onote">Share of {e(n['nEvalDays'])} contract-days on which a one-share loss beat the 99% one-day VaR. A model that is right is exceeded on 1% of days.</p>
      </aside>
    </div>
  </div>
</section>
<section class="case-body" id="backtest">
  <div class="wrap">
    {panel(1, "The backtest", f"The engine's VaR is exceeded on {br_pct(main[('BIN','l')]['rate'])} of long days and {br_pct(main[('BIN','s')]['rate'])} of short days, the closest of six models to 1%. Historical simulation is exceeded on {br_pct(main[('HS','l')]['rate'])} and {br_pct(main[('HS','s')]['rate'])}. The engine's expected shortfall is also the only one that is not too small on either side.", chart(br_backtest(D)), "All contract-days", "Dots are exception rates, bars their 95% intervals from resampling whole days. The last two rows add settlement to the log-odds diffusion above them: first scheduled settlement, then the hazard of early settlement.")}
    {panel(2, "Where the others break", f"On the {n_set:,} days a contract was scheduled to settle, models without a settlement jump were exceeded on {br_pct(min(nojump))} to {br_pct(max(nojump))} of them. The engine was exceeded on {br_pct(bin_set[0])} of long days, by design: when the losing outcome has more than a 1% chance, the 99% VaR is the whole stake.", chart(br_settle(D)), "Scheduled-settlement days")}
    {panel(3, "The September 2024 Fed decision, hour by hour", f"Over {n['fomcN']} hourly forecasts for 10,000 shares of Kalshi's “Cut 25bps”, historical simulation was exceeded {n['fomcExcHS']} times and the engine {n['fomcExcBIN']}. In the last {n['fomcNJ']} hours, with the decision inside the horizon, historical simulation was exceeded every hour and the engine never: its VaR was the whole {n['fomcVarBinJ']} position, against {n['fomcVarHsJ']} from historical simulation. The Fed cut by 50 basis points and the contract paid nothing.", chart(br_fomc(D)), "Hourly, Sep 2024", "Dots are the loss over the following 24 hours; hover for each hour's numbers.")}
    {panel(4, "Contracts on one event move together", f"An event factor raises risk for nested ladders and lowers it for baskets of rival outcomes. On settlement days a ladder's VaR under independence was exceeded on {br_pct(lad['IND'])} of days, the event model's on {br_pct(lad['EVT'])}.", f'<div class="tbl-wrap"><table class="ctable dtable"><thead><tr><th rowspan="2">Book</th><th colspan="3">Ordinary days</th><th colspan="3">Settlement days</th></tr><tr><th>Hist. sim.</th><th>Independent</th><th>Event</th><th>Hist. sim.</th><th>Independent</th><th>Event</th></tr></thead><tbody>{book_rows}</tbody></table></div>', "Exception rate of 99% VaR", "A ladder is long nested contracts (Bitcoin above $100,000, $110,000 and $120,000), a spread long the favourite and short the runner-up, a basket long the three likeliest outcomes, a short field short every outcome under five cents.")}
    {panel(5, "A book over two years", f"A book of $100 in every contract priced 0.80 to 0.97, run for {n['bzDays']} days: historical simulation sat in the Basel red zone in {n['bznoneHSRed']}% of 250-day windows, with {n['bznoneHSExc']} exceptions. The event model was green in {n['bznoneEVTGreen']}% and never red, with {n['bznoneEVTExc']}.", chart(br_basel(D)), "Trailing 250 days")}
    {panel(6, "Limits that cut the tail", f"Capping each position's jump-aware VaR at $10 cut the book's expected shortfall from {br_money(l0['es975'])} to {br_money(lj['es975'])} and its worst day from {br_money(l0['worst_day'])} to {br_money(lj['worst_day'])}, while gross exposure fell only from {br_money(l0['mean_gross'])} to {br_money(lj['mean_gross'])}.", f'<div class="tbl-wrap"><table class="ctable dtable"><thead><tr><th>Limit</th><th>Mean gross</th><th>Worst day</th><th>1% day</th><th>ES 97.5%</th></tr></thead><tbody>{lim_rows}</tbody></table></div>', "Favourite book, daily losses", "Limits fixed before they were run. Tail figures are losses in dollars at mid prices; the book's P&amp;L ignores spreads and is not a trading result.")}
    <div class="cpanel"><div class="cph"><span><b>07</b>What it does not show</span></div><div class="cpb cmine">
      <p>The panel marks each contract once a day, so a contract quoted, repriced and settled within a day is one move. Polymarket marks come from 12-hour bars, and only Kalshi supplies spreads and volume.</p>
      <p>Contracts that settle without notice, mostly long-shots at the minimum tick, beat every model including this one. The typical such exception costs a twentieth of a cent, and the ranking holds with them removed.</p>
      <p>The sample was chosen on lifetime volume, which is not known in advance.</p>
    </div></div>
    <div class="cpanel" id="method"><div class="cph"><span><b>08</b>How it was built</span></div><div class="cpb cmine">
      <p class="cbyline">Solo final project for FRE-GY 7801 Real-Time Risk Management, New York University, fall 2026.</p>
      <p>Python collectors pull every resolved contract from Polymarket and Kalshi that met rules fixed before any result was computed: {e(n['nContracts'])} contracts and {e(n['nDays'])} contract-days. The engine runs filtered historical simulation in log-odds with RiskMetrics volatility, a scheduled-settlement probability per venue and a hazard for early settlement, both estimated only from the past. A test scrambles every mark after a cutoff and checks that no earlier forecast changes.</p>
      <p>The ten-page report generates every number from the results files.</p>
      <div class="actions"><a class="btn btn-small btn-primary" href="/papers/yadav-2026-binary-contract-risk.pdf">Report (PDF)</a></div>
    </div></div>
{author_box()}
  </div>
</section>
"""
    return layout("/projects/binary-risk", "Binary-contract market risk: Tanishk Yadav",
                  f"A one-day risk engine for Polymarket and Kalshi contracts: 99% VaR exceeded on {br_pct(main[('BIN','l')]['rate'])} of long and {br_pct(main[('BIN','s')]['rate'])} of short days over {n['nEvalDays']} contract-days, against {br_pct(main[('HS','l')]['rate'])} and {br_pct(main[('HS','s')]['rate'])} for historical simulation.",
                  body, og_image="/assets/img/og/binary-risk.png", active="Projects")


def binrisk_card():
    D = binrisk_data()
    main = {(r["model"], r["side"]): r for r in D["main"]}
    return project_card({"slug": "binary-risk", "tag": "Risk engine", "short": "Binary-contract market risk",
                         "card": f"One-day VaR and expected shortfall for Polymarket and Kalshi contracts that settle at 0 or 1. "
                                 f"On {D['n']['nEvalDays']} contract-days its 99% VaR is exceeded on {br_pct(main[('BIN','l')]['rate'])} of long "
                                 f"and {br_pct(main[('BIN','s')]['rate'])} of short days, against {br_pct(main[('HS','l')]['rate'])} and "
                                 f"{br_pct(main[('HS','s')]['rate'])} for historical simulation."})


def page_thesis():
    T = C.THESIS
    pillars = "".join(f'<div class="pillar"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in T["pillars"])
    scale = "".join(f'<div class="result"><div class="result-num">{e(n)}</div><div class="result-label">{e(l)}</div></div>' for n, l in T["scale"])
    built_on = [C.PAPERS[1], C.PAPERS[0], C.PAPERS[3]]
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <div class="card-meta"><span class="chip chip-journal">MS thesis, in progress</span><span class="status-line">Expected May 2027</span></div>
    <h1>{e(T["title"])}</h1>
    <p class="byline"><a href="/">Tanishk Yadav</a>, New York University. Advisor: <a href="{S["shimko"]}">Prof. David Shimko</a>.</p>
  </div>
</section>
<section style="padding-top:0;border-top:0">
  <div class="wrap">
    <p class="question narrow">{e(T["question"])}</p>
    <p class="abstract" style="margin-top:18px">{e(T["framing"])}</p>
    <div class="block"><h2>Three questions, one framework</h2><div class="pillars pillars-light">{pillars}</div></div>
    <div class="block"><figure class="figure">{thesis_svg()}<figcaption><span class="fig-no">Architecture.</span> How the pieces connect. The figure describes the method; it reports no results.</figcaption></figure></div>
    <div class="block"><h2>Scale</h2><div class="results n4">{scale}</div></div>
    <div class="block prose"><h2>How the work is held to account</h2><ul>{"".join(f"<li>{e(r)}</li>" for r in T["rigor"])}</ul></div>
    <div class="block"><p class="note" style="border-left-color:var(--accent);background:var(--accent-soft)">{e(T["results_note"])}</p></div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="section-head"><div><p class="kicker">Built on</p><h2>The research that led here</h2>
    <p>The thesis combines methods developed in these papers: first-release macro data, time-varying econometrics, and the volatility risk premium.</p></div></div>
    <div class="grid-3">{"".join(paper_card(q) for q in built_on)}</div>
  </div>
</section>
"""
    return layout("/thesis", "Master's Thesis: The U.S. Sovereign Debt Doom Loop",
                  "An MS thesis by Tanishk Yadav (New York University, advisor Prof. David Shimko): a point-in-time framework for identifying, pricing, and responding to a self-reinforcing US debt loop.",
                  body, og_image="/assets/img/og/thesis.png", active="Thesis")


def page_cv():
    edu = ""
    for ed in C.EDUCATION:
        prog = f'<p class="small" style="margin:14px 0 0">In progress, Fall 2026</p><ul class="course-list progress">{"".join(f"<li>{e(c)}</li>" for c in ed["in_progress"])}</ul>' if ed["in_progress"] else ""
        edu += f"""<div class="tl-item"><div class="tl-when">{e(ed["dates"])}</div><div>
<h3>{e(ed["school"])}</h3><p class="tl-org">{e(ed["degree"])}, {e(ed["place"])}</p>
<ul>{"".join(f"<li>{e(n)}</li>" for n in ed["notes"])}</ul>
<p class="small" style="margin:14px 0 0">Selected coursework</p><ul class="course-list">{"".join(f"<li>{e(c)}</li>" for c in ed["coursework"])}</ul>{prog}
</div></div>"""
    exp = ""
    for x in C.EXPERIENCE:
        multi = len(x["roles"]) > 1
        roles = "".join(f'<h3>{e(r)}</h3>' + (f'<p class="small" style="margin:2px 0 8px">{e(w)}</p>' if multi else '') for r, w in x["roles"])
        exp += f"""<div class="tl-item"><div class="tl-when">{e(x["span"])}</div><div>
{roles}<p class="tl-org">{e(x["org"])}, {e(x["place"])}</p><ul>{"".join(f"<li>{e(pt)}</li>" for pt in x["points"])}</ul></div></div>"""
    pubs = "".join(
        f'<li><a class="pub-title" href="/research/{p["slug"]}">{e(p["title"])}</a><br><span class="small">{e(p["status"])}</span></li>'
        for p in C.PAPERS
    )
    skills = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in C.SKILLS)
    certs = "".join(
        f'<a class="cert" href="/{img}"><img src="/{img}" alt="" loading="lazy"><span>{e(n)}{f"<small>{e(d)}</small>" if d else ""}</span></a>'
        for n, d, img in C.CERTS
    )
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <p class="kicker">Curriculum vitae</p>
    <h1>CV</h1>
    <p class="lede" style="margin-top:16px">The full record behind the one-page resume.</p>
    <div class="actions" style="margin-top:20px"><a class="btn btn-primary" href="{S["resume"]}">{ICON["pdf"]} Download the one-page resume</a></div>
  </div>
</section>
<div class="wrap">
  <div class="cv-section cv-grid"><h2>Education</h2><div class="timeline">{edu}</div></div>
  <div class="cv-section cv-grid"><h2>Thesis</h2><div><h3><a href="/thesis" style="color:var(--ink);text-decoration:none">{e(C.THESIS["title"])}</a></h3><p class="tl-org">{e(C.THESIS["meta"])}</p></div></div>
  <div class="cv-section cv-grid"><h2>Research</h2><ul class="pub-list">{pubs}</ul></div>
  <div class="cv-section cv-grid"><h2>Projects</h2><ul class="pub-list">{"".join(f'<li><a class="pub-title" href="/projects/{pr["slug"]}">{e(pr["name"])}</a><br><span class="small">{e(pr["tag"])}</span></li>' for pr in C.PROJECTS)}</ul></div>
  <div class="cv-section cv-grid"><h2>Experience</h2><div class="timeline">{exp}</div></div>
  <div class="cv-section cv-grid"><h2>Skills</h2><dl class="skills" style="margin:0">{skills}</dl></div>
  <div class="cv-section cv-grid"><h2>Certifications</h2><div class="certs">{certs}</div></div>
</div>
{contact_section()}
"""
    return layout("/cv", "CV: Tanishk Yadav",
                  "Education, research, experience, skills and certifications of Tanishk Yadav, MS Financial Engineering at New York University (May 2027).",
                  body, active="CV")


def page_writing():
    items = ""
    for p in C.POSTS:
        note = f'<p class="note">{e(p["note"])}</p>' if p["note"] else ""
        items += f"""<article class="post">
<a href="{p["url"]}" tabindex="-1" aria-hidden="true"><img src="/{p["image"]}" alt="" loading="lazy"></a>
<div><div class="card-meta"><span class="chip chip-plain">{e(p["venue"])}</span><span>{e(p["date"])}</span><span>{p["minutes"]} min read</span></div>
<h3><a href="{p["url"]}">{e(p["title"])}</a></h3><p>{e(p["summary"])}</p>{note}</div>
</article>"""
    body = f"""
<section class="paper-head">
  <div class="wrap">
    <p class="kicker">Writing</p>
    <h1>Writing</h1>
    <p class="lede" style="margin-top:16px">Teardowns of my own projects, including what is wrong with them, and plain-English explainers.</p>
  </div>
</section>
<section style="padding-top:8px;border-top:0"><div class="wrap narrow post-list">{items}</div></section>
"""
    return layout("/writing", "Writing: Tanishk Yadav", "Project teardowns and plain-English finance explainers by Tanishk Yadav.", body, active="Writing")


def page_privacy():
    body = f"""
<section class="paper-head">
  <div class="wrap narrow">
    <p class="kicker">Privacy</p>
    <h1>Privacy policy for SecondBrain</h1>
    <p class="lede" style="margin-top:16px">SecondBrain is a personal automation tool that I, Tanishk Yadav, run on my own computer to organize my own information. It is not offered to anyone else.</p>
  </div>
</section>
<section style="padding-top:8px;border-top:0"><div class="wrap narrow prose">
  <h2>What it reads</h2>
  <p>SecondBrain signs in to my own Google accounts with read-only access, and only to these services:</p>
  <ul>
    <li><strong>Gmail:</strong> job-alert emails in my inbox, to list new job postings.</li>
    <li><strong>Google Analytics:</strong> visit statistics for this website.</li>
    <li><strong>Google Calendar:</strong> my upcoming events, to show deadlines on my own dashboard.</li>
    <li><strong>Google Health:</strong> my own activity, sleep and health measurements, for personal tracking.</li>
  </ul>
  <p>It never sends email, changes calendar events, edits analytics settings or writes any data back to Google.</p>
  <h2>Where the data goes</h2>
  <p>The data is processed on my computer and stored in local files there. It is not sold, shared with third parties, or used for advertising. I may review it with the AI assistant I use for my own work. Use of information received from Google APIs follows the Google API Services User Data Policy, including its Limited Use requirements.</p>
  <h2>Removing access</h2>
  <p>Access can be revoked at any time from each Google account's security settings, under third-party connections, and the local files can be deleted.</p>
  <h2>Contact</h2>
  <p>Questions: <a href="mailto:{S["email"]}">{e(S["email"])}</a>. Last updated 31 October 2026.</p>
</div></section>
"""
    return layout("/privacy", "Privacy policy: Tanishk Yadav", "Privacy policy for SecondBrain, a personal tool that reads the owner's own Google data.", body)


def page_404():
    body = """
<section class="paper-head" style="min-height:50vh">
  <div class="wrap narrow">
    <p class="kicker">404</p>
    <h1>That page does not exist.</h1>
    <p class="lede" style="margin-top:16px">The site was rebuilt in September 2026, so an old link may have moved.</p>
    <div class="actions" style="margin-top:22px"><a class="btn btn-primary" href="/">Home</a><a class="btn" href="/research">Research</a><a class="btn" href="/cv">CV</a></div>
  </div>
</section>"""
    return layout("/404", "Page not found: Tanishk Yadav", "This page does not exist.", body, extra_head='<meta name="robots" content="noindex">\n')


# ------------------------------------------------------------------ write
SHARE_VIA = ["LinkedIn", "Email", "WhatsApp", "Text", "In person"]
SHARE_JS = """
(function () {
  var K = "share-key", API = "/api/share";
  var $ = function (id) { return document.getElementById(id); };
  function get() { try { return localStorage.getItem(K) || ""; } catch (e) { return ""; } }
  function put(v) { try { if (v) localStorage.setItem(K, v); else localStorage.removeItem(K); } catch (e) {} }
  // This device is Tanishk's: stop counting its visits anywhere on the site.
  try { localStorage.setItem("notrack", "1"); } catch (e) {}
  var m = location.hash.match(/[#&]k=([^&]+)/);
  if (m) { put(decodeURIComponent(m[1])); history.replaceState(null, "", location.pathname); }
  function show(id, on) { $(id).hidden = !on; }
  function say(id, t) { $(id).textContent = t || ""; show(id, !!t); }
  function call(method, body) {
    return fetch(API, { method: method, cache: "no-store",
      headers: { "Authorization": "Bearer " + get(), "Content-Type": "application/json" },
      body: body ? JSON.stringify(body) : undefined })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; }); },
            function () { return { status: 0, error: "No connection." }; });
  }
  function copy(text, btn) {
    var done = function () { var old = btn.textContent; btn.textContent = "Copied"; setTimeout(function () { btn.textContent = old; }, 1400); };
    if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, function () {}); return; }
    var ta = document.createElement("textarea"); ta.value = text; document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); done(); } catch (e) {} document.body.removeChild(ta);
  }
  function lock(msg) { put(""); show("form", false); show("made", false); show("keybox", true); say("keyerr", msg); }
  function render(list) {
    var ul = $("list"); ul.textContent = "";
    list.forEach(function (s) {
      var li = document.createElement("li"), b = document.createElement("b"), meta = document.createElement("span"), row = document.createElement("div");
      b.textContent = s.who; meta.className = "sub"; meta.textContent = [s.via, s.created].filter(Boolean).join(", ");
      row.className = "pages";
      s.pages.split("; ").forEach(function (p) {
        var c = document.createElement("button"); c.type = "button"; c.className = "chip chip-plain"; c.textContent = p;
        c.title = "Copy this link"; c.addEventListener("click", function () { copy(s.url + (p === "/" ? "" : p), c); });
        row.appendChild(c);
      });
      li.appendChild(b); li.appendChild(meta); li.appendChild(row); ul.appendChild(li);
    });
    show("made", list.length > 0);
  }
  function refresh() {
    return call("GET").then(function (j) {
      if (j.status === 401) return lock("That passphrase did not work.");
      show("keybox", false); show("form", true);
      if (j.status !== 200) return say("err", j.error || "Could not load your links.");
      render(j.shares || []);
    });
  }
  $("savekey").addEventListener("click", function () { put($("key").value.trim()); say("keyerr", ""); refresh(); });
  $("key").addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); $("savekey").click(); } });
  $("forget").addEventListener("click", function () { lock(""); });
  $("copy").addEventListener("click", function () { copy($("link").textContent, $("copy")); });
  if (navigator.share) { show("share", true); $("share").addEventListener("click", function () { navigator.share({ url: $("link").textContent }).catch(function () {}); }); }
  $("form").addEventListener("submit", function (e) {
    e.preventDefault(); say("err", ""); show("result", false);
    var via = document.querySelector("input[name=via]:checked");
    $("make").disabled = true;
    call("POST", { who: $("who").value, page: $("page").value, via: via ? via.value : "" }).then(function (j) {
      $("make").disabled = false;
      if (j.status === 401) return lock("That passphrase did not work.");
      if (j.status !== 200) return say("err", j.error || "Something went wrong.");
      $("link").textContent = j.url;
      say("note", j.reused ? "Same code this person already has, so everything they open stays together." : "New code for this person.");
      show("result", true);
      if (j.shares) render(j.shares); else refresh();
    });
  });
  if (get()) refresh(); else show("keybox", true);
})();
"""


def share_options():
    """(group, [(label, value)]): value is the part after /s/<code>; a LinkedIn alias where there is one."""
    alias = lambda path: next(("/" + a for a, d in C.LINKEDIN_TEXT_LINKS.items() if d == path), path)
    return [
        ("Pages", [("Home", ""), ("Research", "/research"), ("Thesis", "/thesis"), ("Projects", "/projects"),
                   ("CV", "/cv"), ("Writing", "/writing")]),
        ("Papers", [(p["short"], alias(f"/research/{p['slug']}")) for p in C.PAPERS]),
        ("Projects", [(c["short"], alias(f"/projects/{c['slug']}")) for c in C.CASES] + [("NYC 311", alias("/projects/nyc-311")), ("Binary-contract risk", alias("/projects/binary-risk"))]
         + [(pr["short"], alias(f"/projects/{pr['slug']}")) for pr in C.PROJECTS]),
    ]


def page_share():
    opts = "".join(f'<optgroup label="{e(g)}">' + "".join(f'<option value="{e(v)}">{e(l)}</option>' for l, v in items) + "</optgroup>"
                   for g, items in share_options())
    via = "".join(f'<label><input type="radio" name="via" value="{e(v)}"><span>{e(v)}</span></label>' for v in SHARE_VIA)
    body = f"""
<section class="paper-head">
  <div class="wrap narrow">
    <p class="kicker">Private</p>
    <h1>Share the site</h1>
    <p class="lede" style="margin-top:16px">A link for one person. The traffic report shows whether they opened it and what they read. The link itself names no one.</p>
  </div>
</section>
<section style="padding-top:8px;border-top:0"><div class="wrap narrow">
  <div class="tool" id="keybox" hidden>
    <label class="field"><span>Passphrase</span><input type="password" id="key" autocomplete="current-password" placeholder="Once per device"></label>
    <div class="row"><button class="btn btn-primary" id="savekey" type="button">Unlock</button></div>
    <p class="err" id="keyerr" role="alert" hidden></p>
  </div>
  <form class="tool" id="form" hidden>
    <label class="field"><span>Who is it for</span><input type="text" id="who" required maxlength="80" placeholder="Alvaro, SMBC" autocomplete="off"></label>
    <label class="field"><span>Page</span><select id="page">{opts}</select></label>
    <fieldset class="field"><legend>Sent by</legend><div class="pick">{via}</div></fieldset>
    <div class="row"><button class="btn btn-primary" type="submit" id="make">Make link</button></div>
    <div id="result" class="share-result" hidden>
      <p class="made" id="link"></p>
      <div class="row"><button class="btn" type="button" id="copy">Copy</button><button class="btn" type="button" id="share" hidden>Share</button></div>
      <p class="sub" id="note" hidden></p>
    </div>
    <p class="err" id="err" role="alert" hidden></p>
  </form>
  <div id="made" class="made-list" hidden>
    <h2>Links made</h2>
    <p class="sub">Tap a page to copy that link again.</p>
    <ul class="shares" id="list"></ul>
    <p class="sub"><button class="linkish" id="forget" type="button">Lock this device</button></p>
  </div>
  <noscript><p>This page needs JavaScript.</p></noscript>
</div></section>
<script>{SHARE_JS}</script>"""
    return layout("/share", "Share the site", "Private tool.", body,
                  extra_head='<meta name="robots" content="noindex, nofollow">\n', analytics=False)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    pages = {
        "index.html": page_home(),
        "research.html": page_research_index(),
        "thesis.html": page_thesis(),
        "cv.html": page_cv(),
        "writing.html": page_writing(),
        "404.html": page_404(),
        "privacy.html": page_privacy(),
        "share.html": page_share(),  # private tool: no analytics, noindex, not in the nav or sitemap
    }
    for p in C.PAPERS:
        pages[f"research/{p['slug']}.html"] = page_paper(p)
    pages["projects.html"] = page_projects_index()
    for pr in C.PROJECTS:
        pages[f"projects/{pr['slug']}.html"] = page_project(pr)
    for c in C.CASES:
        pages[f"projects/{c['slug']}.html"] = page_case(c)
    pages["projects/nyc-311.html"] = page_nyc311()
    pages["projects/binary-risk.html"] = page_binrisk()
    for rel, text in pages.items():
        for bad in ("—", "–"):
            assert bad not in text, f"dash character in {rel}"
        write(rel, text)

    urls = (["/", "/research", "/projects", "/thesis", "/cv", "/writing"] + [f"/research/{p['slug']}" for p in C.PAPERS]
            + [f"/projects/{c['slug']}" for c in C.CASES] + ["/projects/nyc-311", "/projects/binary-risk"] + [f"/projects/{pr['slug']}" for pr in C.PROJECTS])
    today = date.today().isoformat()
    sm = "".join(f"<url><loc>{BASE}{u if u != '/' else '/'}</loc><lastmod>{today}</lastmod></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    vercel = {
        "cleanUrls": True,
        "trailingSlash": False,
        "redirects": [
            {"source": "/credentials", "destination": "/cv", "permanent": True},
            {"source": "/credentials.html", "destination": "/cv", "permanent": True},
            {"source": "/resumes/:file*", "destination": "/Tanishk_Yadav_Resume.pdf", "permanent": False},
            {"source": "/resume", "destination": "/Tanishk_Yadav_Resume.pdf", "permanent": False},
            {"source": "/papers", "destination": "/research", "permanent": False},
            {"source": "/systems", "destination": "/projects", "permanent": False},
            # Paper PDFs renamed when a paper was revised; outside links and Google still ask for the
            # old names (Search Console 404s, 2026-12-14). Each goes to the paper that replaced it.
            {"source": "/papers/yadav-2026-concentrated-sectors-transmit-less.pdf", "destination": "/papers/yadav-2026-too-big-to-co-move.pdf", "permanent": True},
            {"source": "/papers/yadav-2026-volatility-managed-factor-portfolios.pdf", "destination": "/papers/yadav-2026-calm-months-crash-months.pdf", "permanent": True},
        ] + [{"source": f"/{alias}", "destination": f"{dest}?via={alias}", "permanent": False} for alias, dest in C.SHORT_LINKS.items()]
        # LinkedIn text links (About, posts, contact info) show their URL, so they use these
        # short tracked forms: tanishkyadav.me/li and tanishkyadav.me/li/<alias>.
        + [{"source": "/li", "destination": "/?" + C.utm("linkedin", "social", "li-profile", "home"), "permanent": False}]
        + [{"source": f"/li/{alias}", "destination": f"{dest}?" + C.utm("linkedin", "social", "li-text", alias), "permanent": False}
           for alias, dest in C.LINKEDIN_TEXT_LINKS.items()]
        # Share links for one person: tanishkyadav.me/s/<code>, /s/<code>/<alias>, /s/<code>/<path>.
        # The code comes from SecondBrain's `track.py share`, whose private registry records who got
        # it; the URL names no one. Wildcards, so a new code needs no deploy.
        + [{"source": f"/s/:code({SHARE_CODE})", "destination": "/?" + C.utm("share", "link", ":code", "home"), "permanent": False}]
        + [{"source": f"/s/:code({SHARE_CODE})/{alias}", "destination": f"{dest}?" + C.utm("share", "link", ":code", alias),
            "permanent": False} for alias, dest in C.LINKEDIN_TEXT_LINKS.items()]
        + [{"source": f"/s/:code({SHARE_CODE})/:path*", "destination": "/:path*?" + C.utm("share", "link", ":code"), "permanent": False}],
        "headers": [
            {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=604800"}]},
            {"source": "/papers/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=3600"}]},
            {"source": "/share", "headers": [{"key": "X-Robots-Tag", "value": "noindex, nofollow"}]},
        ],
    }
    write("vercel.json", json.dumps(vercel, indent=2) + "\n")
    print(f"built {len(pages)} pages")


if __name__ == "__main__":
    main()
