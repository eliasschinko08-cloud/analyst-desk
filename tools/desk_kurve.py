"""US-Zinskurve komplett (13.12.2026, Bloomberg-Funktion „GC“ mit freien Daten): Renditen der US-Staatsanleihen von 1 Monat
bis 30 Jahre aus FRED (Federal Reserve Bank of St. Louis, kostenlos, kein Schlüssel). Kurve heute, vor 1 Monat und vor 1 Jahr.
Nur Lagebild – geht in keine Regel ein. Speicher: data/desk/macro/<ID>.csv (wie die übrigen FRED-Reihen).

    python -m tools.desk_kurve            # laden und drucken
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MACRO = ROOT / "data" / "desk" / "macro"
# (FRED-ID, Beschriftung, Laufzeit in Jahren)
KURVE = [("DGS1MO", "1 M", 1 / 12), ("DGS3MO", "3 M", 0.25), ("DGS6MO", "6 M", 0.5), ("DGS1", "1 J", 1), ("DGS2", "2 J", 2),
         ("DGS3", "3 J", 3), ("DGS5", "5 J", 5), ("DGS7", "7 J", 7), ("DGS10", "10 J", 10), ("DGS20", "20 J", 20), ("DGS30", "30 J", 30)]


def laden(out: Path = MACRO, start: str = "2023-01-01", get=None) -> dict:
    from tools import desk_sources as SRC
    get = get or SRC._get
    out.mkdir(parents=True, exist_ok=True)
    st = {}
    for sid, *_ in KURVE:
        try:
            r = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={start}")
            d = pd.read_csv(io.StringIO(r.text))
            d.columns = ["date", "value"]
            d["value"] = pd.to_numeric(d["value"], errors="coerce")
            d = d.dropna()
            p = out / f"{sid}.csv"
            if p.exists():
                old = pd.read_csv(p)
                d = pd.concat([old[~old["date"].isin(d["date"])], d]).sort_values("date")
            d.to_csv(p, index=False)
            st[sid] = len(d)
        except Exception as e:                       # eine Laufzeit blockiert nie die anderen
            st[sid] = f"fehler {str(e)[:40]}"
    return st


# Euroraum (13.12.2026): EZB-Zinsstrukturkurve AAA-Staatsanleihen (Kassazins), gleiche Laufzeiten wie US ab 3 Monate
EZB = [("SR_3M", "DGS3MO"), ("SR_6M", "DGS6MO"), ("SR_1Y", "DGS1"), ("SR_2Y", "DGS2"), ("SR_3Y", "DGS3"), ("SR_5Y", "DGS5"),
       ("SR_7Y", "DGS7"), ("SR_10Y", "DGS10"), ("SR_20Y", "DGS20"), ("SR_30Y", "DGS30")]
EZB_DATEI = ROOT / "data" / "desk" / "positionierung" / "ezb_kurve_voll.csv"


def ezb_laden(out: Path = EZB_DATEI, get=None, start: str | None = None) -> int:
    """Alle Laufzeiten der EZB-Kurve (SDMX, data-api.ecb.europa.eu, kostenlos) der letzten ≈ 13 Monate."""
    import requests
    from tools.desk_positionierung import ECB_URL
    from tools.desk_positionierung import UA

    def _g(u):                                       # EZB-Server antwortet zeitweise langsam → bis zu 3 Versuche
        for k in range(3):
            try:
                return requests.get(u, headers=UA, timeout=90)
            except requests.RequestException:
                if k == 2:
                    raise
                import time
                time.sleep(5 * (k + 1))
    get = get or _g
    start = start or (pd.Timestamp.now() - pd.DateOffset(months=13)).strftime("%Y-%m-%d")
    s = {}
    for lz, _ in EZB:
        r = get(ECB_URL.format(laufzeit=lz, start=start))
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        s[lz] = pd.Series(d["OBS_VALUE"].to_numpy(float), index=d["TIME_PERIOD"].astype(str)).sort_index()
    df = pd.DataFrame(s).dropna(how="all")
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index_label="datum")
    return len(df)


def ezb_kurve(path: Path = EZB_DATEI) -> dict:
    """EZB-Kurve heute/vor 1 M/vor 1 J, je Laufzeit der passenden US-ID zugeordnet (für den gemeinsamen Chart)."""
    if not path.exists():
        return {}
    d = pd.read_csv(path)
    d["datum"] = pd.to_datetime(d["datum"])
    d = d.sort_values("datum")
    stand = d["datum"].max()
    out = {"stand": str(stand.date()), "quelle": "EZB Data Portal, AAA-Staatsanleihen Euroraum (YC, Kassazins)", "us_id": [], "heute": [], "vor_1m": [], "vor_1j": []}
    for lz, us in EZB:
        if lz not in d:
            continue
        out["us_id"].append(us)
        for k, dt in (("heute", stand), ("vor_1m", stand - pd.DateOffset(months=1)), ("vor_1j", stand - pd.DateOffset(years=1))):
            x = d[(d["datum"] <= dt)][lz].dropna()
            out[k].append(round(float(x.iloc[-1]), 3) if len(x) else None)
    return out


def _am(d: pd.DataFrame, tag: pd.Timestamp) -> float | None:
    x = d[pd.to_datetime(d["date"]) <= tag]
    return float(x["value"].iloc[-1]) if len(x) else None


def kurve(base: Path = MACRO) -> dict:
    """Für die App: Laufzeiten und Renditen heute (letzter gemeinsamer Stand), vor 1 Monat, vor 1 Jahr."""
    reihen = {}
    for sid, lab, j in KURVE:
        p = base / f"{sid}.csv"
        if p.exists():
            reihen[sid] = pd.read_csv(p)
    if len(reihen) < 3:
        return {}
    stand = min(pd.to_datetime(d["date"]).max() for d in reihen.values())
    out = {"stand": str(stand.date()), "quelle": "FRED (US Treasury, konstante Laufzeit)", "laufzeiten": [], "heute": [], "vor_1m": [], "vor_1j": []}
    for sid, lab, j in KURVE:
        if sid not in reihen:
            continue
        d = reihen[sid]
        out["laufzeiten"].append({"id": sid, "label": lab, "jahre": j})
        for k, dt in (("heute", stand), ("vor_1m", stand - pd.DateOffset(months=1)), ("vor_1j", stand - pd.DateOffset(years=1))):
            out[k].append(_am(d, dt))
    h = dict(zip([x["id"] for x in out["laufzeiten"]], out["heute"]))
    if h.get("DGS10") is not None and h.get("DGS3MO") is not None:
        out["spread_10j_3m"] = round(h["DGS10"] - h["DGS3MO"], 3)
    if h.get("DGS10") is not None and h.get("DGS2") is not None:
        out["spread_10j_2j"] = round(h["DGS10"] - h["DGS2"], 3)
    out["ezb"] = ezb_kurve()
    return out


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--offline" not in argv:
        print(laden(), "EZB-Tage:", ezb_laden())
    print(kurve())


if __name__ == "__main__":
    main()
