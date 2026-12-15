"""The site's color system: four palettes, one per room, one grammar.

    python3 tools/palettes.py      rewrite the generated block in assets/css/site.css
                                   (between the rooms:begin and rooms:end markers)
                                   and check every text pair against WCAG AA

Rooms. Each section of the site is a room with its own palette, chosen for
what the section is:
  research  Cyanotype  an engineering drawing: Prussian blue ink, vermilion
                       revision marks, a blueprint-grid masthead
  thesis    Intaglio   Treasury engraving: engraved green, the red and blue
                       security fibers, a hatched masthead
  projects  Signal     the Amber Signal editor theme: midnight, amber, visible
                       edges, a dot-matrix masthead like a ticker board
  press     Folio      a university press (CV, writing): oxblood and brass on
                       vellum, a book-cloth masthead with a double brass rule
The home page is the research room and walks through the others: its
sections and stats wear the color of the room they lead to, and every card
wears the color of its destination. The nav carries the key.

The grammar every palette fills:
  * Paper and ink carry everything you read.
  * Accent, two jobs: where you can go (links, buttons) and your voice
    (the tagline).
  * Mark, two jobs, the way Amber Signal uses amber for focus: where you are
    (current page, focus ring, hover underline) and what was revised or
    ranked (principle numbers, correction kinds).
  * Key: the room's identity square on kickers, nav items and stats.
  * Status colors only on chips: SSRN preprint, working paper, thesis.
  * The masthead is the one inversion: the room's night colors on its band,
    with the room's texture, in light and dark mode alike.
  * Figures sit on a paper mat, multiplied in, so a white chart reads as a
    printed plate in both modes.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / "assets" / "css" / "site.css"

GRID = ("linear-gradient({c} 1px, transparent 1px) 0 0 / 24px 24px, "
        "linear-gradient(90deg, {c} 1px, transparent 1px) 0 0 / 24px 24px, "
        "linear-gradient({C} 1px, transparent 1px) 0 0 / 120px 120px, "
        "linear-gradient(90deg, {C} 1px, transparent 1px) 0 0 / 120px 120px")
HATCH = "repeating-linear-gradient(135deg, {c} 0 1px, transparent 1px 5px)"
DOTS = "radial-gradient({c} 1px, transparent 1.5px) 0 0 / 14px 14px"
WEAVE = ("repeating-linear-gradient(45deg, {c} 0 1px, transparent 1px 4px), "
         "repeating-linear-gradient(-45deg, {c} 0 1px, transparent 1px 4px)")

PALETTES = {
    "cyanotype": {
        "light": dict(
            bg="#F4F3EE", surface="#FCFBF8", surface2="#EBEAE3", rule="#DCDBD3", rule2="#C8C7BD",
            ink="#0D1B2E", ink2="#34445A", ink3="#56657A",
            accent="#17457A", accentFill="#17457A", accentInk="#FFFFFF", accentSoft="#E3EAF3",
            voice="#17457A", mark="#C0371A", key="#17457A", sel="#D3E1F2",
            ssrn="#0B5A63", ssrnBg="#DFEEEF", working="#6B530F", workingBg="#F1E9D2", journal="#17457A", journalBg="#E3EAF3",
            figMat="#FFFFFF", figInk="#0D1B2E", figInk2="#34445A", figAccent="#17457A", figAccentSoft="#E3EAF3",
            shadow="0 1px 2px rgba(13,27,46,0.05), 0 8px 24px rgba(13,27,46,0.06)",
        ),
        "dark": dict(
            bg="#0A1626", surface="#0E1D31", surface2="#14273F", rule="#1D3350", rule2="#2A4568",
            ink="#EAF1F8", ink2="#B5C4D6", ink3="#8597AE",
            accent="#86BDFF", accentFill="#86BDFF", accentInk="#071424", accentSoft="#15304F",
            voice="#86BDFF", mark="#FF8159", key="#86BDFF", sel="#1E3C66",
            ssrn="#7CD3D9", ssrnBg="#0E2C33", working="#E5C677", workingBg="#2A2413", journal="#86BDFF", journalBg="#15304F",
            figMat="#EEF1F3", figInk="#0D1B2E", figInk2="#34445A", figAccent="#17457A", figAccentSoft="#E3EAF3",
            shadow="0 1px 2px rgba(0,0,0,0.3), 0 8px 24px rgba(0,0,0,0.3)",
        ),
        "mast": dict(
            bg="#0F2B4C", surface="#15345A", surface2="#1A3C66", rule="#2B4C76", rule2="#3A5E8C",
            ink="#F1F5FA", ink2="#C3D1E2", ink3="#9DB1CA",
            accent="#A9CFFF", accentFill="#F1F5FA", accentInk="#0F2B4C", accentSoft="#1A3C66",
            voice="#A9CFFF", mark="#FF8A63", key="#86BDFF", sel="#2B5288",
            ssrn="#8FDDE2", ssrnBg="#0E3A45", working="#EBCD84", workingBg="#3A3216", journal="#A9CFFF", journalBg="#1A3C66",
            figMat="#EEF1F3", figInk="#0D1B2E", figInk2="#34445A", figAccent="#17457A", figAccentSoft="#E3EAF3",
            shadow="none",
        ),
        "texture": GRID.format(c="rgba(169,207,255,0.07)", C="rgba(169,207,255,0.12)"),
        "edge": "none",
    },
    "intaglio": {
        "light": dict(
            bg="#F1F1E8", surface="#FAFAF5", surface2="#E7E8DD", rule="#D8DACC", rule2="#C2C5B4",
            ink="#121D18", ink2="#39463F", ink3="#59655F",
            accent="#1A5A43", accentFill="#1A5A43", accentInk="#F7FAF6", accentSoft="#E0ECE4",
            voice="#1A5A43", mark="#B02A33", key="#1A5A43", sel="#D3E6DA",
            ssrn="#284C99", ssrnBg="#E2E8F5", working="#6A5512", workingBg="#EEE8CE", journal="#1A5A43", journalBg="#E0ECE4",
            figMat="#FFFFFF", figInk="#121D18", figInk2="#39463F", figAccent="#1A5A43", figAccentSoft="#E0ECE4",
            shadow="0 1px 2px rgba(18,29,24,0.05), 0 8px 24px rgba(18,29,24,0.06)",
        ),
        "dark": dict(
            bg="#0B110E", surface="#101814", surface2="#16211B", rule="#1F2D26", rule2="#2D4036",
            ink="#E7EEE8", ink2="#B7C6BB", ink3="#8B9C90",
            accent="#85CFA8", accentFill="#85CFA8", accentInk="#06120C", accentSoft="#15291F",
            voice="#85CFA8", mark="#FF7B82", key="#85CFA8", sel="#1E4031",
            ssrn="#9DB7FF", ssrnBg="#172038", working="#E0C46B", workingBg="#28230F", journal="#85CFA8", journalBg="#15291F",
            figMat="#EDEFE7", figInk="#121D18", figInk2="#39463F", figAccent="#1A5A43", figAccentSoft="#E0ECE4",
            shadow="0 1px 2px rgba(0,0,0,0.3), 0 8px 24px rgba(0,0,0,0.35)",
        ),
        "mast": dict(
            bg="#0F2E24", surface="#153829", surface2="#1B4231", rule="#2A5541", rule2="#3A6B54",
            ink="#EEF3EC", ink2="#C3D4C8", ink3="#9DB5A6",
            accent="#A7DDBD", accentFill="#A7DDBD", accentInk="#0B2219", accentSoft="#1B4231",
            voice="#A7DDBD", mark="#FF8C92", key="#85CFA8", sel="#2A5541",
            ssrn="#AFC4FF", ssrnBg="#1C2B4F", working="#E6CB75", workingBg="#33300F", journal="#A7DDBD", journalBg="#1B4231",
            figMat="#EDEFE7", figInk="#121D18", figInk2="#39463F", figAccent="#1A5A43", figAccentSoft="#E0ECE4",
            shadow="none",
        ),
        "texture": HATCH.format(c="rgba(167,221,189,0.05)"),
        "edge": "none",
    },
    "signal": {
        "light": dict(
            bg="#F5F5F2", surface="#FFFFFF", surface2="#ECECE7", rule="#DCDCD6", rule2="#C6C6BF",
            ink="#0B1020", ink2="#3A4155", ink3="#5A6175",
            accent="#9A4A00", accentFill="#F2911F", accentInk="#0B1020", accentSoft="#FBEBD8",
            voice="#B35806", mark="#A34F00", key="#C96A08", sel="#FBDDB8",
            ssrn="#146B3A", ssrnBg="#E0F1E6", working="#5B45C6", workingBg="#ECE8FB", journal="#0E6470", journalBg="#DFF0F2",
            figMat="#FFFFFF", figInk="#0B1020", figInk2="#3A4155", figAccent="#9A4A00", figAccentSoft="#FBEBD8",
            shadow="none",
        ),
        "dark": dict(
            bg="#05070D", surface="#0A0E18", surface2="#111726", rule="#1C2439", rule2="#2B3653",
            ink="#ECE8DF", ink2="#C3C8D6", ink3="#8A93AD",
            accent="#FB8B1E", accentFill="#FB8B1E", accentInk="#0A0703", accentSoft="#2B1A06",
            voice="#FB8B1E", mark="#FB8B1E", key="#FB8B1E", sel="#1F2F5C",
            ssrn="#5FD38D", ssrnBg="#0D2418", working="#A08CFF", workingBg="#1B1838", journal="#7CC4CF", journalBg="#0F2A2E",
            figMat="#E8E4D9", figInk="#16161A", figInk2="#3F3F47", figAccent="#9A4A00", figAccentSoft="#FBEBD8",
            shadow="none",
        ),
        "mast": dict(
            bg="#0A1020", surface="#0E1528", surface2="#131B33", rule="#1E2740", rule2="#2C3A5C",
            ink="#ECE8DF", ink2="#C3C8D6", ink3="#8A93AD",
            accent="#FB8B1E", accentFill="#FB8B1E", accentInk="#0A0703", accentSoft="#2B1A06",
            voice="#FFB65C", mark="#FB8B1E", key="#FB8B1E", sel="#1F2F5C",
            ssrn="#5FD38D", ssrnBg="#0D2418", working="#A08CFF", workingBg="#1B1838", journal="#7CC4CF", journalBg="#0F2A2E",
            figMat="#E8E4D9", figInk="#16161A", figInk2="#3F3F47", figAccent="#9A4A00", figAccentSoft="#FBEBD8",
            shadow="none",
        ),
        "texture": DOTS.format(c="rgba(251,139,30,0.10)"),
        "edge": "inset 0 2px 0 #FB8B1E",
    },
    "folio": {
        "light": dict(
            bg="#F6F1E8", surface="#FDFAF4", surface2="#EEE7DA", rule="#E1D8C7", rule2="#CFC3AD",
            ink="#1E1814", ink2="#4B4039", ink3="#6B5F56",
            accent="#7A1D2C", accentFill="#7A1D2C", accentInk="#FFF8EE", accentSoft="#F3E2E1",
            voice="#7A1D2C", mark="#80611A", key="#7A1D2C", sel="#EBD3CF",
            ssrn="#1E5B4B", ssrnBg="#E2EDE6", working="#72561A", workingBg="#F1E6CC", journal="#7A1D2C", journalBg="#F3E2E1",
            figMat="#FFFDF8", figInk="#1E1814", figInk2="#4B4039", figAccent="#7A1D2C", figAccentSoft="#F3E2E1",
            shadow="0 1px 2px rgba(30,24,20,0.05), 0 8px 24px rgba(30,24,20,0.07)",
        ),
        "dark": dict(
            bg="#15110F", surface="#1C1714", surface2="#251E1A", rule="#322822", rule2="#47392F",
            ink="#F2EADF", ink2="#CEC0AF", ink3="#A39583",
            accent="#E9A99F", accentFill="#8E2433", accentInk="#FFF4EA", accentSoft="#3A1D20",
            voice="#E5B0A2", mark="#D9B46A", key="#E9A99F", sel="#4A2328",
            ssrn="#8FCFB5", ssrnBg="#14281F", working="#E2C27A", workingBg="#2B2414", journal="#E9A99F", journalBg="#3A1D20",
            figMat="#F1EADD", figInk="#1E1814", figInk2="#4B4039", figAccent="#7A1D2C", figAccentSoft="#F3E2E1",
            shadow="0 1px 2px rgba(0,0,0,0.3), 0 8px 24px rgba(0,0,0,0.35)",
        ),
        "mast": dict(
            bg="#2A1418", surface="#33191E", surface2="#3C1F25", rule="#553038", rule2="#6B3E47",
            ink="#F7EFE4", ink2="#DCC8B9", ink3="#BFA898",
            accent="#E7C27A", accentFill="#E7C27A", accentInk="#2A1418", accentSoft="#3C1F25",
            voice="#E9C58A", mark="#E7C27A", key="#E9A99F", sel="#5A2A33",
            ssrn="#9FD9C0", ssrnBg="#173326", working="#E7C27A", workingBg="#3D2E14", journal="#F0B3B8", journalBg="#4A2229",
            figMat="#F1EADD", figInk="#1E1814", figInk2="#4B4039", figAccent="#7A1D2C", figAccentSoft="#F3E2E1",
            shadow="none",
        ),
        "texture": WEAVE.format(c="rgba(231,194,122,0.035)"),
        "edge": "inset 0 1px 0 rgba(231,194,122,0.55), inset 0 4px 0 #2A1418, inset 0 5px 0 rgba(231,194,122,0.35)",
    },
}

ROOMS = {"research": "cyanotype", "thesis": "intaglio", "projects": "signal", "press": "folio"}
HOUSE = "research"

VARS = {
    "bg": "--bg", "surface": "--surface", "surface2": "--surface-2", "rule": "--rule", "rule2": "--rule-2",
    "ink": "--ink", "ink2": "--ink-2", "ink3": "--ink-3",
    "accent": "--accent", "accentFill": "--accent-fill", "accentInk": "--accent-ink", "accentSoft": "--accent-soft",
    "voice": "--voice", "mark": "--mark", "key": "--key", "sel": "--sel",
    "ssrn": "--ssrn", "ssrnBg": "--ssrn-bg", "working": "--working", "workingBg": "--working-bg",
    "journal": "--journal", "journalBg": "--journal-bg",
    "figMat": "--figure-bg", "figInk": "--fig-ink", "figInk2": "--fig-ink-2",
    "figAccent": "--fig-accent", "figAccentSoft": "--fig-accent-soft", "shadow": "--shadow",
}

# (foreground, background, minimum ratio, what it is)
PAIRS = [
    ("ink", "bg", 7, "body text"), ("ink", "surface", 7, "card text"),
    ("ink2", "bg", 4.5, "secondary text"), ("ink2", "surface", 4.5, "card prose"),
    ("ink3", "bg", 4.5, "kickers, meta"), ("ink3", "surface", 4.5, "card meta"), ("ink3", "surface2", 4.5, "meta on tint"),
    ("accent", "bg", 4.5, "links"), ("accent", "surface", 4.5, "card links"),
    ("accentInk", "accentFill", 4.5, "button text"), ("voice", "bg", 3, "tagline (large)"),
    ("mark", "bg", 4.5, "principle numbers, current page"), ("mark", "surface2", 4.5, "current page pill"),
    ("ssrn", "ssrnBg", 4.5, "SSRN chip"), ("working", "workingBg", 4.5, "working chip"), ("journal", "journalBg", 4.5, "thesis chip"),
    ("figInk", "figMat", 7, "figure number"), ("figInk2", "figMat", 4.5, "figure caption"),
    ("key", "bg", 3, "key square (non-text)"),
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


def tokens(t, indent="  "):
    return "\n".join(f"{indent}{VARS[k]}: {v};" for k, v in t.items())


def css_block():
    out = ["/* rooms:begin. Generated by tools/palettes.py (palette constants live there); do not edit by hand. */"]
    keys = "; ".join(f"--kb-{room}: {PALETTES[p]['mast']['key']}" for room, p in ROOMS.items())
    out.append(f":root {{ {keys}; }}")
    for room, p in ROOMS.items():
        sel = f":root, .z-{room}" if room == HOUSE else f".z-{room}"
        out.append(f"{sel} {{\n{tokens(PALETTES[p]['light'])}\n  color-scheme: light;\n}}")
    dark = []
    for room, p in ROOMS.items():
        sel = (":root:not([data-theme=\"light\"]), :root:not([data-theme=\"light\"]) .z-research" if room == HOUSE
               else f":root:not([data-theme=\"light\"]) .z-{room}")
        dark.append(f"  {sel} {{\n{tokens(PALETTES[p]['dark'], '    ')}\n    color-scheme: dark;\n  }}")
    out.append("@media (prefers-color-scheme: dark) {\n" + "\n".join(dark) + "\n}")
    for room, p in ROOMS.items():
        sel = (":root[data-theme=\"dark\"], :root[data-theme=\"dark\"] .z-research" if room == HOUSE
               else f":root[data-theme=\"dark\"] .z-{room}")
        out.append(f"{sel} {{\n{tokens(PALETTES[p]['dark'])}\n  color-scheme: dark;\n}}")
    # Mastheads: the room's night colors on its band, in both modes. html:root lifts them over the dark rules.
    for room, p in ROOMS.items():
        P = PALETTES[p]
        out.append(f"html:root .mast.z-{room} {{\n{tokens(P['mast'])}\n  --texture: {P['texture']};\n  --edge: {P['edge']};\n  color-scheme: dark;\n}}")
    out.append("/* rooms:end */")
    return "\n".join(out) + "\n"


def write_css():
    text = CSS.read_text()
    block = css_block()
    pat = re.compile(r"/\* rooms:begin.*?/\* rooms:end \*/\n", re.S)
    if not pat.search(text):
        raise SystemExit("site.css has no rooms:begin/rooms:end markers")
    CSS.write_text(pat.sub(lambda m: block, text, count=1))


def check():
    bad = 0
    for p, P in PALETTES.items():
        for mode in ("light", "dark", "mast"):
            t = P[mode]
            fails = []
            for fg, bg, need, what in PAIRS:
                r = ratio(t[fg], t[bg])
                if r < need:
                    bad += 1
                    fails.append(f"FAIL {fg}/{bg} {r:.2f} < {need} ({what})")
            low = min((ratio(t[fg], t[bg]), f"{fg}/{bg}") for fg, bg, need, _ in PAIRS if need >= 4.5)
            print(f"{p:10} {mode:5}  lowest text pair {low[0]:.2f} ({low[1]})" + "".join("\n    " + f for f in fails))
    return bad


def room_of(active):
    """Nav label of a page -> its room."""
    return {"Research": "research", "Thesis": "thesis", "Projects": "projects", "CV": "press", "Writing": "press"}.get(active, HOUSE)


if __name__ == "__main__":
    write_css()
    sys.exit(1 if check() else 0)
