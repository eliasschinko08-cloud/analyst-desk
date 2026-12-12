"""FOMC-/CPI-Folgetag-Messung (Vorschlag Wochenbericht 06.12.2026, Nutzer-Zustimmung 12.12.2026; nur Messung, keine Regel).

Für jede US-Idee und jeden US-Schatteneintrag, deren tatsächlicher Einstiegstag ein FOMC-Entscheid- oder CPI-Tag ist
(`desk/makro_termine.csv`, Quellen je Zeile), rechnet `messung()` dieselbe Idee zusätzlich mit Einstieg zur Eröffnung des
**nächsten** Handelstags (gleicher Stop, gleiches Ziel, gleiche Haltedauer, gleiche Kosten). Nach 40 Fällen wird
entschieden (QUESTIONS 06.12./12.12.) – bis dahin ändert sich an Einstieg und Annahme-Regel nichts.

    python -m tools.desk_makrotage
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_eval as E

ROOT = Path(__file__).resolve().parents[1]
TERMINE = ROOT / "desk" / "makro_termine.csv"
PRICES = ROOT / "data" / "desk" / "prices"
BUECHER = {"Idee": ROOT / "desk" / "signals.csv", "Schatten": ROOT / "desk" / "shadow.csv"}


def termine(path: Path = TERMINE) -> dict:
    t = pd.read_csv(path)
    t = t[t["art"].isin(["FOMC", "CPI"])]          # nur die beiden vorab genannten Termine (Wochenbericht 06.12.)
    return {pd.Timestamp(d).date(): a for d, a in zip(t["datum"], t["art"])}


def messung(buecher: dict = BUECHER, prices: Path = PRICES, termine_path: Path = TERMINE, universe: Path | None = ROOT / "desk" / "universe.csv") -> dict:
    tm = termine(termine_path)
    mk = E.market_map(universe) if universe else {}
    faelle = []
    for buch, p in buecher.items():
        if not p.exists():
            continue
        for _, s in pd.read_csv(p).iterrows():
            if mk.get(s["ticker"], "US") != "US":
                continue
            px = E.load_prices(prices / f"{s['ticker']}.csv")
            if px is None:
                continue
            idx = int(np.searchsorted(px["date"].to_numpy(), E.entry_day(s["published_utc"], "US")))
            if idx >= len(px) or px["date"][idx] not in tm:
                continue
            f = {"buch": buch, "id": s["id"], "ticker": s["ticker"], "einstieg": str(px["date"][idx]), "termin": tm[px["date"][idx]]}
            a = E.simulate(px, idx, float(s["stop_pct"]), float(s["target_pct"]), int(s["max_days"]))
            b = E.simulate(px, idx + 1, float(s["stop_pct"]), float(s["target_pct"]), int(s["max_days"])) if idx + 1 < len(px) else None
            f["netto_termintag"] = None if a is None else round(a[2] - E.COST, 4)
            f["netto_folgetag"] = None if b is None else round(b[2] - E.COST, 4)
            f["status"] = "abgeschlossen" if a is not None and b is not None else "laufend"
            faelle.append(f)
    fertig = [f for f in faelle if f["status"] == "abgeschlossen"]
    out = {"faelle": len(faelle), "abgeschlossen": len(fertig), "urteil_ab": 40, "liste": faelle}
    if fertig:
        d = np.array([f["netto_folgetag"] - f["netto_termintag"] for f in fertig])
        out.update(avg_vorteil_folgetag=float(d.mean()), folgetag_besser=float((d > 0).mean()))
    return out


def markdown(m: dict) -> list[str]:
    L = ["## FOMC-/CPI-Folgetag-Messung (nur Messung, Urteil nach 40 Fällen)", ""]
    L.append(f"Fälle: {m['faelle']} (abgeschlossen {m['abgeschlossen']})"
             + (f" · Ø Vorteil Folgetag {m['avg_vorteil_folgetag']:+.2%} · Folgetag besser in {m['folgetag_besser']:.0%}" if m.get("abgeschlossen") else ""))
    for f in m["liste"]:
        L.append(f"- {f['buch']} {f['id']} {f['ticker']}: Einstieg {f['einstieg']} ({f['termin']}) · Termintag "
                 f"{'–' if f['netto_termintag'] is None else f'{f['netto_termintag']:+.2%}'} · Folgetag "
                 f"{'–' if f['netto_folgetag'] is None else f'{f['netto_folgetag']:+.2%}'} · {f['status']}")
    return L


if __name__ == "__main__":
    print(json.dumps(messung(), indent=1, default=str))
