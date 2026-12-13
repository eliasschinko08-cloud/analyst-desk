"""Knock-out-Hebel für Short-Ideen (KONZEPT-Nachtrag 13.12.2026 (2)).

Nur Rechenhilfe für die manuelle Übergabe – löst nichts aus, ruft nichts ab.
Regel: Abstand Einstieg → Knock-out-Schwelle ≥ 1,5 × Abstand Einstieg → Stop, Hebel höchstens 10.
Näherung: Hebel ≈ Einstieg / Abstand zur Schwelle (Bezugsverhältnis und Aufgeld vernachlässigt).
"""
from __future__ import annotations

import argparse

MAX_HEBEL = 10.0
PUFFER = 1.5


def ko_short(einstieg: float, stop: float, max_hebel: float = MAX_HEBEL, puffer: float = PUFFER) -> dict:
    if einstieg <= 0 or stop <= einstieg:
        raise ValueError("Short: Stop muss über dem Einstieg liegen")
    abstand_stop = stop - einstieg
    min_ko_abstand = puffer * abstand_stop
    hebel = min(max_hebel, einstieg / min_ko_abstand)
    ko = einstieg + einstieg / hebel
    return {"hebel": round(hebel, 1), "ko_schwelle": round(ko, 2),
            "ko_abstand_pct": round(100 * (ko - einstieg) / einstieg, 1),
            "stop_abstand_pct": round(100 * abstand_stop / einstieg, 1)}


def text(einstieg: float, stop: float) -> str:
    k = ko_short(einstieg, stop)
    return (f"Umsetzung (manuell): Turbo Short, Hebel ≈ {k['hebel']}, Knock-out-Schwelle ≥ {k['ko_schwelle']} "
            f"(+{k['ko_abstand_pct']} %, Stop +{k['stop_abstand_pct']} %). Kurslücke über die Schwelle = Totalverlust des Einsatzes.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("einstieg", type=float)
    ap.add_argument("stop", type=float)
    a = ap.parse_args()
    print(text(a.einstieg, a.stop))


if __name__ == "__main__":
    main()
