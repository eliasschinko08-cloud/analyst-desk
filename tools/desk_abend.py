"""Abendanalyse voll oder kurz? (Nutzer-Entscheidung 11.12.2026, gilt ab Abendanalyse 11.12.2026)

    python -m tools.desk_abend           # druckt „voll“ oder „kurz“ mit Gründen

Hintergrund: Am 08./09.12. fielen Läufe wegen des Wochenlimits aus. Die Abendanalyse ist nur an Tagen mit Anlass voll.
Die Regel ist fest und vorab (keine Ermessensfrage der Sitzung); im Zweifel „voll“.

Voll, wenn mindestens eins gilt:
1. ein Universumswert hat heute Zahlen (bestätigter Desk-Kalender oder Alpha-Vantage-Kalender) oder hat heute eine
   8-K/6-K mit Item 2.02 eingereicht;
2. eine offene Desk-Idee hat heute irgendeine 8-K/6-K eingereicht oder steht ≤ 1 ATR vor Stop/Ziel (desk_alarme);
3. SPY hat heute ≥ 2 % in eine Richtung bewegt (großer Nachrichtentag);
4. ein Schritt des Tageslaufs ist mit ✗ gescheitert, oder die Daten sind unvollständig (dann lieber nachsehen).
Sonst kurz: Tageslauf (mit Scout) + Prüfung offener Ideen/Papierdepot/Watchlist-Alarme + kurzer Journal-Abschnitt +
Push. Keine Earnings-Agenten, keine Web-Recherche, keine neuen Desk-Ideen (ohne Zahlen gibt es keinen Abend-Katalysator).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"


def _heute(heute=None) -> pd.Timestamp:
    return (pd.Timestamp(heute) if heute is not None else pd.Timestamp.now(tz="America/New_York").tz_localize(None)).normalize()


def zahlen_heute(heute=None) -> list[str]:
    from tools import desk_quant
    h = _heute(heute).strftime("%Y-%m-%d")
    uni = set(pd.read_csv(ROOT / "desk" / "universe.csv")["ticker"])
    out = [f"{t}: Zahlen heute ({v['quelle']})" for t, v in desk_quant.next_earnings(today=h).items()
           if v["datum"] == h and t in uni and v["quelle"] != "geschätzt (SEC 8-K)"]
    return out


def meldungen_heute(heute=None, path: Path = DATA / "earnings_8k.csv", pm: Path = DATA / "pressemitteilungen.csv") -> list[str]:
    """8-K/6-K mit Item 2.02 heute (Universum) – aus dem Tageslauf; Datum nach US-Ostküstenzeit."""
    if not path.exists():
        return []
    h = _heute(heute)
    ev = pd.read_csv(path)
    t = pd.to_datetime(ev["accepted_utc"], utc=True, format="mixed").dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    ev = ev[(t == h) & ev["form"].isin(["8-K", "6-K"]) & ev["items"].astype(str).str.contains("2.02")]
    return [f"{r.ticker}: {r.form} Item 2.02 heute ({r.url})" for r in ev.drop_duplicates("ticker").itertuples()]


def offene_ideen() -> list[str]:
    """Ticker offener oder wartender Desk-Ideen (desk_eval.run); bei Fehler alle Ideen (lieber voll als zu kurz)."""
    s = pd.read_csv(ROOT / "desk" / "signals.csv")
    try:
        from tools import desk_eval
        r, _ = desk_eval.run(ROOT / "desk" / "signals.csv", DATA / "prices")
        return list(r.loc[r["status"] != "closed", "ticker"])
    except Exception:
        return list(s["ticker"])


def ideen_meldungen(heute=None, path: Path = DATA / "earnings_8k.csv", tickers=None) -> list[str]:
    tickers = set(tickers if tickers is not None else offene_ideen())
    if not path.exists() or not tickers:
        return []
    h = _heute(heute)
    ev = pd.read_csv(path)
    t = pd.to_datetime(ev["accepted_utc"], utc=True, format="mixed").dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    ev = ev[(t == h) & ev["ticker"].isin(tickers)]
    return [f"{r.ticker}: {r.form} heute (offene Idee)" for r in ev.drop_duplicates("ticker").itertuples()]


def spy_bewegung(heute=None, path: Path = DATA / "prices" / "SPY.csv", schwelle: float = 0.02) -> list[str]:
    if not path.exists():
        return ["SPY-Kurse fehlen (Daten unvollständig)"]
    p = pd.read_csv(path).sort_values("date")
    if str(p["date"].iloc[-1]) != _heute(heute).strftime("%Y-%m-%d"):
        return []                      # heutiger Schluss noch nicht da → kein Grund (Tageslauf prüft Aktualität selbst)
    r = p["close"].iloc[-1] / p["close"].iloc[-2] - 1
    return [f"SPY {r:+.1%} heute"] if abs(r) >= schwelle else []


def modus(heute=None, fehler: int = 0) -> dict:
    gruende = []
    for name, f in (("Zahlen", lambda: zahlen_heute(heute) + meldungen_heute(heute)),
                    ("Offene Idee", lambda: ideen_meldungen(heute)),
                    ("Alarm", lambda: [f"{a['ticker']}: {a['text']}" for a in __import__("tools.desk_alarme", fromlist=["x"]).ideen()]),
                    ("Markt", lambda: spy_bewegung(heute))):
        try:
            gruende += [f"{name} – {g}" for g in f()]
        except Exception as e:                       # Prüfung kaputt → lieber voll
            gruende.append(f"{name} – Prüfung nicht möglich ({str(e)[:80]})")
    if fehler:
        gruende.append(f"Tageslauf – {fehler} Schritt(e) mit ✗")
    return {"modus": "voll" if gruende else "kurz", "gruende": gruende}


def text(m: dict) -> str:
    if m["modus"] == "voll":
        return "Abendanalyse: **VOLL** – " + "; ".join(m["gruende"])
    return ("Abendanalyse: **KURZ** (kein Anlass: keine Zahlen im Universum, keine Meldung/kein Alarm offener Ideen, SPY < 2 %) – "
            "nur Daten, offene Ideen/Papierdepot/Alarme, kurzer Journal-Abschnitt, Push. Keine neuen Ideen, keine Earnings-Agenten.")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--heute")
    a = ap.parse_args(argv)
    print(text(modus(a.heute)))


if __name__ == "__main__":
    main()
