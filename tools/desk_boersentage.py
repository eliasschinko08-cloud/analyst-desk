"""Offizielle Börsenkalender (Nutzer 19.12.2026, Punkt 2) über das freie Paket `exchange_calendars`.

Zwei Zwecke:
1. Feiertage: Die Tagesläufe (Frühlauf, Tages-/Abendanalyse, News-Puls, Aufbau) setzen aus, wenn NYSE **oder** Xetra
   geschlossen hat (Nutzer-Entscheidung 19.12.2026: „Feiertage – Ja, aussetzen“; z. B. 24., 25., 26., 31.12., 01.01.).
   Der Wochenbericht läuft normal.
       python -m tools.desk_boersentage --lauf            # „Handelstag“ (Exit 0) oder „aussetzen: …“ (Exit 3)
       python -m tools.desk_boersentage --lauf --datum 2026-12-24
2. Datenqualität: `kalender(markt)` liefert die echten Handelstage einer Börse; `tools/desk_dq.py` prüft damit Lücken und
   Kerzen an Feiertagen (statt des bisherigen Mehrheits-Kalenders).
Keine Netzabfrage – die Kalender sind im Paket enthalten.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

import pandas as pd

# Endung des Kursdatei-Namens → Börsenkalender (ISO-MIC). „US“ = ohne Endung, „DE“ auch für Krypto-ETPs (Xetra).
KALENDER = {
    "US": "XNYS", "DE": "XETR", "PA": "XPAR", "AS": "XAMS", "BR": "XBRU", "MI": "XMIL", "MC": "XMAD", "LS": "XLIS",
    "L": "XLON", "SW": "XSWX", "CO": "XCSE", "ST": "XSTO", "HE": "XHEL", "OL": "XOSL", "VI": "XWBO", "IR": "XDUB",
}
LAUF_BOERSEN = ("XNYS", "XETR")
NAME = {"XNYS": "NYSE", "XETR": "Xetra"}


@lru_cache(maxsize=None)
def _cal(mic: str):
    import exchange_calendars as xc
    return xc.get_calendar(mic)


def kalender(markt: str, start, ende) -> list[date] | None:
    """Handelstage der Börse `markt` (Endung wie in KALENDER) zwischen start und ende (inklusive); None = unbekannt."""
    mic = KALENDER.get(markt)
    if not mic:
        return None
    c = _cal(mic)
    s = max(pd.Timestamp(start), c.first_session)
    e = min(pd.Timestamp(ende), c.last_session)
    if s > e:
        return []
    return [t.date() for t in c.sessions_in_range(s, e)]


def ist_handelstag(mic: str, tag) -> bool:
    return bool(_cal(mic).is_session(pd.Timestamp(tag).strftime("%Y-%m-%d")))


def lauf_pruefen(tag) -> tuple[bool, str]:
    """(läuft, Text). Aussetzen, wenn NYSE oder Xetra an `tag` geschlossen hat (Wochenende eingeschlossen)."""
    zu = [NAME[m] for m in LAUF_BOERSEN if not ist_handelstag(m, tag)]
    if not zu:
        return True, f"Handelstag {pd.Timestamp(tag):%d.%m.%Y} (NYSE und Xetra offen)"
    return False, f"aussetzen: {pd.Timestamp(tag):%d.%m.%Y} geschlossen – {', '.join(zu)} (Nutzer 19.12.2026: Tagesläufe an Feiertagen aus)"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lauf", action="store_true", help="prüfen, ob ein Tageslauf heute laufen soll")
    ap.add_argument("--datum", help="JJJJ-MM-TT (Standard: heute, Berlin)")
    a = ap.parse_args(argv)
    tag = a.datum or datetime.now(ZoneInfo("Europe/Berlin")).date().isoformat()
    ok, text = lauf_pruefen(tag)
    print(text)
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main())
