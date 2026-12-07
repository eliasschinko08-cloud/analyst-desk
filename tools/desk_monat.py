"""Monatsbericht (07.12.2026): Zahlenteil automatisch, Urteil von Hand.

    python -m tools.desk_monat 2026-12        # → docs/desk/monatsberichte/2026-12.md (Zahlen + leere Urteilsabschnitte)

Die Wochenbericht-Sitzung am ersten Sonntag eines Monats erzeugt den Bericht für den Vormonat, liest ihn und füllt die
mit „TEAM:“ markierten Abschnitte. Zahlen kommen nur aus den Büchern und Kursdateien (Quelle je Tabelle genannt).
Ein Urteil über die Methode gibt es erst nach 40 abgeschlossenen Ideen je Buch (KONZEPT) – davor nur beschreiben.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_eval as E
from tools import desk_paper as PP
from tools import desk_stats as ST

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "desk" / "monatsberichte"
PRICES = ROOT / "data" / "desk" / "prices"
UNI = ROOT / "desk" / "universe.csv"


def _fmt(x, p=True):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else (f"{100 * x:+.1f} %" if p else f"{x:.2f}")


def book_month(name: str, path: Path, monat: str) -> dict:
    if not path.exists() or not path.stat().st_size:
        return {"buch": name, "neu": 0, "geschlossen": 0}
    sig = pd.read_csv(path)
    neu = int(sig["published_utc"].astype(str).str.startswith(monat).sum())
    res, _ = E.run(path, PRICES, universe=UNI)
    cl = res[(res["status"] == "closed") & res["exit"].astype(str).str.startswith(monat)]
    x = cl["net"].astype(float).to_numpy()
    return {"buch": name, "neu": neu, "geschlossen": len(cl), "treffer": float((x > 0).mean()) if len(x) else None,
            "avg": float(x.mean()) if len(x) else None, "spy": float(cl["spy"].astype(float).mean()) if len(cl) else None,
            "summe": float(x.sum()) if len(x) else None, "pf": E.pf(x) if len(x) else None,
            "offen_ende": int((res["status"] != "closed").sum()),
            "abgeschlossen_gesamt": int((res["status"] == "closed").sum())}


def build(monat: str) -> str:
    rows = [book_month(n, p, monat) for n, p in ST.BOOKS.items()]
    pk = PP.simulate_book().get("kennzahlen", {})
    t = ["| Buch | neu | geschlossen | Treffer | Ø netto | Ø S&P 500 | Summe | PF | abgeschlossen gesamt (bis 40) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        t.append(f"| {r['buch']} | {r['neu']} | {r['geschlossen']} | {_fmt(r.get('treffer'))} | {_fmt(r.get('avg'))} | "
                 f"{_fmt(r.get('spy'))} | {_fmt(r.get('summe'))} | {_fmt(r.get('pf'), False)} | {r.get('abgeschlossen_gesamt', 0)} |")
    reg = ""
    if ST.REGIME_LOG.exists():
        g = pd.read_csv(ST.REGIME_LOG)
        g = g[g.iloc[:, 0].astype(str).str.startswith(monat)]
        if len(g) and "ampel" in g:
            reg = ", ".join(f"{k} {v}" for k, v in g["ampel"].value_counts().items()) + f" (an {len(g)} Tagen)"
    spy = E.load_prices(PRICES / "SPY.csv")
    sm = None
    if spy is not None:
        m = spy[spy["date"].astype(str).str.startswith(monat)]
        if len(m) > 1:
            sm = float(m["close"].iloc[-1] / m["open"].iloc[0] - 1)
    hl = ROOT / "data" / "desk" / "laeufe.csv"
    lauf = ""
    if hl.exists():
        l = pd.read_csv(hl)
        l = l[l["start_utc"].astype(str).str.startswith(monat)]
        lauf = f"{len(l)} Läufe protokolliert, {int((l['schritte_fehler'] > 0).sum())} mit Fehlern"
    return f"""# Monatsbericht {monat}

Erstellt {pd.Timestamp.now().strftime("%d.%m.%Y")} mit `python -m tools.desk_monat {monat}`. Zahlen aus desk/signals.csv,
desk/shadow.csv, desk/radar_log.csv, desk/papier.csv und den Tageskursen (Auswertung tools/desk_eval: Kosten eingerechnet,
Ausstieg nach Stop/Ziel/Zeit). Vorwärtstest, kein Handelsrat.

## 1. Zahlen je Buch (Ideen mit Ausstieg im {monat})

{chr(10).join(t)}

Papierdepot (simuliert, Euro): Depotwert {pk.get('depotwert', '–')} € ({_fmt(pk.get('rendite'))}), SPY {_fmt(pk.get('spy_rendite'))},
Wechselkurs-Anteil {pk.get('fx_effekt_eur', 0)} €, größter Rückgang {100 * (pk.get('max_dd') or 0):.1f} %.

## 2. Markt
S&P 500 (SPY, Eröffnung erster bis Schluss letzter Handelstag): {_fmt(sm)}. Quant-Ampel: {reg or "–"}.

## 3. Betrieb
{lauf or "Gesundheitsprotokoll noch leer."} Details: App → Daten → Geplante Läufe.

## 4. TEAM: Was hat funktioniert, was nicht (je abgeschlossene Idee ein Satz, Post-Mortems verlinken)

## 5. TEAM: Lehren und geplante Änderungen
Nur datiert und vorwärts (KONZEPT). Vor 40 abgeschlossenen Ideen je Buch keine Aussage über die Methode.

## 6. TEAM: Ausblick nächster Monat (Termine aus desk/kalender.md, Makro)
"""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("monat", nargs="?", default=(pd.Timestamp.now() - pd.offsets.MonthBegin(1)).strftime("%Y-%m"))
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{a.monat}.md"
    if p.exists():
        print(f"{p} gibt es schon – nicht überschrieben (Urteilsabschnitte könnten gefüllt sein).")
        return
    p.write_text(build(a.monat), encoding="utf-8")
    print(p)


if __name__ == "__main__":
    main()
