"""Kontingent-Buch (Nutzer 13.12.2026: „selbst organisieren, dass das Kontingent für News und Marktanalyse ausreicht“).

Zählt jeden Abruf je Quelle und Zweck („news“ oder „analyse“) pro Tag (Berlin) und gibt Abrufe nur frei, solange die Grenze hält.
Die Marktanalyse hat Vorrang: Für sie bleibt je Quelle eine Reserve, die News-Läufe nicht anrühren dürfen.

Grenzen (Quelle der Zahl in `herkunft`; „eigene Vorsicht“ = vom Desk gesetzt, weil der Anbieter keine Tagesgrenze nennt):
- Finnhub: 60 Abrufe je Minute (Anbieter, freier Plan). Tagesdeckel 4000 als eigene Vorsicht, davon 1500 Reserve für Analyse.
- GDELT DOC: höchstens 1 Abfrage je 5 s (Anbieter-Hinweis in der 429-Antwort). Nach Drosselung 60 min Pause für alle Läufe.
- Yahoo Chart: keine offizielle Grenze (inoffizielle Schnittstelle) → eigene Vorsicht 1500/Tag, 500 Reserve.
- Alpha Vantage: 25 Abrufe/Tag (Anbieter, freier Schlüssel), 20 Reserve für Analyse; News dürfen es nicht nutzen.

    with zweck("news"): ...          # Abrufe in diesem Block zählen als News
    darf("finnhub") / buche("finnhub") / sperre("gdelt", 60) / bericht()
"""
from __future__ import annotations

import contextlib
import json
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "data" / "desk" / "kontingent"
BERLIN = ZoneInfo("Europe/Berlin")

GRENZEN = {
    "finnhub": {"tag": 4000, "reserve_analyse": 1500, "je_minute": 60, "herkunft": "Finnhub freier Plan 60/min; Tagesdeckel eigene Vorsicht"},
    "gdelt": {"tag": 600, "reserve_analyse": 100, "abstand_s": 5, "herkunft": "GDELT: 1 Abfrage je 5 s; Tagesdeckel eigene Vorsicht"},
    "yahoo": {"tag": 1500, "reserve_analyse": 500, "herkunft": "inoffiziell, keine Grenze genannt; eigene Vorsicht"},
    "alphavantage": {"tag": 25, "reserve_analyse": 20, "herkunft": "Alpha Vantage freier Schlüssel 25/Tag"},
}

_ZWECK = ["analyse"]


@contextlib.contextmanager
def zweck(name: str):
    _ZWECK.append(name)
    try:
        yield
    finally:
        _ZWECK.pop()


def _heute() -> str:
    return datetime.now(BERLIN).strftime("%Y-%m-%d")


def _pfad(tag: str | None = None) -> Path:
    return DIR / f"{tag or _heute()}.json"


def _lesen(tag: str | None = None) -> dict:
    p = _pfad(tag)
    try:
        return json.loads(p.read_text())
    except Exception:
        return {"abrufe": {}, "sperren": {}}


def _schreiben(d: dict) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    _pfad().write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True))


def stand(quelle: str) -> dict:
    a = _lesen()["abrufe"].get(quelle, {})
    return {"news": int(a.get("news", 0)), "analyse": int(a.get("analyse", 0))}


def darf(quelle: str, n: int = 1, wofuer: str | None = None) -> bool:
    """Freigabe nach Tagesgrenze, Reserve und Sperre. Unbekannte Quellen sind frei."""
    g = GRENZEN.get(quelle)
    if not g:
        return True
    d = _lesen()
    bis = d["sperren"].get(quelle)
    if bis and time.time() < bis:
        return False
    s = stand(quelle)
    summe = s["news"] + s["analyse"] + n
    if (wofuer or _ZWECK[-1]) == "news":
        return summe <= g["tag"] - g["reserve_analyse"]
    return summe <= g["tag"]


def buche(quelle: str, n: int = 1, wofuer: str | None = None) -> None:
    d = _lesen()
    a = d["abrufe"].setdefault(quelle, {})
    w = wofuer or _ZWECK[-1]
    a[w] = int(a.get(w, 0)) + n
    _schreiben(d)


def sperre(quelle: str, minuten: float = 60) -> None:
    """Nach Drosselung durch den Anbieter: Quelle für alle Läufe pausieren (statt weiter anzuklopfen)."""
    d = _lesen()
    d["sperren"][quelle] = time.time() + minuten * 60
    _schreiben(d)


def bericht() -> list[dict]:
    d, out = _lesen(), []
    for q, g in GRENZEN.items():
        s = stand(q)
        if q == "alphavantage":                      # Alpha Vantage zählt desk_data.log (abrufe.csv) schon mit
            try:
                from tools.desk_data import calls_today
                s["analyse"] = max(s["analyse"], calls_today())
            except Exception:
                pass
        bis = d["sperren"].get(q)
        out.append({"quelle": q, "news": s["news"], "analyse": s["analyse"], "tag": g["tag"], "reserve_analyse": g["reserve_analyse"],
                    "frei_news": max(0, g["tag"] - g["reserve_analyse"] - s["news"] - s["analyse"]),
                    "gesperrt_bis": datetime.fromtimestamp(bis, BERLIN).strftime("%H:%M") if bis and time.time() < bis else None,
                    "herkunft": g["herkunft"]})
    return out


def aufraeumen(tage: int = 14) -> None:
    if DIR.exists():
        for p in sorted(DIR.glob("*.json"))[:-tage]:
            p.unlink()


if __name__ == "__main__":
    for r in bericht():
        print(r)
