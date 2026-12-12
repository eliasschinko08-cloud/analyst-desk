"""Wirtschaftskalender mit Erwartung, Ist und Marktreaktion (Verbesserungsliste 12.12.2026 Punkt 6; nur Information).

Termine: `desk/wirtschaftskalender.csv` (Quelle je Zeile; neue Termine aus bls.gov / federalreserve.gov / bea.gov nachtragen).
- **Ist** aus FRED (frei): CPI = Veränderung zum Vormonat in % (CPIAUCSL, dazu Kern CPILFESL), Arbeitsmarkt = neue Stellen in Tsd.
  (PAYEMS-Differenz) + Arbeitslosenquote (UNRATE), FOMC = effektiver Leitzins (DFF) am Folgetag. Nur Werte, deren Referenzmonat
  zum Termin passt – sonst „noch nicht in FRED“.
- **Erwartung** trägt die Sitzung von Hand mit Quelle ein (Spalten `erwartung`, `erwartung_quelle`); es gibt keine freie Primärquelle
  für Konsensschätzungen – leer heißt „nicht belegt“, nie geschätzt.
- **Marktreaktion**: SPY am Termintag – Schluss zu Vortagesschluss (alle Termine; FOMC 14:00 ET liegt in der Sitzung).

    python -m tools.desk_wirtschaft
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KAL = ROOT / "desk" / "wirtschaftskalender.csv"
MACRO = ROOT / "data" / "desk" / "macro"
PRICES = ROOT / "data" / "desk" / "prices"


def _fred(sid: str, base: Path) -> pd.Series | None:
    p = base / f"{sid}.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p)
    return pd.Series(d["value"].to_numpy(float), index=pd.to_datetime(d["date"])).sort_index()


def _ref_monat(datum: pd.Timestamp) -> pd.Timestamp:
    """Referenzmonat einer Monatsstatistik: Vormonat des Veröffentlichungsdatums (FRED-Datum = Monatserster)."""
    return (datum - pd.offsets.MonthBegin(1)).normalize() if datum.day != 1 else (datum - pd.offsets.MonthBegin(1))


def ist(kennzahl: str, datum: pd.Timestamp, base: Path = MACRO) -> str | None:
    if not isinstance(kennzahl, str) or not kennzahl:
        return None
    s = _fred(kennzahl, base)
    if s is None:
        return None
    if kennzahl == "DFF":
        n = s[s.index > datum]
        return f"Leitzins (effektiv) {n.iloc[0]:.2f} %".replace(".", ",") if len(n) else None
    ref = pd.Timestamp(datum.year, datum.month, 1) - pd.offsets.MonthBegin(1)
    if ref not in s.index or (ref - pd.offsets.MonthBegin(1)) not in s.index:
        return None
    prev = ref - pd.offsets.MonthBegin(1)
    if kennzahl == "CPIAUCSL":
        txt = f"CPI {s[ref] / s[prev] - 1:+.1%} m/m"
        k = _fred("CPILFESL", base)
        if k is not None and ref in k.index and prev in k.index:
            txt += f", Kern {k[ref] / k[prev] - 1:+.1%}"
        return txt.replace(".", ",")
    if kennzahl == "PAYEMS":
        txt = f"{s[ref] - s[prev]:+,.0f} Tsd. Stellen".replace(",", ".")
        u = _fred("UNRATE", base)
        if u is not None and ref in u.index:
            txt += f", Quote {u[ref]:.1f} %".replace(".", ",")
        return txt
    return f"{s[ref]:.2f}"


def reaktion(datum: pd.Timestamp, prices: Path = PRICES) -> float | None:
    p = prices / "SPY.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p)
    d["date"] = pd.to_datetime(d["date"])
    d = d.sort_values("date").reset_index(drop=True)
    i = d.index[d["date"] == datum]
    if not len(i) or i[0] == 0:
        return None
    return float(d["close"][i[0]] / d["close"][i[0] - 1] - 1)


def kalender(kal: Path = KAL, base: Path = MACRO, prices: Path = PRICES, heute: pd.Timestamp | None = None) -> list[dict]:
    heute = (heute or pd.Timestamp.now()).normalize()
    k = pd.read_csv(kal, dtype=str).fillna("")
    out = []
    for r in k.itertuples():
        d = pd.Timestamp(r.datum)
        e = {"datum": r.datum, "zeit_et": r.zeit_et, "ereignis": r.ereignis, "quelle": r.quelle,
             "erwartung": r.erwartung or None, "erwartung_quelle": r.erwartung_quelle or None,
             "vorbei": d < heute, "tage_bis": int((d - heute).days)}
        if d <= heute:
            e["ist"] = ist(r.kennzahl, d, base) or ("noch nicht in FRED" if r.kennzahl else None)
            e["spy_tag"] = reaktion(d, prices)
        out.append(e)
    return out


def markdown(rows: list[dict]) -> list[str]:
    L = ["## Wirtschaftskalender (Erwartung / Ist / SPY am Tag)", "", "| Datum | Zeit (ET) | Ereignis | Erwartung | Ist | SPY am Tag |", "|---|---|---|---|---|---|"]
    for r in rows:
        sp = r.get("spy_tag")
        L.append(f"| {r['datum']} | {r['zeit_et']} | {r['ereignis']} | {r['erwartung'] or '–'} | {r.get('ist') or '–'} | "
                 f"{'–' if sp is None else f'{sp:+.2%}'} |")
    return L


if __name__ == "__main__":
    print(json.dumps(kalender(), indent=1, ensure_ascii=False, default=str))
