"""Scalable-Prüfliste aus der App übernehmen (Nutzer-Entscheidung 19.12.2026: „Prüfliste in der App“).

Der Nutzer prüft in der Scalable-App, ob ein Wert des Markts EUROPA (UK/Schweiz/Skandinavien) handelbar ist, und hakt ihn
in der App ab (Seite Instrumente → „Scalable-Prüfliste“). Die Häkchen liegen im privaten App-Speicher (Dokument
`scalable` der Sammlung data/users/<id>, Form {"e": {"AZN.L": {"s": "ja"|"nein", "am": "JJJJ-MM-TT"}}}).
Dieses Werkzeug liest den db_list-Auszug (dieselbe Datei wie `desk_firmennews --depot`) und trägt die Ergebnisse in
desk/scalable_handelbarkeit.csv ein – genau eine Zeile je Ticker (neueste Prüfung gilt), Quelle „Nutzer-Prüfliste“.

Es ändert keine Regel: „bestätigt“ gibt den Wert für Ideen frei (KONZEPT 13.12.2026 (4)), „nicht handelbar“ sperrt ihn.
Nur Werte des Universums im Markt EUROPA werden übernommen; Einträge anderer Herkunft bleiben unverändert.

    python -m tools.desk_scalable_pruef <db_list.json>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HANDEL = ROOT / "desk" / "scalable_handelbarkeit.csv"
UNI = ROOT / "desk" / "universe.csv"
SPALTEN = ["ticker", "isin", "status", "geprueft_am", "quelle", "handelsplaetze", "notiz"]
QUELLE = "Nutzer-Prüfliste in der App (in der Scalable-App geprüft)"
STATUS = {"ja": "bestätigt", "nein": "nicht handelbar"}


def docs_lesen(p: Path) -> list[dict]:
    raw = p.read_text(encoding="utf-8")
    try:
        j = json.loads(raw)
        docs = j.get("docs", []) if isinstance(j, dict) else j
    except ValueError:
        docs = [json.loads(z) for z in raw.splitlines() if z.strip().startswith("{")]
    return [d for d in docs if isinstance(d, dict)]


def eintraege(docs: list[dict]) -> dict[str, dict]:
    """{ticker: {"s": "ja"/"nein", "am": Datum}} aus dem Dokument `scalable`."""
    for d in docs:
        did = str(d.get("id") or d.get("path") or "").rsplit("/", 1)[-1]
        if did == "scalable":
            e = (d.get("data", d) or {}).get("e") or {}
            return {str(t).upper(): v for t, v in e.items() if isinstance(v, dict) and v.get("s") in STATUS}
    return {}


def uebernehmen(e: dict[str, dict], handel: Path = HANDEL, uni: Path = UNI) -> list[str]:
    """Schreibt die Prüfergebnisse; gibt die geänderten Ticker zurück."""
    u = pd.read_csv(uni, dtype=str).fillna("")
    europa = set(u.loc[u["markt"] == "EUROPA", "ticker"])
    h = pd.read_csv(handel, dtype=str).fillna("") if handel.exists() else pd.DataFrame(columns=SPALTEN)
    geaendert = []
    for t, v in sorted(e.items()):
        if t not in europa:
            continue
        am = str(v.get("am") or "")[:10]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", am):
            continue
        neu = {"ticker": t, "isin": "", "status": STATUS[v["s"]], "geprueft_am": am, "quelle": QUELLE,
               "handelsplaetze": "", "notiz": ""}
        alt = h[h["ticker"] == t]
        if len(alt) and alt.iloc[-1]["status"] == neu["status"] and alt.iloc[-1]["geprueft_am"] >= am:
            continue
        if len(alt):
            neu["isin"] = alt.iloc[-1]["isin"]
            neu["handelsplaetze"] = alt.iloc[-1]["handelsplaetze"]
        h = pd.concat([h[h["ticker"] != t], pd.DataFrame([neu])], ignore_index=True)
        geaendert.append(t)
    if geaendert:
        h[SPALTEN].to_csv(handel, index=False)
    return geaendert


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print(__doc__)
        return 2
    g = uebernehmen(eintraege(docs_lesen(Path(argv[0]))))
    print(f"{len(g)} Scalable-Prüfungen übernommen" + (": " + ", ".join(g) if g else " · unverändert"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
