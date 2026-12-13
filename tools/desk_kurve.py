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
    return out


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--offline" not in argv:
        print(laden())
    print(kurve())


if __name__ == "__main__":
    main()
