"""Scalable-Connector (MCP) – nur lesende Pflege der Handelbarkeit. Regel siehe KONZEPT-Nachtrag 07.12.2026 (2).

Der Desk selbst baut keine Verbindung zu Scalable auf. In einer *interaktiven* Claude-Sitzung, in der der Nutzer den
Scalable-Connector selbst angemeldet hat, ruft Claude nur Such-/Kursfunktionen auf und legt das Ergebnis als JSON ab:

  [{"ticker": "LLY", "isin": "US5324571083", "status": "bestätigt", "handelsplaetze": "gettex", "notiz": "…"}]

`python -m tools.desk_scalable eintragen <datei.json>` prüft jede Zeile (ISIN-Prüfziffer, Status, keine
Zugangsdaten-Felder) und schreibt sie in desk/scalable_handelbarkeit.csv (je Ticker die neueste Prüfung).
`python -m tools.desk_scalable liste` zeigt, welche Werte zuerst geprüft werden sollten.

Order-, Bestätigungs-, Storno- und Sparplan-Funktionen des Connectors nutzt der Desk nie.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from tools.desk_order import isin_valid

ROOT = Path(__file__).resolve().parents[1]
HANDEL = ROOT / "desk" / "scalable_handelbarkeit.csv"
COLS = ["ticker", "isin", "status", "geprueft_am", "quelle", "handelsplaetze", "notiz"]
STATUS = {"bestätigt", "nicht handelbar"}
VERBOTEN = re.compile(r"pass|token|secret|key|pin|login|session|cookie|auth", re.I)
# Werkzeugnamen, die der Desk nie aufrufen darf (Teilstrings, klein geschrieben).
SPERRE = ("trade", "order", "buy", "sell", "confirm", "cancel", "savings", "transfer", "withdraw", "deposit")


def tool_erlaubt(name: str) -> bool:
    """Lesende Werkzeuge ja, alles was handelt oder Geld bewegt nein."""
    n = name.lower()
    return not any(s in n for s in SPERRE)


def _load(path: Path) -> pd.DataFrame:
    if not path.exists() or path.stat().st_size == 0:
        return pd.DataFrame(columns=COLS)
    return pd.read_csv(path, dtype=str).fillna("")


def pruefe(e: dict) -> list[str]:
    fehler = []
    bad = [k for k in e if VERBOTEN.search(k)]
    if bad:
        fehler.append(f"unzulässige Felder {bad}")
    if not re.fullmatch(r"[A-Z0-9.\-^=]{1,15}", str(e.get("ticker", ""))):
        fehler.append("ticker fehlt/ungültig")
    if e.get("status") not in STATUS:
        fehler.append(f"status muss {sorted(STATUS)} sein")
    isin = str(e.get("isin", "")).strip().upper()
    if (isin or e.get("status") == "bestätigt") and not isin_valid(isin):
        fehler.append(f"ISIN {isin!r} ungültig (Prüfziffer)")
    return fehler


def eintragen(eintraege: list[dict], *, quelle: str = "Scalable-Connector (MCP), Suche", path: Path = HANDEL,
              heute: str | None = None) -> dict:
    heute = heute or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ok, abgelehnt = [], []
    for e in eintraege:
        f = pruefe(e)
        if f:
            abgelehnt.append({"ticker": e.get("ticker"), "fehler": f})
            continue
        ok.append({"ticker": e["ticker"], "isin": str(e.get("isin", "")).strip().upper(), "status": e["status"],
                   "geprueft_am": heute, "quelle": e.get("quelle") or quelle,
                   "handelsplaetze": str(e.get("handelsplaetze", "")), "notiz": str(e.get("notiz", ""))[:200]})
    if ok:
        d = _load(path)
        d = d[~d["ticker"].isin([r["ticker"] for r in ok])]
        d = pd.concat([d, pd.DataFrame(ok, columns=COLS)], ignore_index=True).sort_values("ticker")
        d.to_csv(path, index=False)
    return {"eingetragen": [r["ticker"] for r in ok], "abgelehnt": abgelehnt}


def arbeitsliste(root: Path = ROOT, n: int = 25) -> list[dict]:
    """Was zuerst geprüft werden sollte: offene Papier-Ideen, dann Desk-Ideen, dann das Universum."""
    h = _load(root / "desk" / "scalable_handelbarkeit.csv")
    erledigt = set(h["ticker"])
    uni = pd.read_csv(root / "desk" / "universe.csv", dtype=str).fillna("") if (root / "desk" / "universe.csv").exists() \
        else pd.DataFrame(columns=["ticker", "name", "isin"])
    namen = dict(zip(uni["ticker"], uni["name"]))
    isins = dict(zip(uni["ticker"], uni.get("isin", pd.Series(dtype=str))))
    out, seen = [], set()

    def add(t, name, grund):
        if t in seen or t in erledigt or t.startswith("^"):
            return
        seen.add(t)
        out.append({"ticker": t, "name": name or namen.get(t, ""), "isin_bekannt": isins.get(t, ""), "grund": grund})

    for f, grund in (("papier.csv", "Papierdepot-Idee"), ("signals.csv", "Desk-Idee")):
        p = root / "desk" / f
        if p.exists():
            d = pd.read_csv(p, dtype=str).fillna("")
            for r in d.iloc[::-1].to_dict("records"):
                add(r["ticker"], r.get("name", ""), grund)
    for r in uni.to_dict("records"):
        if r.get("status", "aktiv") == "aktiv":
            add(r["ticker"], r["name"], "Universum")
    return out[:n]


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("liste")
    e = sub.add_parser("eintragen")
    e.add_argument("datei")
    e.add_argument("--quelle", default="Scalable-Connector (MCP), Suche")
    a = ap.parse_args(argv)
    if a.cmd == "liste":
        for r in arbeitsliste():
            print(f"{r['ticker']:8} {r['name'][:30]:30} {r['isin_bekannt'] or '-':14} {r['grund']}")
    else:
        res = eintragen(json.loads(Path(a.datei).read_text(encoding="utf-8")), quelle=a.quelle)
        print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
