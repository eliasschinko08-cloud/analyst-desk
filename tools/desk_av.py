"""Alpha Vantage über den Connector: Telefonkonferenz-Transkripte (mit Stimmungswerten je Redebeitrag) einspielen
und verdichten. (NEWS_SENTIMENT ist bei Alpha Vantage kostenpflichtig – Test 07.12.2026: „premium endpoint“ – und wird
deshalb nicht genutzt.)

Ablauf: Eine Claude-Sitzung mit dem Alpha-Vantage-Connector ruft EARNINGS_CALL_TRANSCRIPT auf und speichert die
Antwort als JSON; `python -m tools.desk_av transkript <datei>` legt sie ab.
Kostenloses Kontingent ist klein (≈ 25 Abfragen/Tag) → nur für Kandidaten, nicht für das ganze Universum.
Geplante Läufe haben derzeit keinen Connector; dann bleibt der alte Stand (in der App sichtbar mit Datum).

Verdichtung Transkript: mittlere Stimmung (Alpha-Vantage-Wert −1…+1, KI-geschätzt vom Anbieter) getrennt nach
Unternehmen (Vorstand, IR) und Analysten-Fragen, Anteil vorsichtiger Wörter (Unsicherheits-Wortliste nach
Loughran-McDonald, Auszug). Quelle bleibt Alpha Vantage; der Desk bewertet nicht neu.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
AV = ROOT / "data" / "desk" / "av"
UNSICHER = {"uncertain", "uncertainty", "may", "might", "could", "approximately", "risk", "risks", "volatile",
            "volatility", "headwind", "headwinds", "challenging", "pressure", "unclear", "depends", "cautious"}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def summarize_transcript(j: dict) -> dict:
    rows = j.get("transcript") or []
    mg, an, words, uns = [], [], 0, 0
    for r in rows:
        try:
            s = float(r.get("sentiment", "nan"))
        except ValueError:
            continue
        title = (r.get("title") or "").lower()
        if "operator" in title:
            continue
        (an if "analyst" in title else mg).append(s)
        if "analyst" not in title:
            w = re.findall(r"[a-z']+", (r.get("content") or "").lower())
            words += len(w)
            uns += sum(x in UNSICHER for x in w)
    mean = lambda x: round(sum(x) / len(x), 3) if x else None
    return {"ticker": j.get("symbol"), "quartal": j.get("quarter"), "beitraege": len(rows),
            "stimmung_unternehmen": mean(mg), "stimmung_analysten": mean(an),
            "unsicherheit_pro_1000": round(1000 * uns / words, 1) if words else None, "abgerufen_utc": _now()}


def ingest_transcript(path: Path, base: Path = AV) -> dict:
    j = json.loads(Path(path).read_text(encoding="utf-8"))
    if not j.get("transcript"):
        raise ValueError("keine Transkript-Daten (Kontingent erschöpft oder Quartal unbekannt?)")
    s = summarize_transcript(j)
    base.mkdir(parents=True, exist_ok=True)
    with gzip.open(base / f"transkript_{s['ticker']}_{s['quartal']}.json.gz", "wt", encoding="utf-8") as f:
        json.dump(j, f, ensure_ascii=False)
    p = base / "transkripte.csv"
    d = pd.read_csv(p) if p.exists() else pd.DataFrame()
    d = pd.concat([d, pd.DataFrame([s])]).drop_duplicates(["ticker", "quartal"], keep="last")
    d.to_csv(p, index=False)
    return s


def overview(base: Path = AV) -> dict:
    o: dict = {}
    p = base / "transkripte.csv"
    if p.exists():
        d = pd.read_csv(p)
        o["transkripte"] = d.astype(object).where(d.notna(), None).to_dict("records")
    return o


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("art", choices=["transkript"])
    ap.add_argument("datei")
    a = ap.parse_args(argv)
    print(json.dumps(ingest_transcript(Path(a.datei)), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
