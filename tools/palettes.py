"""Candidate palettes for tanishkyadav.me, one grammar, four concepts.

    python3 tools/palettes.py          write assets/css/palettes.css and
                                       preview/palettes.json, print contrast

The grammar every palette fills (the layout never changes, only color):
  * Paper and ink carry everything you read: canvas, surfaces, rules, and
    three ink levels.
  * One accent with two jobs: where you can go (links, buttons) and your
    voice (the tagline). Nothing else is accent.
  * One mark color with two jobs, the way Amber Signal uses amber for
    focus: where you are (current page, focus ring, hover underline) and
    what was revised or ranked (principle numbers, correction kinds).
  * Status colors appear only on chips: SSRN preprint, working paper,
    thesis. Withdrawn stays neutral.
  * The thesis band is the one inversion: the concept's deepest color.
  * Paper figures sit on a mat in the concept's paper tone, multiplied in,
    so a white chart reads as a printed plate in both modes.

Every text pair is checked against WCAG AA (4.5:1, 3:1 for the large
tagline); the script exits non-zero if one fails.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GRID = ("linear-gradient({c} 1px, transparent 1px) 0 0 / 24px 24px, "
        "linear-gradient(90deg, {c} 1px, transparent 1px) 0 0 / 24px 24px, "
        "linear-gradient({C} 1px, transparent 1px) 0 0 / 120px 120px, "
        "linear-gradient(90deg, {C} 1px, transparent 1px) 0 0 / 120px 120px")
HATCH = "repeating-linear-gradient(135deg, {c} 0 1px, transparent 1px 5px)"

PALETTES = {
    "signal": {
        "name": "Signal",
        "idea": "Your editor theme, carried to the web. A midnight masthead and thesis band, a visible edge on every panel, and amber with two jobs only: where you can act, and your own voice.",
        "best": "One brand across the site, the published Amber Signal theme and GitHub. Reads as someone who builds his own tools.",
        "trade": "The most trading-desk of the four. On paper amber has to darken to burnt orange, so light mode is the weaker half. It also breaks the one-language-per-surface rule on purpose.",
        "signature": "Midnight masthead in both modes; amber hairline over the thesis band; no shadows, edges only.",
        "jobs": [
            ("accent", "Amber: links, buttons, tagline, and where you are"),
            ("ssrn", "Green: SSRN preprint, public (the editor's 'new')"),
            ("working", "Violet: working paper, still being edited (the editor's 'edited')"),
            ("journal", "Teal: the thesis"),
            ("band", "Midnight: masthead, thesis band, every edge"),
            ("ink", "Ivory and slate: everything you read"),
        ],
        "light": dict(
            bg="#F5F5F2", surface="#FFFFFF", surface2="#ECECE7", rule="#DCDCD6", rule2="#C6C6BF",
            ink="#0B1020", ink2="#3A4155", ink3="#5A6175",
            accent="#9A4A00", accentFill="#F2911F", accentInk="#0B1020", accentSoft="#FBEBD8",
            voice="#B35806", mark="#A34F00", sel="#FBDDB8",
            ssrn="#146B3A", ssrnBg="#E0F1E6", working="#5B45C6", workingBg="#ECE8FB", journal="#0E6470", journalBg="#DFF0F2",
            band="#070B16", bandInk="#ECE8DF", bandInk2="#AEB6CB", bandAccent="#FFB65C", bandRule="#24304D", bandTile="rgba(255,255,255,0.02)",
            header="#070B16", figMat="#FFFFFF", figInk="#0B1020", figInk2="#3A4155", figAccent="#9A4A00", figAccentSoft="#FBEBD8",
            shadow="none",
        ),
        "dark": dict(
            bg="#05070D", surface="#0A0E18", surface2="#111726", rule="#1C2439", rule2="#2B3653",
            ink="#ECE8DF", ink2="#C3C8D6", ink3="#8A93AD",
            accent="#FB8B1E", accentFill="#FB8B1E", accentInk="#0A0703", accentSoft="#2B1A06",
            voice="#FB8B1E", mark="#FB8B1E", sel="#1F2F5C",
            ssrn="#5FD38D", ssrnBg="#0D2418", working="#A08CFF", workingBg="#1B1838", journal="#7CC4CF", journalBg="#0F2A2E",
            band="#0A1020", bandInk="#ECE8DF", bandInk2="#AEB6CB", bandAccent="#FFB65C", bandRule="#24304D", bandTile="rgba(255,255,255,0.02)",
            header="#070B16", figMat="#E8E4D9", figInk="#16161A", figInk2="#3F3F47", figAccent="#9A4A00", figAccentSoft="#FBEBD8",
            shadow="none",
        ),
        "extra": """
:root[data-palette="signal"] .site-header { --ink: #ECE8DF; --ink-2: #AEB6CB; --mark: #FB8B1E; --surface: #0E1528; --surface-2: #131B33; --rule: #1E2740; --rule-2: #2C3A5C; background: #070B16; border-bottom-color: #1E2740; }
:root[data-palette="signal"] .band { box-shadow: inset 0 2px 0 var(--accent-fill); }
:root[data-palette="signal"] .card, :root[data-palette="signal"] .figure, :root[data-palette="signal"] .portrait { box-shadow: none; }
""",
    },
    "cyanotype": {
        "name": "Cyanotype",
        "idea": "An engineering drawing. Prussian blue is the ink of the plan. Vermilion is the drafter's revision mark, so it marks only what changed or where to look: focus, numbering, and the corrections log.",
        "best": "Your message: point in time, out of sample, every correction dated. The corrections log reads as revision marks on a drawing, which is what it is. Dark mode is a real blueprint.",
        "trade": "Blue is the most common color in finance, so the identity rests on the vermilion and the blueprint band rather than on the blue itself.",
        "signature": "Thesis band drawn as a blueprint: fine 24 px grid with 120 px major lines.",
        "jobs": [
            ("accent", "Prussian blue: links, buttons, tagline"),
            ("mark", "Vermilion: where you are (current page, focus, hover) and what was revised"),
            ("ssrn", "Cyan: SSRN preprint, issued"),
            ("working", "Pencil ochre: working paper, draft"),
            ("band", "Blueprint: the thesis band"),
            ("ink", "Prussian black on drafting paper: everything you read"),
        ],
        "light": dict(
            bg="#F4F3EE", surface="#FCFBF8", surface2="#EBEAE3", rule="#DCDBD3", rule2="#C8C7BD",
            ink="#0D1B2E", ink2="#34445A", ink3="#56657A",
            accent="#17457A", accentFill="#17457A", accentInk="#FFFFFF", accentSoft="#E3EAF3",
            voice="#17457A", mark="#C0371A", sel="#D3E1F2",
            ssrn="#0B5A63", ssrnBg="#DFEEEF", working="#6B530F", workingBg="#F1E9D2", journal="#17457A", journalBg="#E3EAF3",
            band="#0F2B4C", bandInk="#F1F5FA", bandInk2="#BCCBDD", bandAccent="#A9CFFF", bandRule="rgba(169,207,255,0.24)", bandTile="rgba(255,255,255,0.03)",
            header="#F4F3EE", figMat="#FFFFFF", figInk="#0D1B2E", figInk2="#34445A", figAccent="#17457A", figAccentSoft="#E3EAF3",
            shadow="0 1px 2px rgba(13,27,46,0.05), 0 8px 24px rgba(13,27,46,0.06)",
            bandTexture=GRID.format(c="rgba(169,207,255,0.07)", C="rgba(169,207,255,0.12)"),
        ),
        "dark": dict(
            bg="#0A1626", surface="#0E1D31", surface2="#14273F", rule="#1D3350", rule2="#2A4568",
            ink="#EAF1F8", ink2="#B5C4D6", ink3="#8597AE",
            accent="#86BDFF", accentFill="#86BDFF", accentInk="#071424", accentSoft="#15304F",
            voice="#86BDFF", mark="#FF8159", sel="#1E3C66",
            ssrn="#7CD3D9", ssrnBg="#0E2C33", working="#E5C677", workingBg="#2A2413", journal="#86BDFF", journalBg="#15304F",
            band="#112A4B", bandInk="#F1F5FA", bandInk2="#BCCBDD", bandAccent="#A9CFFF", bandRule="rgba(134,189,255,0.22)", bandTile="rgba(255,255,255,0.025)",
            header="#0A1626", figMat="#EEF1F3", figInk="#0D1B2E", figInk2="#34445A", figAccent="#17457A", figAccentSoft="#E3EAF3",
            shadow="0 1px 2px rgba(0,0,0,0.3), 0 8px 24px rgba(0,0,0,0.3)",
            bandTexture=GRID.format(c="rgba(169,207,255,0.07)", C="rgba(169,207,255,0.12)"),
        ),
        "extra": "",
    },
    "folio": {
        "name": "Folio",
        "idea": "A university press. Vellum paper, iron-gall ink, oxblood for what you can open, and brass for rank and numbering, the way a bound volume gilds its spine.",
        "best": "Academic readers, the thesis and the Wiley textbook. Warm and serious: reads as scholarship first, trading second.",
        "trade": "The most traditional of the four. Oxblood sits near the red bars in some paper figures, so the accent is kept off the figures entirely.",
        "signature": "Double brass rule across the top of the thesis band, brass hairlines around its pillars.",
        "jobs": [
            ("accent", "Oxblood: links, buttons, tagline"),
            ("mark", "Brass: where you are (current page, focus, hover) and numbering"),
            ("ssrn", "Bottle green: SSRN preprint"),
            ("working", "Brass: working paper"),
            ("band", "Claret: the thesis band"),
            ("ink", "Iron-gall ink on vellum: everything you read"),
        ],
        "light": dict(
            bg="#F6F1E8", surface="#FDFAF4", surface2="#EEE7DA", rule="#E1D8C7", rule2="#CFC3AD",
            ink="#1E1814", ink2="#4B4039", ink3="#6B5F56",
            accent="#7A1D2C", accentFill="#7A1D2C", accentInk="#FFF8EE", accentSoft="#F3E2E1",
            voice="#7A1D2C", mark="#80611A", sel="#EBD3CF",
            ssrn="#1E5B4B", ssrnBg="#E2EDE6", working="#72561A", workingBg="#F1E6CC", journal="#7A1D2C", journalBg="#F3E2E1",
            band="#2A1418", bandInk="#F7EFE4", bandInk2="#DCC8B9", bandAccent="#E7C27A", bandRule="rgba(231,194,122,0.30)", bandTile="rgba(255,255,255,0.03)",
            header="#F6F1E8", figMat="#FFFDF8", figInk="#1E1814", figInk2="#4B4039", figAccent="#7A1D2C", figAccentSoft="#F3E2E1",
            shadow="0 1px 2px rgba(30,24,20,0.05), 0 8px 24px rgba(30,24,20,0.07)",
        ),
        "dark": dict(
            bg="#15110F", surface="#1C1714", surface2="#251E1A", rule="#322822", rule2="#47392F",
            ink="#F2EADF", ink2="#CEC0AF", ink3="#A39583",
            accent="#E9A99F", accentFill="#8E2433", accentInk="#FFF4EA", accentSoft="#3A1D20",
            voice="#E5B0A2", mark="#D9B46A", sel="#4A2328",
            ssrn="#8FCFB5", ssrnBg="#14281F", working="#E2C27A", workingBg="#2B2414", journal="#E8A3A0", journalBg="#3A1D20",
            band="#2A1215", bandInk="#F7EFE4", bandInk2="#D6C3B4", bandAccent="#E7C27A", bandRule="rgba(231,194,122,0.28)", bandTile="rgba(255,255,255,0.025)",
            header="#15110F", figMat="#F1EADD", figInk="#1E1814", figInk2="#4B4039", figAccent="#7A1D2C", figAccentSoft="#F3E2E1",
            shadow="0 1px 2px rgba(0,0,0,0.3), 0 8px 24px rgba(0,0,0,0.35)",
        ),
        "extra": """
:root[data-palette="folio"] .band { box-shadow: inset 0 1px 0 rgba(231,194,122,0.55), inset 0 4px 0 var(--band), inset 0 5px 0 rgba(231,194,122,0.35); }
""",
    },
    "intaglio": {
        "name": "Intaglio",
        "idea": "Treasury engraving. Currency paper, engraved green ink, and the two security fibers, blue and red, as the only other colors: blue marks a public preprint, red marks focus and numbering.",
        "best": "Tying the site to the thesis and its 11,000+ Treasury auctions. Green is rare on quant portfolios, so it is the most memorable of the four.",
        "trade": "Green reads 'money' first; pushed brighter it drifts toward fintech, so it only works deep and engraved.",
        "signature": "Thesis band in fine engraved hatching, like the line work on a note.",
        "jobs": [
            ("accent", "Engraved green: links, buttons, tagline"),
            ("mark", "Red fiber: where you are (current page, focus, hover) and numbering"),
            ("ssrn", "Blue fiber: SSRN preprint"),
            ("working", "Seal gold: working paper"),
            ("band", "Deep engraving green: the thesis band"),
            ("ink", "Green-black on currency paper: everything you read"),
        ],
        "light": dict(
            bg="#F1F1E8", surface="#FAFAF5", surface2="#E7E8DD", rule="#D8DACC", rule2="#C2C5B4",
            ink="#121D18", ink2="#39463F", ink3="#59655F",
            accent="#1A5A43", accentFill="#1A5A43", accentInk="#F7FAF6", accentSoft="#E0ECE4",
            voice="#1A5A43", mark="#B02A33", sel="#D3E6DA",
            ssrn="#284C99", ssrnBg="#E2E8F5", working="#6A5512", workingBg="#EEE8CE", journal="#1A5A43", journalBg="#E0ECE4",
            band="#0F2E24", bandInk="#EEF3EC", bandInk2="#BDD0C3", bandAccent="#A7DDBD", bandRule="rgba(167,221,189,0.22)", bandTile="rgba(255,255,255,0.03)",
            header="#F1F1E8", figMat="#FFFFFF", figInk="#121D18", figInk2="#39463F", figAccent="#1A5A43", figAccentSoft="#E0ECE4",
            shadow="0 1px 2px rgba(18,29,24,0.05), 0 8px 24px rgba(18,29,24,0.06)",
            bandTexture=HATCH.format(c="rgba(167,221,189,0.05)"),
        ),
        "dark": dict(
            bg="#0B110E", surface="#101814", surface2="#16211B", rule="#1F2D26", rule2="#2D4036",
            ink="#E7EEE8", ink2="#B7C6BB", ink3="#8B9C90",
            accent="#85CFA8", accentFill="#85CFA8", accentInk="#06120C", accentSoft="#15291F",
            voice="#85CFA8", mark="#FF7B82", sel="#1E4031",
            ssrn="#9DB7FF", ssrnBg="#172038", working="#E0C46B", workingBg="#28230F", journal="#85CFA8", journalBg="#15291F",
            band="#0F2A20", bandInk="#EEF3EC", bandInk2="#BDD0C3", bandAccent="#A7DDBD", bandRule="rgba(133,207,168,0.20)", bandTile="rgba(255,255,255,0.025)",
            header="#0B110E", figMat="#EDEFE7", figInk="#121D18", figInk2="#39463F", figAccent="#1A5A43", figAccentSoft="#E0ECE4",
            shadow="0 1px 2px rgba(0,0,0,0.3), 0 8px 24px rgba(0,0,0,0.35)",
            bandTexture=HATCH.format(c="rgba(167,221,189,0.05)"),
        ),
        "extra": "",
    },
}

# token -> CSS custom property
VARS = {
    "bg": "--bg", "surface": "--surface", "surface2": "--surface-2", "rule": "--rule", "rule2": "--rule-2",
    "ink": "--ink", "ink2": "--ink-2", "ink3": "--ink-3",
    "accent": "--accent", "accentFill": "--accent-fill", "accentInk": "--accent-ink", "accentSoft": "--accent-soft",
    "voice": "--voice", "mark": "--mark", "sel": "--sel",
    "ssrn": "--ssrn", "ssrnBg": "--ssrn-bg", "working": "--working", "workingBg": "--working-bg",
    "journal": "--journal", "journalBg": "--journal-bg",
    "band": "--band", "bandInk": "--band-ink", "bandInk2": "--band-ink-2", "bandAccent": "--band-accent",
    "bandRule": "--band-rule", "bandTile": "--band-tile", "bandTexture": "--band-texture",
    "header": "--header", "figMat": "--figure-bg", "figInk": "--fig-ink", "figInk2": "--fig-ink-2",
    "figAccent": "--fig-accent", "figAccentSoft": "--fig-accent-soft", "shadow": "--shadow",
}

# Selectors that read the new tokens. In the shipped site these replace the
# hardcoded colors in site.css; here they apply to any [data-palette].
SHARED = """
:root[data-palette] ::selection { background: var(--sel); }
:root[data-palette] :focus-visible { outline-color: var(--mark); }
:root[data-palette] .site-header { background: color-mix(in srgb, var(--header) 88%, transparent); }
:root[data-palette] .skip,
:root[data-palette] .btn-primary { background: var(--accent-fill); color: var(--accent-ink); border-color: var(--accent-fill); }
:root[data-palette] .btn-primary:hover { border-color: var(--accent-fill); }
:root[data-palette] .tagline { color: var(--voice); }
:root[data-palette] .principle h3::before { color: var(--mark); }
:root[data-palette] .primary-nav a[aria-current="page"] { color: var(--mark); }
:root[data-palette] a:hover { text-decoration-color: var(--mark); }
:root[data-palette] .corrections .kind { color: var(--mark); }
:root[data-palette] .band { background: var(--band-texture, none), var(--band); }
:root[data-palette] .band a { color: var(--band-accent); }
:root[data-palette] .band .btn { color: var(--band-ink); border-color: var(--band-rule); }
:root[data-palette] .band .btn:hover { border-color: var(--band-ink); }
:root[data-palette] .band .btn-primary { background: var(--band-ink); color: var(--band); border-color: var(--band-ink); }
:root[data-palette] .pillar { border-color: var(--band-rule); background: var(--band-tile); }
:root[data-palette] .pillars-light .pillar { border-color: var(--rule); background: var(--surface); }
:root[data-palette] .thumb img, :root[data-palette] .figure img { mix-blend-mode: multiply; }
:root[data-palette] .figure figcaption { color: var(--fig-ink-2); }
:root[data-palette] .figure .fig-no { color: var(--fig-ink); }
:root[data-palette] .cert img { background: var(--figure-bg); }
:root[data-palette] .schematic text { fill: var(--fig-ink); }
:root[data-palette] .schematic .box { fill: color-mix(in srgb, var(--figure-bg) 40%, #ffffff); stroke: color-mix(in srgb, var(--fig-ink) 22%, var(--figure-bg)); }
:root[data-palette] .schematic .box-accent { fill: var(--fig-accent-soft); stroke: var(--fig-accent); }
:root[data-palette] .schematic .arrow { stroke: var(--fig-ink-2); }
:root[data-palette] .schematic .label-sm { fill: var(--fig-ink-2); }
"""

# (foreground, background, minimum ratio, what it is)
PAIRS = [
    ("ink", "bg", 7, "body text"), ("ink", "surface", 7, "card text"),
    ("ink2", "bg", 4.5, "secondary text"), ("ink2", "surface", 4.5, "card prose"),
    ("ink3", "bg", 4.5, "kickers, meta"), ("ink3", "surface", 4.5, "card meta"), ("ink3", "surface2", 4.5, "meta on tint"),
    ("accent", "bg", 4.5, "links"), ("accent", "surface", 4.5, "card links"),
    ("accentInk", "accentFill", 4.5, "button text"), ("voice", "bg", 3, "tagline (large)"),
    ("mark", "bg", 4.5, "principle numbers"),
    ("ssrn", "ssrnBg", 4.5, "SSRN chip"), ("working", "workingBg", 4.5, "working chip"), ("journal", "journalBg", 4.5, "thesis chip"),
    ("bandInk", "band", 7, "band headings"), ("bandInk2", "band", 4.5, "band prose"), ("bandAccent", "band", 4.5, "band links"),
    ("band", "bandInk", 4.5, "band button"),
    ("figInk", "figMat", 7, "figure number"), ("figInk2", "figMat", 4.5, "figure caption"),
]


def lum(hex_color):
    h = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def block(selector, tokens):
    lines = [f"  {VARS[k]}: {v};" for k, v in tokens.items()]
    return selector + " {\n" + "\n".join(lines) + "\n}\n"


def css():
    parts = ["/* Generated by tools/palettes.py: candidate palettes for the preview. Do not edit. */\n"]
    for key, p in PALETTES.items():
        parts.append(block(f':root[data-palette="{key}"]', {**p["light"], "bandTexture": p["light"].get("bandTexture", "none")}))
        parts.append(block(f':root[data-palette="{key}"][data-theme="dark"]', {**p["dark"], "bandTexture": p["dark"].get("bandTexture", "none")}))
        parts.append(f':root[data-palette="{key}"] {{ color-scheme: light; }}\n:root[data-palette="{key}"][data-theme="dark"] {{ color-scheme: dark; }}\n')
        parts.append(p["extra"].strip() + "\n" if p["extra"].strip() else "")
    parts.append(SHARED.strip() + "\n")
    return "\n".join(parts)


def check():
    bad = 0
    for key, p in PALETTES.items():
        for mode in ("light", "dark"):
            t = p[mode]
            worst = []
            for fg, bg, need, what in PAIRS:
                r = ratio(t[fg], t[bg])
                if r < need:
                    bad += 1
                    worst.append(f"FAIL {fg}/{bg} {r:.2f} < {need} ({what})")
            low = min((ratio(t[fg], t[bg]), f"{fg}/{bg}") for fg, bg, _, _ in PAIRS)
            print(f"{p['name']:10} {mode:5}  lowest {low[0]:.2f} ({low[1]})" + ("".join("\n    " + w for w in worst)))
    return bad


def preview_data():
    data = {}
    for key, p in PALETTES.items():
        data[key] = {k: p[k] for k in ("name", "idea", "best", "trade", "signature")}
        data[key]["jobs"] = [{"token": t, "job": j, "light": p["light"][t], "dark": p["dark"][t]} for t, j in p["jobs"]]
        data[key]["strip"] = {m: [p[m][t] for t in ("bg", "surface", "ink", "accentFill", "mark", "ssrn", "working", "band")] for m in ("light", "dark")}
    return data


if __name__ == "__main__":
    (ROOT / "assets/css/palettes.css").write_text(css())
    (ROOT / "preview").mkdir(exist_ok=True)
    (ROOT / "preview/palettes.json").write_text(json.dumps(preview_data(), indent=1))
    failures = check()
    sys.exit(1 if failures else 0)
