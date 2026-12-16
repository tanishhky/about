#!/usr/bin/env python3
"""Build assets/data/nyc311.json, the data behind /projects/nyc-311, from the 2024 NYC 311 download.

Usage: PYTHON tools/nyc311_data.py PROJECT_DIR [RAW_PARQUET]
  PYTHON       an interpreter with pandas and pyarrow
  PROJECT_DIR  the FRE-GY 6191 project folder (its prep.py does the cleaning, so the page and the
               course notebook read the same rows)
  RAW_PARQUET  defaults to PROJECT_DIR/data/nyc311_2024_raw.parquet (NYC Open Data, erm2-nwe9, 2024)

Every number the page states is computed here and stored under "findings", so build.py never
types a number by hand. The Bronx burst (one coordinate, tens of thousands of residential-noise
reports) is kept apart: tables carry a burst axis, and findings exclude it unless they say so.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "data" / "nyc311.json"

BOROUGHS = ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island"]
LAT0, LON0, DLAT, DLON = 40.49, -74.26, 0.006, 0.0075     # map grid, cells about 650 m square


def main():
    project = Path(sys.argv[1])
    raw = Path(sys.argv[2]) if len(sys.argv) > 2 else project / "data" / "nyc311_2024_raw.parquet"
    sys.path.insert(0, str(project))
    import prep  # noqa: E402  (the course project's own cleaning)

    fams = prep.FAMILIES
    df = prep.load_clean(raw)
    df = df[df.borough.isin(BOROUGHS)].copy()
    df["fi"] = df.family.map({f: i for i, f in enumerate(fams)})
    df["bi"] = df.borough.map({b: i for i, b in enumerate(BOROUGHS)})
    df["b"] = df.burst.astype(int)
    df["doy"] = df.created.dt.day_of_year - 1
    nf, nb = len(fams), len(BOROUGHS)

    # counts by burst x family x borough x month, and x weekday-hour
    mb = np.zeros((2, nf, nb, 12), dtype=int)
    np.add.at(mb, (df.b, df.fi, df.bi, df.month - 1), 1)
    wh = np.zeros((2, nf, nb, 7 * 24), dtype=int)
    np.add.at(wh, (df.b, df.fi, df.bi, df.weekday * 24 + df.hour), 1)
    daily = np.zeros((2, nf, 366), dtype=int)
    np.add.at(daily, (df.b, df.fi, df.doy), 1)

    clean = df[~df.burst]
    closed = clean.dropna(subset=["hours_to_close"])

    # time to close: medians are not additive, so store each cut the page shows
    med = lambda s: round(float(s.median()), 2)
    resp = {
        "borough": [med(closed[closed.bi == j].hours_to_close) for j in range(nb)],
        "family": [med(closed[closed.fi == i].hours_to_close) for i in range(nf)],
        "fam_bor": [[med(g.hours_to_close) if len(g) >= 200 else None
                     for j in range(nb) for g in [closed[(closed.fi == i) & (closed.bi == j)]]] for i in range(nf)],
        "fam_bor_n": [[int(((closed.fi == i) & (closed.bi == j)).sum()) for j in range(nb)] for i in range(nf)],
        "closed_share": round(float(clean.hours_to_close.notna().mean()), 4),
    }

    # map: counts per grid cell and family, burst excluded; the burst point is drawn on its own
    g = clean.dropna(subset=["latitude", "longitude"])
    g = g[g.latitude.between(40.49, 40.92) & g.longitude.between(-74.26, -73.69)]
    gi = ((g.latitude - LAT0) / DLAT).round().astype(int)
    gj = ((g.longitude - LON0) / DLON).round().astype(int)
    cells = pd.DataFrame({"i": gi, "j": gj, "f": g.fi}).value_counts().reset_index(name="n")
    geo = [[] for _ in fams]
    for i, j, f, n in cells.itertuples(index=False):
        geo[f].append([int(i), int(j), int(n)])
    grid = {"lat0": LAT0, "lon0": LON0, "dlat": DLAT, "dlon": DLON,
            "rows": int(gi.max()) + 1, "cols": int(gj.max()) + 1,
            "burst": [int(round((prep.BURST_LAT - LAT0) / DLAT)), int(round((prep.BURST_LON - LON0) / DLON))]}

    # ZIPs: volume against the median wait, burst excluded
    z = closed[closed.incident_zip.astype(str).str.fullmatch(r"\d{5}")]
    zg = z.groupby("incident_zip").agg(n=("unique_key", "size"), med=("hours_to_close", "median"),
                                       bor=("bi", lambda s: int(s.mode().iat[0])),
                                       top=("complaint_type", lambda s: s.mode().iat[0]))
    zg = zg[zg.n >= 500].sort_values("n", ascending=False)
    zips = [[k, int(r.bor), int(r.n), round(float(r.med), 2), r.top] for k, r in zg.iterrows()]
    zip_rank_corr = float(zg.n.rank().corr(zg.med.rank()))

    # findings, each recomputed here
    heat = fams.index("Heat & Hot Water")
    noise = fams.index("Noise")
    housing = fams.index("Housing Repairs")
    mb_clean = mb[0]
    heat_m = mb_clean[heat].sum(axis=0)
    nz = clean[clean.fi == noise]
    night = nz.hour.isin([22, 23, 0, 1, 2, 3])
    weekend = lambda d: float(d.weekday.isin([5, 6]).mean())
    apr = pd.Timestamp("2024-04-15").day_of_year - 1
    apr_days = [d for d in range(pd.Timestamp("2024-04-01").day_of_year - 1, pd.Timestamp("2024-04-30").day_of_year) if d != apr]
    spike = lambda f: float(daily[0, f, apr] / np.median(daily[0, f, apr_days]))
    bx, qn = BOROUGHS.index("Bronx"), BOROUGHS.index("Queens")
    flips = [fams[i] for i in range(nf) if resp["fam_bor"][i][bx] is not None and resp["fam_bor"][i][qn] is not None
             and resp["fam_bor"][i][bx] <= resp["fam_bor"][i][qn]]
    compared = [fams[i] for i in range(nf) if resp["fam_bor"][i][bx] is not None and resp["fam_bor"][i][qn] is not None]
    # mix check: Bronx close times reweighted to Queens' family mix (weighted median)
    cb, cq = closed[closed.bi == bx], closed[closed.bi == qn]
    wts = cb.fi.map(cq.fi.value_counts(normalize=True) / cb.fi.value_counts(normalize=True)).to_numpy()
    xs = cb.hours_to_close.to_numpy()
    o = np.argsort(xs)
    cw = np.cumsum(wts[o])
    bronx_at_queens_mix = float(xs[o][np.searchsorted(cw, cw[-1] / 2)])
    bur = df[df.burst]
    bdaily = daily[1].sum(axis=0)
    findings = {
        "rows": int(len(df)), "types": int(df.complaint_type.nunique()), "agencies": int(df.agency.nunique()),
        "zips": int(df.incident_zip.astype(str).str.fullmatch(r"\d{5}").pipe(lambda m: df.incident_zip[m].nunique())),
        "busiest_family": fams[int(mb_clean.sum(axis=(1, 2)).argmax())],
        "busiest_family_share": round(float(mb_clean.sum(axis=(1, 2)).max() / mb_clean.sum()), 4),
        "heat_peak_month": int(heat_m.argmax()) + 1, "heat_low_month": int(heat_m.argmin()) + 1,
        "heat_peak_to_low": round(float(heat_m.max() / heat_m.min()), 1),
        "heat_dec_aug": round(float(heat_m[11] / heat_m[7]), 1),
        "noise_night_share": round(float(night.mean()), 4),
        "noise_weekend_share": round(weekend(nz), 4), "all_weekend_share": round(weekend(clean), 4),
        "apr15_heat_x": round(spike(heat), 1), "apr15_housing_x": round(spike(housing), 1),
        "bronx_median_h": resp["borough"][bx], "queens_median_h": resp["borough"][qn],
        "bronx_median_at_queens_mix_h": round(bronx_at_queens_mix, 2),
        "bronx_le_queens_within": len(flips), "families_compared": len(compared),
        "bronx_share_all": round(float(mb_clean[:, bx, :].sum() / mb_clean.sum()), 4),
        "bronx_share_heat": round(float(mb_clean[heat, bx, :].sum() / mb_clean[heat].sum()), 4),
        "bronx_share_housing": round(float(mb_clean[housing, bx, :].sum() / mb_clean[housing].sum()), 4),
        "seasonal_ratio": [round(float(m.max() / m.min()), 1) for m in mb_clean.sum(axis=1)],
        "bronx_heat_housing_share": round(float(mb_clean[[heat, housing], bx, :].sum() / mb_clean[:, bx, :].sum()), 4),
        "queens_heat_housing_share": round(float(mb_clean[[heat, housing], qn, :].sum() / mb_clean[:, qn, :].sum()), 4),
        "zip_rank_corr": round(zip_rank_corr, 2), "zips_shown": len(zips),
        "burst_rows": int(len(bur)), "burst_share_of_noise": round(float(len(bur) / (df.fi == noise).sum()), 4),
        "burst_mobile_share": round(float((bur.open_data_channel_type.str.upper() == "MOBILE").mean()), 4),
        "burst_from_sept_share": round(float((bur.month >= 9).mean()), 4),
        "burst_max_day": int(bdaily.max()), "burst_max_date": str((pd.Timestamp("2024-01-01") + pd.Timedelta(days=int(bdaily.argmax()))).date()),
        "closed_share": resp["closed_share"],
    }

    out = {"source": "NYC Open Data, 311 Service Requests from 2010 to Present (erm2-nwe9), created in calendar 2024",
           "families": fams, "boroughs": BOROUGHS, "mb": mb.tolist(), "wh": wh.tolist(), "daily": daily.tolist(),
           "resp": resp, "grid": grid, "geo": geo, "zips": zips, "findings": findings}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    print(json.dumps(findings, indent=1))
    print("wrote", OUT.relative_to(ROOT), round(os.path.getsize(OUT) / 1e3), "kB")


if __name__ == "__main__":
    main()
