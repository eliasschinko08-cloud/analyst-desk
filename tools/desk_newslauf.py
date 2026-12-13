"""Schneller News-Lauf (Nutzer 13.12.2026: „die news müssen live sein“).

Holt nur Nachrichten neu und baut data.json: allgemeine Marktnachrichten (Finnhub), Firmen-News aller US-Werte (Finnhub)
und reihum Europa-Werte (GDELT). Dauer meist 2–5 Minuten. Keine Analyse, keine Änderung an signals/forecasts/shadow.

    python -m tools.desk_newslauf            # holen + data.json bauen
    python -m tools.desk_newslauf --zuruecksetzen   # danach Arbeitskopie wieder auf den Git-Stand (für fremde Arbeitsordner)
"""
from __future__ import annotations

import subprocess
import sys
import time

PFADE = ["app/desk/data.json", "data/desk/finnhub"]


def lauf(us_budget: float = 150, eu_budget: float = 90) -> dict:
    t0, out = time.time(), {}
    from tools import desk_finnhub as FH, desk_firmennews as FN, desk_kontingent as K
    with K.zweck("news"):
        _hole(FH, FN, out, us_budget, eu_budget)
    from tools import desk_app
    desk_app.main()
    out["sekunden"] = round(time.time() - t0)
    return out


def _hole(FH, FN, out: dict, us_budget: float, eu_budget: float) -> None:
    try:
        out["markt"] = FH.allgemein()
    except Exception as e:                                       # eine Quelle darf ausfallen
        out["markt"] = f"Fehler: {str(e)[:120]}"
    try:
        out["firmen"] = FN.laden(us_budget=us_budget, eu_budget=eu_budget)
    except Exception as e:
        out["firmen"] = f"Fehler: {str(e)[:120]}"


def main(argv=None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    print(lauf())
    if "--zuruecksetzen" in argv:
        subprocess.run(["git", "checkout", "--", *PFADE], check=False)
        subprocess.run(["git", "clean", "-fq", "--", "data/desk/finnhub"], check=False)


if __name__ == "__main__":
    main()
