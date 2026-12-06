"""Tägliche Daten-Schnappschüsse (06.12.2026) – Grundlage für spätere Auswertungen ohne Rückschau-Fehler.

    python -m tools.desk_snapshot

Schreibt einmal je Tag `data/desk/snapshots/JJJJ-MM-TT.csv`: je Ticker des Universums, was der Desk **an diesem Tag**
wusste – Radar-Merkmale (falls Kurse vorliegen), Quartalszahlen inkl. SUE und Aktienzahl-Änderung, Insider-Lage 90 Tage.
Vorhandene Tagesdateien werden nie überschrieben. Später lässt sich so prüfen, welche Merkmale tatsächlich vorhersagen
(z. B. „SUE > 2 und Insider-Kauf“), ohne dass nachträglich korrigierte Daten das Ergebnis schönen.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from tools import desk_quant as Q

ROOT = Path(__file__).resolve().parents[1]
SNAP = ROOT / "data" / "desk" / "snapshots"
FUND_COLS = ["quartal_ende", "umsatz_yoy", "op_marge", "netto_marge", "eps_verwaessert_q", "sue", "aktien_yoy"]
RADAR_COLS = ["score", "sperre", "schluss", "r_1m", "r_3m", "r_12m", "abst_hoch", "ueber_sma200", "atr_pct", "rsi14",
              "rs_3m", "sektor_rs", "vorschlag_p_basis", "vorschlag_breakeven_p"]


def build(today: str | None = None) -> pd.DataFrame:
    today = today or pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")
    uni = pd.read_csv(ROOT / "desk" / "universe.csv")
    d = uni[["ticker", "name", "sector", "markt"]].copy()
    fp = ROOT / "data" / "desk" / "fundamentals.csv"
    if fp.exists():
        f = pd.read_csv(fp)
        d = d.merge(f[["ticker"] + [c for c in FUND_COLS if c in f]], on="ticker", how="left")
    try:
        ins = Q.insider_summary()
        d = d.merge(ins[["ticker", "kaeufe", "kaeufer", "kauf_usd", "verkauf_usd", "cluster", "ceo_cfo_kauf",
                         "opportunistisch"]].add_prefix("ins_").rename(columns={"ins_ticker": "ticker"}), on="ticker", how="left")
    except Exception:
        pass
    try:
        r = Q.radar()
        if len(r):
            d = d.merge(r[["ticker"] + [c for c in RADAR_COLS if c in r]], on="ticker", how="left")
    except Exception:
        pass
    d.insert(0, "datum", today)
    return d


def write(today: str | None = None, base: Path = SNAP) -> str:
    today = today or pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")
    p = base / f"{today}.csv"
    if p.exists():
        return "schon vorhanden"
    base.mkdir(parents=True, exist_ok=True)
    d = build(today)
    d.to_csv(p, index=False)
    return f"{p.relative_to(ROOT)} ({len(d)} Ticker, {d.shape[1]} Spalten)"


def history(base: Path = SNAP) -> pd.DataFrame:
    fs = sorted(base.glob("*.csv"))
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()


if __name__ == "__main__":
    print(write())
