"""Kurslücken erkennen und gezielt nachladen (Verbesserungsliste 12.12.2026 Punkt 5).

Gedrosselte Abrufe (Yahoo HTTP 429) hinterlassen fehlende Tage – bisher wurden sie still übersprungen. `finden()` vergleicht
jede Kursdatei aktiver Werte mit den Handelstagen ihres Referenzwerts (US → SPY, XETRA → EXS1.DE, EU → EXW1.DE; Krypto-ETP
ohne Referenz, nur „veraltet“) in den letzten `tage` Kalendertagen:
- `fehlend`: Referenz-Handelstage nach dem ersten Tag der Datei, die in der Datei fehlen,
- `veraltet`: letzter Tag der Datei liegt vor dem letzten Referenztag.
`nachladen()` holt genau diese Werte erneut (Yahoo 3 Monate; bestehende Tage werden nie überschrieben, `fetch_prices`)
und meldet, was danach noch fehlt. Feiertage einer Heimatbörse können als Lücke erscheinen → nur Hinweis, kein Fehler.

    python -m tools.desk_luecken            # nur anzeigen
    python -m tools.desk_luecken --laden    # nachladen
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data" / "desk" / "prices"
UNI = ROOT / "desk" / "universe.csv"
REF = {"US": "SPY", "XETRA": "EXS1.DE", "EU": "EXW1.DE", "EUROPA": "EXSA.DE"}


def _dates(p: Path) -> list[str]:
    return sorted(set(pd.read_csv(p, usecols=["date"])["date"].astype(str))) if p.exists() else []


def finden(tage: int = 45, prices: Path = PRICES, uni: Path = UNI, heute: pd.Timestamp | None = None) -> list[dict]:
    heute = (heute or pd.Timestamp.now()).normalize()
    ab = str((heute - pd.Timedelta(days=tage)).date())
    u = pd.read_csv(uni)
    u = u[u["status"] == "aktiv"]
    refs = {m: [d for d in _dates(prices / f"{t}.csv") if d >= ab] for m, t in REF.items()}
    out = []
    for r in u.itertuples():
        p = prices / f"{r.ticker}.csv"
        if not p.exists():
            continue
        ds = _dates(p)
        if not ds:
            continue
        ref = refs.get(r.markt)
        if ref is None:   # Krypto-ETP u. a.: nur Aktualität gegen SPY-Stand (Handelstage der Börse nicht bekannt)
            last_ref = refs["US"][-1] if refs["US"] else None
            if last_ref and ds[-1] < last_ref:
                out.append({"ticker": r.ticker, "markt": r.markt, "fehlend": [], "veraltet": True, "letzter": ds[-1], "referenz": last_ref})
            continue
        if not ref or r.ticker == REF.get(r.markt):
            continue
        have = set(ds)
        miss = [d for d in ref if d >= ds[0] and d not in have and d <= ds[-1]]
        alt = ds[-1] < ref[-1]
        if miss or alt:
            out.append({"ticker": r.ticker, "markt": r.markt, "fehlend": miss, "veraltet": alt, "letzter": ds[-1], "referenz": ref[-1]})
    return out


def nachladen(tage: int = 45, budget_s: float = 300.0, fetch=None, **kw) -> dict:
    """Werte mit Lücken erneut abrufen (höchstens `budget_s`); gibt vorher/nachher zurück."""
    vor = finden(tage, **kw)
    if not vor:
        return {"luecken_vorher": 0, "luecken_nachher": 0}
    if fetch is None:
        from tools import desk_sources
        fetch = lambda tk: desk_sources.fetch_prices(tickers=tk, rng="3mo", budget_s=budget_s, runde2_wait=30)
    stat = fetch([x["ticker"] for x in vor])
    nach = finden(tage, **kw)
    return {"luecken_vorher": len(vor), "luecken_nachher": len(nach), "abruf": stat,
            "offen": [f"{x['ticker']}: {len(x['fehlend'])} fehlend{', veraltet bis ' + x['letzter'] if x['veraltet'] else ''}" for x in nach][:15]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--laden", action="store_true")
    a = ap.parse_args()
    print(json.dumps(nachladen() if a.laden else finden(), indent=1, ensure_ascii=False, default=str))
