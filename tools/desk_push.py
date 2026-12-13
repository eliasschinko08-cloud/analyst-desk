"""Handy-Meldung für neue Desk-Ideen (Nutzer 13.12.2026: „er soll mir nur die ideen aufs handy schicken, zum beispiel
aktie xy long short“). Nur veröffentlichte Desk-Ideen aus desk/signals.csv – keine Marktberichte, keine Schatteneinträge
(Short-Proben laufen nach KONZEPT-Nachtrag 13.12. (3) nur im Schattenbuch). Bereits gemeldete IDs stehen in
data/desk/push_gemeldet.csv, damit nichts doppelt kommt.

    python -m tools.desk_push              # Meldetexte neuer Ideen drucken (eine Zeile je Idee, leer = nichts Neues)
    python -m tools.desk_push --markieren  # dieselben IDs als gemeldet eintragen (erst NACH dem Senden)
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SIGNALS = ROOT / "desk" / "signals.csv"
GEMELDET = ROOT / "data" / "desk" / "push_gemeldet.csv"


def _gemeldet(path: Path = GEMELDET) -> set[str]:
    return set(pd.read_csv(path)["id"]) if path.exists() else set()


def text(r: dict) -> str:
    sh = str(r.get("direction", "")).lower() == "short"
    st, zi = float(r["stop_pct"]), float(r["target_pct"])
    t = (f"Neue Desk-Idee: {r['ticker']} {'SHORT' if sh else 'LONG'} ({r.get('name', '')}) · Stop {'+' if sh else '−'}{st * 100:.0f} % · "
         f"Ziel {'−' if sh else '+'}{zi * 100:.0f} % · max. {int(r['max_days'])} Tage")
    if sh:
        t += " · Umsetzung nur per Turbo Short, Hebel ≤ 10"
    return (t + f" · {r['id']} – nur Vorwärtstest, Details in der App")[:200]


def neue(signals: Path = SIGNALS, gemeldet: Path = GEMELDET) -> list[dict]:
    s = pd.read_csv(signals)
    s = s[s["direction"].str.lower().isin(["long", "short"])]
    g = _gemeldet(gemeldet)
    return [r for r in s.to_dict("records") if r["id"] not in g]


def markieren(ids: list[str], gemeldet: Path = GEMELDET) -> None:
    gemeldet.parent.mkdir(parents=True, exist_ok=True)
    neu = pd.DataFrame({"id": ids, "gemeldet_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")})
    neu.to_csv(gemeldet, mode="a", header=not gemeldet.exists(), index=False)


def main(argv=None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    rows = neue()
    if "--markieren" in argv:
        markieren([r["id"] for r in rows])
        print(f"{len(rows)} markiert")
        return
    for r in rows:
        print(text(r))


if __name__ == "__main__":
    main()
