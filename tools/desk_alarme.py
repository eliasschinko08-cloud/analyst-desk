"""Alarme (seit 10.12.2026, Verbesserungsliste 10.12. Punkt 6) – nur Hinweise, nie Orders.

1. Watchlist-Kursbedingungen aus `desk/watchlist_alarme.csv` (ticker, typ, wert, text, bis) gegen den letzten Schlusskurs:
   `schluss_ueber` / `schluss_unter` (Wert in Kurswährung) und `ueber_sma50` / `unter_sma50`. Die Bedingungen werden beim
   Eintrag in die Watchlist von der Sitzung mechanisch übersetzt; die Watchlist-Zeile bleibt die maßgebliche Fassung.
2. Offene Desk-Ideen: Stop oder Ziel im letzten Tageskerzen-Bereich erreicht, oder Abstand ≤ 1 ATR.
Ergebnis erscheint in der App unter „Neu seit gestern“ (Art „Alarm“), im Tageslauf und in der Push-Nachricht der Läufe.

    python -m tools.desk_alarme
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from tools import desk_eval as E
from tools import desk_quant as Q

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data" / "desk" / "prices"
REGELN = ROOT / "desk" / "watchlist_alarme.csv"


def watchlist(regeln: Path = REGELN, prices: Path = PRICES, today=None) -> list[dict]:
    if not regeln.exists():
        return []
    today = pd.Timestamp(today) if today is not None else pd.Timestamp.now()
    out = []
    for r in pd.read_csv(regeln).to_dict("records"):
        if pd.notna(r.get("bis")) and pd.Timestamp(r["bis"]) < today.normalize():
            continue
        px = E.load_prices(prices / f"{r['ticker']}.csv")
        if px is None:                       # Scout-Werte außerhalb des Universums (11.12.2026)
            px = E.load_prices(ROOT / "data" / "desk" / "scout" / "kurse" / f"{r['ticker']}.csv")
        if px is None or len(px) < 50:
            continue
        c = float(px["close"].iloc[-1])
        sma50 = float(px["close"].tail(50).mean())
        typ, w = r["typ"], r.get("wert")
        hit = {"schluss_ueber": lambda: c > float(w), "schluss_unter": lambda: c < float(w),
               "ueber_sma50": lambda: c > sma50, "unter_sma50": lambda: c < sma50}.get(typ, lambda: False)()
        if hit:
            ref = f"{float(w):.2f}" if pd.notna(w) else f"50T {sma50:.2f}"
            out.append({"art": "Alarm", "ticker": r["ticker"], "zeit": str(px["date"].iloc[-1]), "url": "#watchlist",
                        "text": f"{r['text']} – erfüllt: Schluss {c:.2f} gegen {ref}"})
    return out


def ideen(signals: Path = ROOT / "desk" / "signals.csv", prices: Path = PRICES) -> list[dict]:
    if not signals.exists():
        return []
    sig = pd.read_csv(signals)
    spy = E.load_prices(prices / "SPY.csv")
    out = []
    for _, r in sig.iterrows():
        px = E.load_prices(prices / f"{r['ticker']}.csv")
        if px is None or len(px) < 20:
            continue
        o = E.evaluate_signal(r, px, spy)
        if o.status != "open" or o.entry_date is None:
            continue
        ent = px.loc[px["date"] == o.entry_date, "open"]
        if not len(ent):
            continue
        e = float(ent.iloc[0])
        a = float(Q.atr(px.reset_index(drop=True)).iloc[-1])
        last = px.iloc[-1]
        stop, ziel, c = e * (1 - r["stop_pct"]), e * (1 + r["target_pct"]), float(last["close"])
        if c - stop <= a:
            out.append({"art": "Alarm", "ticker": r["ticker"], "zeit": str(last["date"]), "url": f"#wert/{r['ticker']}",
                        "text": f"Idee {r['id']}: Schluss {c:.2f} nur {(c - stop) / a:.1f} ATR über dem Stop {stop:.2f}"})
        if ziel - c <= a:
            out.append({"art": "Alarm", "ticker": r["ticker"], "zeit": str(last["date"]), "url": f"#wert/{r['ticker']}",
                        "text": f"Idee {r['id']}: Schluss {c:.2f} nur {(ziel - c) / a:.1f} ATR unter dem Ziel {ziel:.2f}"})
    return out


def alle() -> list[dict]:
    return watchlist() + ideen()


def main(argv=None):
    a = alle()
    if not a:
        print("Keine Alarme.")
    for x in a:
        print(f"- {x['ticker']}: {x['text']} ({x['zeit']})")


if __name__ == "__main__":
    main()
