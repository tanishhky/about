#!/usr/bin/env python3
"""Build the public edition of the Broadcom (AVGO) initiation report into papers/.

Usage: python3 tools/editions/avgo.py [PYTHON]
  PYTHON: an interpreter with matplotlib and pandas (default: ~/venvs/fre6921/bin/python)

Reads the sibling AVGO repository (../AVGO next to this repo's checkout, or $AVGO_REPO), copies the
report, its cached data and the figure script into a scratch folder, and changes only the look:
Signal colors (the Projects room of this site), IBM Plex type, an outcome stamp on the cover, and
no em or en dashes. Figures are redrawn from the cached data/ and output/ files, never refetched,
so the analysis and every number stay as published on 29 April 2026; the script checks that by
comparing every number in the original PDF's text with the edition's.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "papers" / "yadav-2026-broadcom-initiation.pdf"
STAMP_NUMBERS = Counter({"2": 1, "2026": 3, "481.57": 1, "23,": 1, "29": 1, "2026.": 1})


def avgo_repo():
    if os.environ.get("AVGO_REPO"):
        return Path(os.environ["AVGO_REPO"])
    for base in [ROOT, *ROOT.parents]:
        if (base / "AVGO" / "report").is_dir():
            return base / "AVGO"
    sys.exit("AVGO repository not found; set AVGO_REPO")


# Signal print palette for the figures, in the figure script's own slot names. Order checked with the
# dataviz validator (lightness, chroma, CVD and normal-vision separation, contrast on white): amber,
# blue, magenta, green, then violet and aqua for the two bars only the deal timeline uses.
FIG_PALETTE = [
    ("NYU_VIOLET   = '#57068C'", "NYU_VIOLET   = '#C96A08'"),
    ("NYU_LIGHT    = '#8900E1'", "NYU_LIGHT    = '#257DE0'"),
    ("NYU_DARK     = '#330050'", "NYU_DARK     = '#0B1020'"),
    ("NYU_GREY     = '#404040'", "NYU_GREY     = '#5A6175'"),
    ("NYU_LGREY    = '#D8D8D8'", "NYU_LGREY    = '#DCDCD6'"),
    ("ACCENT_GOLD  = '#C99700'", "ACCENT_GOLD  = '#D6457F'"),
    ("ACCENT_GREEN = '#0E7C3A'", "ACCENT_GREEN = '#008A17'"),
    ("ACCENT_RED   = '#A4123F'", "ACCENT_RED   = '#B3261E'"),
    ("'#993366'", "'#6A4CE2'"), ("'#660066'", "'#00A888'"), ("'#333333'", "'#3A4155'"),
    # the risk matrix is a traffic light: its middle band goes amber, not the magenta series color
    ("(ACCENT_GOLD if score > 0.20 else ACCENT_GREEN)", "(NYU_VIOLET if score > 0.20 else ACCENT_GREEN)"),
    ("'N': ACCENT_GOLD", "'N': NYU_GREY"),
    ("    'font.family': 'serif',", "    'font.family': 'IBM Plex Sans',"),
    # a pair of dollar signs turns matplotlib text into math; the original lost "$21B" this way
    ("'$21B+ committed; $42B FY27'", "r'\\$21B+ committed; \\$42B FY27'"),
]
PLEX = "/usr/local/texlive/2026/texmf-dist/fonts/opentype/ibm/plex/IBMPlexSans-{}.otf"


def patch_figures(path):
    s = path.read_text()
    for a, b in FIG_PALETTE:
        assert a in s, a
        s = s.replace(a, b)
    fonts = "".join(f"font_manager.fontManager.addfont('{PLEX.format(w)}')\n" for w in ("Regular", "Medium", "SemiBold", "Bold", "Italic"))
    s = s.replace("import warnings\n", "import warnings\nfrom matplotlib import font_manager\n" + fonts, 1)
    s = s.replace(" \u2014 ", ": ").replace("\u2014", ", ")
    path.write_text(s)


def patch_tex(s):
    def rep(a, b, count=1):
        nonlocal s
        n = s.count(a)
        assert n == count, (a[:70], n)
        s = s.replace(a, b)

    # credit: the teammate's name as NYU spells it (the original report has a typo)
    rep("Martin Baretto", "Martin Barreto", s.count("Martin Baretto") or 1)

    # colors: the NYU names stay (the body uses them everywhere), their values become Signal print colors
    for name, old, new in [("nyuviolet", "57068C", "0A1020"), ("nyulight", "8900E1", "C96A08"), ("nyudark", "330050", "0A1020"),
                           ("nyugrey", "404040", "3A4155"), ("nyulgrey", "D8D8D8", "DCDCD6"), ("accentgold", "C99700", "C96A08"),
                           ("accentgreen", "0E7C3A", "146B3A"), ("rowshade", "F2EAFB", "FBEBD8"),
                           ("tickerblack", "0C0C18", "0A1020"), ("tickergrey", "1F1F2E", "131B33")]:
        rep(f"\\definecolor{{{name}}}{{HTML}}{{{old}}}", f"\\definecolor{{{name}}}{{HTML}}{{{new}}}")
    rep("\\definecolor{tickergrey}{HTML}{131B33}", "\\definecolor{tickergrey}{HTML}{131B33}\n"
        "\\definecolor{signalkey}{HTML}{C96A08}\n\\definecolor{signalfill}{HTML}{F2911F}\n\\definecolor{signalaccent}{HTML}{9A4A00}\n"
        "\\definecolor{signalgreen}{HTML}{146B3A}\n\\definecolor{signalgreenbg}{HTML}{E0F1E6}")

    # type: IBM Plex Sans throughout, Plex Mono for the stamp (Type 1 under pdflatex)
    rep("\\usepackage[T1]{fontenc}", "\\usepackage[T1]{fontenc}\n\\usepackage[sfdefault]{plex-sans}\n\\usepackage{plex-mono}")

    # rules and labels in the amber key
    rep("\\renewcommand{\\headrule}{{\\color{nyuviolet}\\hrule", "\\renewcommand{\\headrule}{{\\color{signalkey}\\hrule")
    rep("[{\\color{nyulgrey}\\titlerule[1pt]}]", "[{\\color{signalkey}\\titlerule[1pt]}]")
    rep("labelfont={bf,color=nyuviolet}", "labelfont={bf,color=signalaccent}")

    # cover: amber stripe, amber BUY box with midnight text, accent subline
    rep("\\fill[nyuviolet] ([yshift=-0.85in]current page.north west)", "\\fill[signalfill] ([yshift=-0.85in]current page.north west)")
    rep("\\fill[accentgreen] ([xshift=0.6in,yshift=-3.65in]", "\\fill[signalfill] ([xshift=0.6in,yshift=-3.65in]")
    rep("\\node[anchor=center,text=white,font=\\fontsize{28}{32}\\bfseries]", "\\node[anchor=center,text=tickerblack,font=\\fontsize{28}{32}\\bfseries]")
    rep("\\node[anchor=north west,text=nyuviolet,font=\\fontsize{14}{18}\\bfseries,inner sep=0pt,text width=7.2in]",
        "\\node[anchor=north west,text=signalaccent,font=\\fontsize{14}{18}\\bfseries,inner sep=0pt,text width=7.2in]")

    # cover: the outcome stamp, right of the BUY ribbon
    STAMP = r"""
    % --- Outcome stamp (public edition, December 2026) ---
    \draw[signalgreen,line width=1.2pt,fill=signalgreenbg,rounded corners=3pt]
      ([xshift=5.0in,yshift=-3.60in]current page.north west) rectangle ([xshift=-0.55in,yshift=-4.32in]current page.north east);
    \node[anchor=north west,text=signalgreen,font=\fontsize{12}{14}\ttfamily\bfseries,inner sep=0pt]
      at ([xshift=5.16in,yshift=-3.72in]current page.north west) {$\checkmark$\,TARGET HIT \textbar{} 2 JUN 2026};
    \node[anchor=north west,text=tickerblack,font=\fontsize{8.5}{10.5}\selectfont,inner sep=0pt,text width=2.62in]
      at ([xshift=5.16in,yshift=-3.98in]current page.north west)
      {\raggedright Closed at \$481.57 on trading day 23, seven months inside the Dec-2026 horizon.\par};
    """
    anchor = "  at ([xshift=2.85in,yshift=-4.23in]current page.north west) {Implied upside +18.8\\%};\n"
    rep(anchor, anchor + STAMP)

    # cover footer: say what this edition changed
    rep("Student-prepared educational research; not investment advice. Data as of 29 April 2026.",
        "Student-prepared educational research; not investment advice. Data as of 29 April 2026. "
        "Public edition, December 2026: new colors, type and the outcome stamp; the analysis and every number are as published on 29 April 2026.")

    # dashes, outside comments: em dash -> comma; empty table cell -> n/a; spaced range -> "to"; other ranges -> hyphen
    out = []
    for line in s.split("\n"):
        if line.lstrip().startswith("%"):
            out.append(line)
            continue
        line = line.replace("---", ", ")
        line = re.sub(r"(&\s*)--(\s*(?:\\\\|&))", r"\1n/a\2", line)
        line = line.replace(" -- ", " to ").replace("--", "-")
        if "shift=" not in line:
            line = re.sub(r"(?<=\d)-(?=\d)", r"\\mbox{-}", line)
        out.append(line)
    s = "\n".join(out)
    s = s.replace(", , ", ", ")
    s = s.replace(" — ", ": ").replace("—", ", ")
    assert "—" not in s and "–" not in s and "--" not in "\n".join(l for l in s.split("\n") if not l.lstrip().startswith("%"))
    return s


def numbers(pdf):
    text = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return Counter(re.findall(r"\d[\d,]*\.?\d*", text))


def main():
    python = sys.argv[1] if len(sys.argv) > 1 else str(Path.home() / "venvs" / "fre6921" / "bin" / "python")
    src = avgo_repo()
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp)
        for d in ("report", "data", "output"):
            shutil.copytree(src / d, w / d)
        (w / "scripts").mkdir()
        shutil.copy(src / "scripts" / "03_figures.py", w / "scripts")
        patch_figures(w / "scripts" / "03_figures.py")
        subprocess.run([python, "-I", "scripts/03_figures.py"], cwd=w, check=True, stdout=subprocess.DEVNULL)
        for f in (w / "figures").glob("*.png"):
            shutil.copy(f, w / "report" / f.name)
        tex = w / "report" / "AVGO_Equity_Research_Report.tex"
        tex.write_text(patch_tex(tex.read_text()))
        for _ in range(2):
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex.name], cwd=tex.parent,
                               capture_output=True, text=True)
            if r.returncode:
                sys.exit(r.stdout[-3000:])
        pdf = tex.with_suffix(".pdf")
        extra = numbers(pdf) - numbers(src / "report" / "AVGO_Equity_Research_Report.pdf")
        missing = numbers(src / "report" / "AVGO_Equity_Research_Report.pdf") - numbers(pdf)
        assert not missing and extra == STAMP_NUMBERS, (dict(missing), dict(extra))
        OUT.parent.mkdir(exist_ok=True)
        shutil.copy(pdf, OUT)
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
