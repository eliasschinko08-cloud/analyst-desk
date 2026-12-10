"""Neue Börsengänge erkennen (Terminal-Richtung Punkt 4, 10.12.2026; Lehre 08.12.: ANT/Anthropic seit 19.11. notiert, war nicht
im Universum).

Quelle (frei, SEC): Liste der aktuellen Einreichungen vom Typ 424B4 (endgültiger Wertpapierprospekt), täglich abgerufen. Ein
Börsengang liegt vor, wenn das Unternehmen vorher ein S-1/F-1 (Erstregistrierung) eingereicht hat und noch keinen 10-K/20-F;
Folgeemissionen (S-3/F-3) werden übergangen. Ticker und Börse aus `company_tickers_exchange.json` der SEC.
Ergebnis: `data/desk/boersengaenge.csv` (nur anhängen, je CIK eine Zeile). Der Tageslauf meldet Werte, die an Nasdaq/NYSE
notieren und schon ≥ 20 Handelstage Kurse haben, als „Aufnahme ins Universum prüfen“ – aufgenommen wird nur von Hand (Sitzung),
mit Commit vor einer Idee (FIRMA §6).

    python -m tools.desk_ipo
"""
from __future__ import annotations

import re
import time
from pathlib import Path

import pandas as pd

from tools.desk_sources import _get

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "boersengaenge.csv"
KURSE = ROOT / "data" / "desk" / "ipo_kurse"            # Kurse nur zum Zählen der Handelstage (nicht im Universum)
FEED = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=424B4&company=&dateb=&owner=include"
        "&start={start}&count=100&output=atom")
COLS = ["cik", "name", "ticker", "boerse", "prospekt_utc", "prospekt_url", "erstregistrierung", "erkannt_utc"]


def parse_feed(xml: str) -> list[dict]:
    out = []
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        t = re.search(r"<title>(.*?)</title>", e, re.S)
        m = re.search(r"424B4 - (.*?) \((\d{10})\)", t.group(1) if t else "")
        if not m:
            continue
        u = re.search(r'<link[^>]*href="([^"]+)"', e)
        upd = re.search(r"<updated>(.*?)</updated>", e)
        out.append({"name": m.group(1).strip(), "cik": int(m.group(2)), "prospekt_url": u.group(1) if u else "",
                    "prospekt_utc": pd.Timestamp(upd.group(1)).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") if upd else ""})
    return out


def classify(forms: list[str]) -> str | None:
    """IPO, wenn ein S-1/F-1 vorliegt und noch kein Jahresbericht (10-K/20-F/40-F); sonst None (Folgeemission o. Ä.)."""
    f = set(forms)
    if f & {"10-K", "20-F", "40-F"}:
        return None
    hit = [x for x in ("S-1", "F-1", "S-1/A", "F-1/A") if x in f]
    return hit[0].split("/")[0] if hit else None


def fetch(out: Path = OUT, pause: float = 0.15) -> dict:
    seen = set(pd.read_csv(out)["cik"]) if out.exists() else set()
    feed = parse_feed(_get(FEED.format(start=0)).text)
    ex = _get("https://www.sec.gov/files/company_tickers_exchange.json").json()
    tick = {r[0]: (r[2], r[3]) for r in ex["data"]}
    rows, stat = [], {"im_feed": len(feed), "neu": 0, "folgeemission": 0}
    for f in feed:
        if f["cik"] in seen or f["cik"] in {r["cik"] for r in rows}:
            continue
        try:
            rec = _get(f"https://data.sec.gov/submissions/CIK{f['cik']:010d}.json").json()["filings"]["recent"]
        except Exception:
            continue
        time.sleep(pause)
        art = classify(rec["form"])
        if not art:
            stat["folgeemission"] += 1
            continue
        tk, bo = tick.get(f["cik"], ("", ""))
        rows.append({**f, "ticker": tk, "boerse": bo, "erstregistrierung": art,
                     "erkannt_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")})
    if rows:
        pd.DataFrame(rows)[COLS].to_csv(out, mode="a", header=not out.exists(), index=False)
        stat["neu"] = len(rows)
    return stat


def kurse_laden(out: Path = OUT, ziel: Path = KURSE) -> dict:
    """Yahoo-Tageskurse (3 Monate) für Börsengänge außerhalb des Universums – nur um die Handelstage zu zählen."""
    from tools.desk_sources import parse_yahoo, yahoo_get
    ziel.mkdir(parents=True, exist_ok=True)
    stat = {}
    for k in kandidaten(out, prices=ziel):
        try:
            r = yahoo_get(k["ticker"], "3mo")
            if r.status_code == 200:
                d = parse_yahoo(r.json())
                d.to_csv(ziel / f"{k['ticker']}.csv", index=False)
                stat[k["ticker"]] = len(d)
            else:
                stat[k["ticker"]] = f"HTTP {r.status_code}"
        except Exception as e:
            stat[k["ticker"]] = f"fehler {str(e)[:40]}"
        time.sleep(0.5)
    return stat


def kandidaten(out: Path = OUT, universe: Path = ROOT / "desk" / "universe.csv",
               prices: Path = KURSE) -> list[dict]:
    """Börsengänge an Nasdaq/NYSE, die noch nicht im Universum sind; mit Zahl der Kurstage im Desk (falls geladen)."""
    if not out.exists():
        return []
    d = pd.read_csv(out)
    uni = set(pd.read_csv(universe)["ticker"])
    res = []
    for r in d.to_dict("records"):
        tk = str(r.get("ticker") or "")
        if not tk or tk == "nan" or tk in uni or str(r.get("boerse")) not in ("Nasdaq", "NYSE"):
            continue
        p = prices / f"{tk}.csv"
        # nur Handelstage ab dem Prospekt zählen (ein wiederverwendetes Kürzel hat sonst fremde Kurse, Fall ARXS 10.12.2026)
        n = int((pd.read_csv(p)["date"].astype(str) >= str(r["prospekt_utc"])[:10]).sum()) if p.exists() else None
        res.append({"ticker": tk, "name": r["name"], "boerse": r["boerse"], "prospekt": str(r["prospekt_utc"])[:10],
                    "kurstage": n, "url": r["prospekt_url"]})
    return res


def main(argv=None):
    print(fetch())
    print(kurse_laden())
    for k in kandidaten():
        print(f"- {k['ticker']} {k['name']} ({k['boerse']}), Prospekt {k['prospekt']}, Kurstage im Desk: {k['kurstage']}")


if __name__ == "__main__":
    main()
