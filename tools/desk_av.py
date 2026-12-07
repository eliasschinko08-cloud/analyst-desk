"""Alpha Vantage über den Connector: Telefonkonferenz-Transkripte (mit Stimmungswerten je Redebeitrag) einspielen
und verdichten. (NEWS_SENTIMENT ist bei Alpha Vantage kostenpflichtig – Test 07.12.2026: „premium endpoint“ – und wird
deshalb nicht genutzt.)

Ablauf: Eine Claude-Sitzung mit dem Alpha-Vantage-Connector ruft EARNINGS_CALL_TRANSCRIPT auf und speichert die
Antwort als JSON; `python -m tools.desk_av transkript <datei>` legt sie ab.
Kostenloses Kontingent ist klein (≈ 25 Abfragen/Tag) → nur für Kandidaten, nicht für das ganze Universum.
Seit 07.12.2026 abends: `python -m tools.desk_av plan` nennt die Werte im Fokus (Ideen, Schattenbuch, Papierdepot,
Watchlist, Radar-Spitze), die in den letzten 4 Tagen Zahlen gemeldet haben und noch kein Transkript haben (höchstens 4).
Hat eine Sitzung kein Alpha-Vantage-Werkzeug, bleibt der alte Stand (in der App mit Datum).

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
    """Je Transkript die Verdichtung; dazu die Veränderung zum vorherigen Transkript desselben Werts (falls vorhanden)."""
    o: dict = {}
    p = base / "transkripte.csv"
    if p.exists():
        d = pd.read_csv(p).sort_values(["ticker", "quartal"])
        for c in ("stimmung_unternehmen", "stimmung_analysten", "unsicherheit_pro_1000"):
            d[f"{c}_delta"] = d.groupby("ticker")[c].diff().round(3)
        d["quartal_vorher"] = d.groupby("ticker")["quartal"].shift()
        o["transkripte"] = d.astype(object).where(d.notna(), None).to_dict("records")
    return o


def _quartal(ts: pd.Timestamp) -> str:
    """Berichtsquartal (Kalender) einer Ergebnismeldung: das Quartal vor dem Meldedatum (Meldung ≈ 3–8 Wochen danach)."""
    q = (ts - pd.Timedelta(days=35)).to_period("Q")
    return f"{q.year}Q{q.quarter}"


def _next_q(q: str) -> str:
    y, n = int(q[:4]), int(q[5])
    return f"{y + (n == 4)}Q{1 if n == 4 else n + 1}"


def kandidaten(ticker: str, ts: pd.Timestamp, have: list[str]) -> list[str]:
    """Alpha Vantage zählt nach dem GESCHÄFTSJAHR des Unternehmens, und das benennt jedes anders (ULTA: Q3 „2026“ für
    Aug–Okt 2026; SentinelOne nennt dasselbe Fiskaljahr „2027“). Darum Kandidaten: Fortsetzung des letzten geladenen
    Transkripts, sonst Kalenderquartal, Vorquartal, Kalenderquartal + 1 Jahr. Leere Antwort = nächsten Kandidaten nehmen
    oder warten (Alpha Vantage hat Transkripte oft erst nach 1–3 Tagen)."""
    if have:
        return [_next_q(sorted(have)[-1])]
    c = _quartal(ts)
    prev = (pd.Period(c, "Q") - 1)
    return [c, f"{prev.year}Q{prev.quarter}", f"{int(c[:4]) + 1}{c[4:]}"]


def focus_tickers() -> set[str]:
    out: set[str] = set()
    for b in ("signals.csv", "shadow.csv", "papier.csv"):
        f = ROOT / "desk" / b
        if f.exists() and f.stat().st_size:
            out |= set(pd.read_csv(f)["ticker"])
    w = ROOT / "desk" / "watchlist.md"
    if w.exists():
        out |= set(re.findall(r"\*\*([A-Z]{1,5})\*\*", w.read_text(encoding="utf-8")))
    try:
        from tools import desk_quant as Q
        r = Q.radar()
        out |= set(r[r["sperre"] == ""].sort_values("score", ascending=False)["ticker"].head(10))
    except Exception:
        pass
    return out


def plan(n: int = 4, now=None, base: Path = AV, focus: set[str] | None = None) -> list[tuple[str, str, str]]:
    """(Ticker, Quartal, Grund) für EARNINGS_CALL_TRANSCRIPT: Zahlen (SEC 8-K 2.02) in den letzten 4 Tagen, Wert im Fokus,
    Transkript für das Quartal noch nicht vorhanden."""
    ev = ROOT / "data" / "desk" / "earnings_8k.csv"
    if not ev.exists():
        return []
    now = pd.Timestamp(now, tz="UTC") if now is not None else pd.Timestamp.now("UTC")
    d = pd.read_csv(ev)
    d["t"] = pd.to_datetime(d["accepted_utc"], utc=True)
    d = d[d["t"] >= now - pd.Timedelta(days=4)].sort_values("t", ascending=False).drop_duplicates("ticker")
    h = pd.read_csv(base / "transkripte.csv") if (base / "transkripte.csv").exists() else pd.DataFrame(columns=["ticker", "quartal", "abgerufen_utc"])
    focus = focus_tickers() if focus is None else focus
    out = []
    for r in d.itertuples():
        if r.ticker not in focus:
            continue
        mine = h[h["ticker"] == r.ticker]
        if len(mine) and (pd.to_datetime(mine["abgerufen_utc"], utc=True) >= r.t).any():
            continue                                   # nach dieser Meldung schon geladen
        k = kandidaten(r.ticker, r.t.tz_localize(None), mine["quartal"].tolist())
        out.append((r.ticker, " / ".join(k), f"Zahlen am {r.t:%d.%m.}"))
    return out[:n]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("art", choices=["transkript", "plan"])
    ap.add_argument("datei", nargs="?")
    a = ap.parse_args(argv)
    if a.art == "plan":
        for t, q, why in plan():
            print(f"- {t}: {why} → EARNINGS_CALL_TRANSCRIPT symbol={t}, quarter der Reihe nach: {q}")
        return
    print(json.dumps(ingest_transcript(Path(a.datei)), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
