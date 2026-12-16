#!/usr/bin/env python3
"""Build assets/data/binrisk.json, the data behind /projects/binary-risk, from the binary-book-risk repo.

Usage: python3 tools/binrisk_data.py [REPO]
  REPO defaults to $BINRISK_REPO, else the binary-book-risk folder next to this repo's parent.

Every number the page states comes from the repo: the tables are its results/ CSVs and report/data
files, and the prose numbers are the macros in report/numbers.tex, which the repo's own
src/export_report.py generates from results/. The report PDF is copied to papers/.
"""
import csv
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "data" / "binrisk.json"
PDF = ROOT / "papers" / "yadav-2026-binary-contract-risk.pdf"


def find_repo():
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    if os.environ.get("BINRISK_REPO"):
        return Path(os.environ["BINRISK_REPO"])
    for p in ROOT.parents:
        if (p / "binary-book-risk" / "report" / "numbers.tex").exists():
            return p / "binary-book-risk"
    sys.exit("binary-book-risk repo not found: pass its path")


def macros(path):
    """\\newcommand{\\name}{value} -> {name: plain text}."""
    out = {}
    for m in re.finditer(r"\\newcommand\{\\(\w+)\}\{(.*)\}\s*$", path.read_text(), re.M):
        v = m.group(2).replace("{,}", ",").replace("\\$", "$").replace("\\%", "%").replace("\\,", " ")
        out[m.group(1)] = v
    return out


def rows(path, sep=","):
    with open(path) as fh:
        if sep == " ":
            lines = [l.split() for l in fh if l.strip()]
            return [dict(zip(lines[0], r)) for r in lines[1:]]
        return list(csv.DictReader(fh))


def num(x):
    return round(float(x), 6)


def main():
    repo = find_repo()
    res, rep = repo / "results", repo / "report"
    main_rows = [{"model": r["model"], "side": r["side"], "rate": num(r["rate"]), "lo": num(r["rate_lo"]),
                  "hi": num(r["rate_hi"]), "z2": num(r["z2"]), "z2lo": num(r["z2_lo"]), "z2hi": num(r["z2_hi"]), "var": num(r["mean_var"]), "n": int(r["n"])}
                 for r in rows(res / "backtest_main.csv")]
    regime = [{"group": r["group"], "model": r["model"], "side": r["side"], "n": int(r["n"]), "rate": num(r["rate"])}
              for r in rows(res / "rates_by_regime.csv")]
    fomc = [[num(r["hd"]), num(r["p"]), num(r["var_hs"]), num(r["var_fhsx"]), num(r["var_bin"]), num(r["loss"])]
            for r in rows(rep / "data" / "fomc.dat", " ")]
    basel = [[num(r["t"]), int(float(r["HS"])), int(float(r["IND"])), int(float(r["EVT"]))] for r in rows(rep / "data" / "basel.dat", " ")]
    books = [{"book": r["book"], "settle": r["J"] == "True", "n": int(r["n"]), "HS": num(r["HS"]), "IND": num(r["IND"]),
              "EVT": num(r["EVT"])} for r in rows(rep / "data" / "event_books.csv")]
    limits = [{k: (r[k] if k in ("venue", "rule") else num(r[k])) for k in r if k != ""} for r in rows(res / "limits.csv")]
    out = {"source": "binary-book-risk: results/, report/data/ and report/numbers.tex",
           "n": macros(rep / "numbers.tex"), "main": main_rows, "regime": regime, "fomc": fomc, "basel": basel,
           "books": books, "limits": limits}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    shutil.copyfile(rep / "main.pdf", PDF)
    print("wrote", OUT.relative_to(ROOT), round(OUT.stat().st_size / 1e3), "kB;", PDF.relative_to(ROOT),
          round(PDF.stat().st_size / 1e6, 2), "MB;", len(out["n"]), "numbers")


if __name__ == "__main__":
    main()
