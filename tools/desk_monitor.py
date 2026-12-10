"""Markt-Monitor (Terminal-Richtung Punkt 3, 10.12.2026): alle Märkte auf einen Blick, Veränderung 1 Tag / 1 Woche / 1 Monat.

Quellen im Desk: Indizes (Yahoo, `data/desk/indizes/`), Index- und Sektor-ETFs (Yahoo, `data/desk/prices/`), Zinsen/Dollar/Öl
(FRED, `data/desk/macro/`). Zinsen und Aufschläge als Veränderung in Prozentpunkten, alles andere in Prozent. Gold und Bitcoin
haben im Desk keine freie Tagesreihe – sie werden als Lücke ausgewiesen, nicht geschätzt.

    python -m tools.desk_monitor
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "desk"

GRUPPEN = [
    ("Indizes", [("GSPC", "S&P 500", "idx"), ("NDX", "Nasdaq-100", "idx"), ("RUT", "Russell 2000", "idx"), ("VIX", "VIX", "idx"),
                 ("GDAXI", "DAX 40", "idx"), ("MDAXI", "MDAX", "idx"), ("STOXX50E", "Euro Stoxx 50", "idx"), ("N225", "Nikkei 225", "idx")]),
    ("Sektoren & Themen (ETF)", [("QDVE.DE", "US-Technologie", "px"), ("QDVG.DE", "US-Gesundheit", "px"), ("QDVF.DE", "US-Energie", "px"),
                                 ("QDVH.DE", "US-Finanzen", "px"), ("VVSM.DE", "Halbleiter", "px"), ("IQQH.DE", "Saubere Energie", "px"),
                                 ("EXV1.DE", "Europa-Banken", "px"), ("EUNL.DE", "MSCI World", "px"), ("IWM", "US-Nebenwerte (IWM)", "px")]),
    ("Zinsen & Kredit", [("DFF", "Fed Funds", "pp"), ("DTB3", "US 3 Monate", "pp"), ("DGS2", "US 2 Jahre", "pp"), ("DGS10", "US 10 Jahre", "pp"),
                         ("T10Y2Y", "Kurve 10J–2J", "pp"), ("BAMLH0A0HYM2", "Hochzins-Aufschlag", "pp"), ("BAMLC0A0CM", "IG-Aufschlag", "pp")]),
    ("Dollar & Rohstoffe", [("DTWEXBGS", "Dollar breit", "macro"), ("DEXUSEU", "USD je EUR", "macro"), ("DCOILWTICO", "Öl WTI", "macro"),
                            (None, "Gold", None), (None, "Bitcoin", None)]),
]


def _series(code: str, art: str) -> pd.Series | None:
    p = {"idx": D / "indizes" / f"{code}.csv", "px": D / "prices" / f"{code}.csv"}.get(art, D / "macro" / f"{code}.csv")
    if not p.exists():
        return None
    d = pd.read_csv(p)
    col = "close" if "close" in d else "value"
    s = pd.to_numeric(d[col], errors="coerce")
    s.index = d["date"].astype(str)
    return s.dropna()


def row(code, name, art) -> dict:
    if code is None:
        return {"name": name, "fehlt": "keine freie Tagesreihe im Desk"}
    s = _series(code, art)
    if s is None or len(s) < 2:
        return {"name": name, "code": code, "fehlt": "keine Daten"}
    last = float(s.iloc[-1])
    out = {"name": name, "code": code, "wert": last, "stand": s.index[-1], "einheit": "Pp." if art == "pp" else "%",
           "quelle": "FRED" if art in ("pp", "macro") else "Yahoo"}
    for k, n in (("d1", 1), ("w1", 5), ("m1", 21)):
        if len(s) > n:
            prev = float(s.iloc[-1 - n])
            out[k] = (last - prev) if art == "pp" else (last / prev - 1 if prev else None)
    return out


def monitor() -> list[dict]:
    return [{"gruppe": g, "zeilen": [row(*x) for x in xs]} for g, xs in GRUPPEN]


def main(argv=None):
    for g in monitor():
        print(f"\n{g['gruppe']}")
        for r in g["zeilen"]:
            if r.get("fehlt"):
                print(f"  {r['name']:<22} – {r['fehlt']}")
                continue
            f = (lambda v: "–" if v is None else (f"{v:+.2f}" if r["einheit"] == "Pp." else f"{v:+.1%}"))
            print(f"  {r['name']:<22} {r['wert']:>10.2f}  1T {f(r.get('d1')):>7}  1W {f(r.get('w1')):>7}  1M {f(r.get('m1')):>7}  ({r['stand']}, {r['quelle']})")


if __name__ == "__main__":
    main()
