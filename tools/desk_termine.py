"""Exakte Termine der Quartalszahlen (07.12.2026) – aus dem Alpha-Vantage-Ergebniskalender statt geschätzt.

    python -m tools.desk_termine plan            # welche Werte eine Sitzung abfragen sollte (höchstens 6)
    python -m tools.desk_termine ingest <datei>  # Antwort von EARNINGS_CALENDAR (CSV-Text) einspielen
    python -m tools.desk_termine zeigen          # Termine der Universumswerte

Quelle: Alpha Vantage EARNINGS_CALENDAR (Gratis-Kontingent, je Abfrage ein Wert, symbol=…, horizon=3month).
Die Abfrage läuft über das Alpha-Vantage-Werkzeug der Sitzung; dieses Modul plant und speichert nur. Weil das Kontingent
klein ist (25/Tag), fragt der Desk nur Werte ab, deren geschätzter Termin in den nächsten 35 Tagen liegt und für die noch
kein exakter Termin vorliegt (bzw. der vorliegende älter als 14 Tage ist).
Ein Versuch mit dem Nasdaq-Kalender (07.12.) wurde verworfen: Die Seite blockiert automatische Abrufe.
Reihenfolge im Desk (tools/desk_quant.next_earnings): desk/kalender.md (von Hand bestätigt) > Alpha Vantage > Schätzung.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "termine.csv"
ZEIT = {"pre-market": "vor Börse", "post-market": "nach Börse"}
COLS = ["ticker", "datum", "zeit", "quartal_ende", "eps_konsens", "abgerufen_utc", "quelle"]


def parse_av(csv_text: str, now: str | None = None) -> pd.DataFrame:
    now = now or pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    d = pd.read_csv(io.StringIO(csv_text.strip()))
    if "symbol" not in d.columns or d.empty:
        return pd.DataFrame(columns=COLS)
    return pd.DataFrame({"ticker": d["symbol"].str.upper(), "datum": d["reportDate"], "quartal_ende": d["fiscalDateEnding"],
                         "zeit": d.get("timeOfTheDay", pd.Series([""] * len(d))).map(lambda x: ZEIT.get(x, "unbekannt")),
                         "eps_konsens": pd.to_numeric(d.get("estimate"), errors="coerce"),
                         "abgerufen_utc": now, "quelle": "Alpha Vantage"})[COLS]


def ingest(csv_text: str, out: Path = OUT) -> dict:
    new = parse_av(csv_text)
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=COLS)
    # künftige Termine eines abgefragten Werts ersetzen (Termine verschieben sich), vergangene behalten
    heute = pd.Timestamp.now("UTC").strftime("%Y-%m-%d")
    old = old[~(old["ticker"].isin(new["ticker"]) & (old["datum"] >= heute))]
    allr = pd.concat([old, new]).drop_duplicates(["ticker", "datum"], keep="last").sort_values(["datum", "ticker"])
    out.parent.mkdir(parents=True, exist_ok=True)
    allr.to_csv(out, index=False)
    return {"eingespielt": len(new), "werte": sorted(new["ticker"].unique().tolist())}


def upcoming(path: Path = OUT, today=None) -> dict:
    """Je Ticker der nächste Termin ab heute: {ticker: {datum, zeit, eps_konsens, abgerufen_utc}}."""
    if not path.exists():
        return {}
    d = pd.read_csv(path)
    today = (pd.Timestamp(today) if today is not None else pd.Timestamp.now()).strftime("%Y-%m-%d")
    d = d[d["datum"] >= today].sort_values("datum").drop_duplicates("ticker")
    return {r["ticker"]: {k: (None if pd.isna(r[k]) else r[k]) for k in ("datum", "zeit", "eps_konsens", "abgerufen_utc")}
            for r in d.to_dict("records")}


def plan(n: int = 6, today=None) -> list[tuple[str, str]]:
    """Werte, deren Termin abgefragt werden sollte: geschätzt in ≤ 35 Tagen und kein frischer exakter Termin."""
    from tools import desk_quant as Q
    td = pd.Timestamp(today) if today is not None else pd.Timestamp.now()
    have = upcoming(today=td)
    uni = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
    us = set(uni.loc[(uni["markt"] == "US") & (uni["status"] == "aktiv"), "ticker"])
    kal = Q.earnings_dates()
    todo = []
    for t, d in sorted(Q.next_earnings_estimate(today=td).items(), key=lambda x: x[1]):
        if t not in us or t in kal or pd.Timestamp(d) > td + pd.Timedelta(days=35):
            continue
        h = have.get(t)
        if h and pd.Timestamp(h["abgerufen_utc"]).tz_localize(None) > td - pd.Timedelta(days=14):
            continue
        todo.append((t, f"geschätzt ≈ {d}"))
    return todo[:n]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("befehl", choices=["plan", "ingest", "zeigen"])
    ap.add_argument("datei", nargs="?")
    a = ap.parse_args(argv)
    if a.befehl == "plan":
        for t, why in plan():
            print(f"- {t}: {why} → EARNINGS_CALENDAR symbol={t} horizon=3month")
    elif a.befehl == "ingest":
        print(ingest(Path(a.datei).read_text(encoding="utf-8")))
    else:
        for t, v in sorted(upcoming().items(), key=lambda x: x[1]["datum"]):
            print(f"{v['datum']} {v['zeit']:>10}  {t:6} EPS-Konsens {v['eps_konsens']}")


if __name__ == "__main__":
    main()
