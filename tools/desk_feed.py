"""Meldungs-Feed mit Herkunft: Quelle, Veröffentlichungszeit, erster Abruf durch den Desk, neu/bekannt (07.12.2026).

Gegen Look-ahead: Für jede Meldung wird festgehalten, wann der Desk sie zum ersten Mal gesehen hat
(data/desk/feed_gesehen.csv, nur anhängen). Was beim Start dieses Protokolls schon im Bestand war, trägt den Vermerk
„bestand“ – der genaue Abrufzeitpunkt davor wurde nicht protokolliert, das wird nicht nachträglich erfunden.

Quellen: SEC EDGAR 8-K (Item 2.02 Ergebnisse) mit Annahmezeit der SEC, SEC Form 4 (Insider-Käufe/-Verkäufe) mit
Einreichungsdatum, FRED (Beobachtungsdatum; der Veröffentlichungstermin der Reihe wird nicht gespeichert).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
SEEN = DATA / "feed_gesehen.csv"

# Typische Verzögerung je Quelle (öffentliche Angaben der Anbieter / eigener Abrufrhythmus des Desks)
VERZOEGERUNG = {
    "Kurse (Yahoo Finance)": "Tagesschluss; Abruf im Tageslauf (Mo–Fr 13:39 und 22:41 Berlin) – keine Echtzeit",
    "SEC 8-K": "SEC-Annahmezeit; Abruf im Tageslauf",
    "SEC Form 4": "Einreichung bis 2 Werktage nach dem Geschäft (SEC-Regel); Abruf im Tageslauf",
    "FRED": "je Reihe 1 Tag bis 1 Monat hinter dem Beobachtungsdatum (Veröffentlichungsrhythmus der Quelle)",
    "Indizes (Yahoo Finance)": "Tagesschluss, nur Indikator",
}


def _items(days: int = 30, today: pd.Timestamp | None = None) -> list[dict]:
    today = today or pd.Timestamp.now(tz="UTC")
    lo = today - pd.Timedelta(days=days)
    out = []
    p = DATA / "earnings_8k.csv"
    if p.exists():
        x = pd.read_csv(p)
        x["t"] = pd.to_datetime(x["accepted_utc"], utc=True, errors="coerce")
        for r in x[x["t"] >= lo].to_dict("records"):
            out.append({"key": f"8K|{r['url']}", "art": "Ergebnismeldung (8-K 2.02)", "ticker": r["ticker"],
                        "veroeffentlicht": r["accepted_utc"], "quelle": "SEC 8-K", "url": r["url"], "text": f"Items {r['items']}"})
    p = DATA / "insider" / "form4.csv"
    if p.exists():
        x = pd.read_csv(p)
        x = x[x["code"].isin(["P", "S"])]
        x["t"] = pd.to_datetime(x["filed"], utc=True, errors="coerce")
        x = x[x["t"] >= lo]
        g = (x.groupby(["url", "ticker", "code", "insider", "filed"], as_index=False)
             .agg(value=("value_usd", "sum"), role=("role", "first"), plan=("plan_10b5_1", "max")))
        for r in g.to_dict("records"):
            art = "Insider-Kauf" if r["code"] == "P" else "Insider-Verkauf"
            out.append({"key": f"F4|{r['url']}|{r['code']}|{r['insider']}", "art": art, "ticker": r["ticker"],
                        "veroeffentlicht": r["filed"], "quelle": "SEC Form 4", "url": r["url"],
                        "text": f"{r['insider']} ({r['role']}) {r['value']:,.0f} $".replace(",", ".")
                        + (" · Plan 10b5-1" if r["plan"] else "")})
    md = DATA / "macro"
    if md.exists():
        for f in sorted(md.glob("*.csv")):
            d = pd.read_csv(f).dropna()
            d = d[pd.to_numeric(d.iloc[:, 1], errors="coerce").notna()]
            if not len(d):
                continue
            obs = str(d.iloc[-1, 0])[:10]
            out.append({"key": f"FRED|{f.stem}|{obs}", "art": "Makrodaten", "ticker": None, "veroeffentlicht": obs,
                        "quelle": "FRED", "url": f"https://fred.stlouisfed.org/series/{f.stem}",
                        "text": f"{f.stem} = {float(d.iloc[-1, 1]):g} (Beobachtung {obs})"})
    return out


def feed(days: int = 30, seen: Path = SEEN, now: pd.Timestamp | None = None, record: bool = True) -> list[dict]:
    """Meldungen der letzten `days` Tage mit erstmals_gesehen; „neu“ = vom Desk in den letzten 24 Stunden zuerst gesehen."""
    now = now or pd.Timestamp.now(tz="UTC")
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    items = _items(days, now)
    old = pd.read_csv(seen, dtype=str) if seen.exists() else pd.DataFrame(columns=["key", "erstmals_gesehen"])
    known = dict(zip(old["key"], old["erstmals_gesehen"]))
    first_run = not len(old)
    new_rows = []
    for it in items:
        k = it["key"]
        if k not in known:
            known[k] = "bestand" if first_run else stamp
            new_rows.append({"key": k, "erstmals_gesehen": known[k]})
        it["erstmals_gesehen"] = known[k]
        it["neu"] = known[k] != "bestand" and now - pd.Timestamp(known[k]) < pd.Timedelta(hours=24)
    if record and new_rows:
        pd.DataFrame(new_rows).to_csv(seen, mode="a", header=not seen.exists(), index=False)
    items.sort(key=lambda r: str(r["veroeffentlicht"]), reverse=True)
    return items
