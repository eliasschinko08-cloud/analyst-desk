"""Finnhub (kostenloser Schlüssel des Nutzers, 12.12.2026; liegt nur in der Umgebung, der Proxy setzt ihn ein – dieser Code
sendet keinen). Sekundärquelle – vor Verwendung in einer Idee an der Primärquelle (8-K/Pressemitteilung) prüfen.

- `ueberraschungen()`: je US-Universumswert die letzten 4 Quartale Ist-EPS gegen Konsens (/stock/earnings; Finnhub meint meist
  bereinigtes EPS – Abgleich ORCL Q1 GJ27: Finnhub-Ist 1,92 $ = Oracle non-GAAP 1,92 $). → `data/desk/finnhub/ueberraschungen.csv`
- `empfehlungen()`: Analysten-Empfehlungen je Monat (/stock/recommendation: strongBuy … strongSell). → `…/empfehlungen.csv`
- `fuer(ticker)`: frischer Abruf eines Werts (Abendanalyse direkt nach den Zahlen).
Kostenloses Kontingent laut Finnhub ≈ 60 Abrufe/Minute; je Wert 2 Abrufe → Pause 2,2 s (bei HTTP 429 einmal 30 s warten).

    python -m tools.desk_finnhub [alle|TICKER]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "finnhub"
API = "https://finnhub.io/api/v1"


def _get(path: str, params: dict, get=None):
    get = get or (lambda u, p: requests.get(u, params=p, timeout=30))
    r = get(f"{API}/{path}", params)
    if r.status_code == 429:          # Kontingent je Minute erschöpft → einmal warten
        time.sleep(30)
        r = get(f"{API}/{path}", params)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    return r.json()


def _us() -> list[str]:
    u = pd.read_csv(ROOT / "desk" / "universe.csv")
    return sorted(u[(u["markt"] == "US") & (u["status"] == "aktiv")]["ticker"])


def fuer(tk: str, get=None) -> dict:
    now = pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    e = [{**{k: x.get(k) for k in ("period", "year", "quarter", "actual", "estimate", "surprise", "surprisePercent")},
          "ticker": tk, "abruf_utc": now} for x in (_get("stock/earnings", {"symbol": tk}, get) or [])]
    r = [{**{k: x.get(k) for k in ("period", "strongBuy", "buy", "hold", "sell", "strongSell")}, "ticker": tk, "abruf_utc": now}
         for x in (_get("stock/recommendation", {"symbol": tk}, get) or [])[:6]]
    return {"ueberraschungen": e, "empfehlungen": r}


def _speichern(name: str, rows: list[dict], keys: list[str]) -> int:
    if not rows:
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.csv"
    new = pd.DataFrame(rows)
    if p.exists():
        old = pd.read_csv(p)
        new = pd.concat([old, new]).drop_duplicates(keys, keep="last")
    new.sort_values(keys).to_csv(p, index=False)
    return len(rows)


def lauf(tickers: list[str] | None = None, get=None, pause: float = 2.2) -> dict:
    e, r, fehler = [], [], []
    for tk in tickers or _us():
        try:
            x = fuer(tk, get)
            e += x["ueberraschungen"]
            r += x["empfehlungen"]
        except Exception as ex:
            fehler.append(f"{tk}: {str(ex)[:30]}")
        time.sleep(pause)
    return {"ueberraschungen": _speichern("ueberraschungen", e, ["ticker", "period"]),
            "empfehlungen": _speichern("empfehlungen", r, ["ticker", "period"]), "fehler": fehler[:10]}


def faellig(tage: int = 7) -> bool:
    p = OUT / "ueberraschungen.csv"
    return not p.exists() or (pd.Timestamp.now() - pd.Timestamp(p.stat().st_mtime, unit="s")).days >= tage


def je_wert() -> dict:
    """Für App/Karte: {ticker: {"quartale": [...letzte 4...], "empfehlung": {...neueste...}, "serie_positiv": n}}."""
    out: dict = {}
    pe, pr = OUT / "ueberraschungen.csv", OUT / "empfehlungen.csv"
    if pe.exists():
        e = pd.read_csv(pe).sort_values("period")
        for tk, g in e.groupby("ticker"):
            g = g.tail(4)
            q = [{k: (None if pd.isna(v) else v) for k, v in r.items() if k in ("period", "actual", "estimate", "surprisePercent")}
                 for r in g.to_dict("records")]
            pos = 0
            for s in reversed([x.get("surprisePercent") for x in q]):
                if s is None or s <= 0:
                    break
                pos += 1
            out.setdefault(tk, {})["quartale"] = q
            out[tk]["serie_positiv"] = pos
    if pr.exists():
        r = pd.read_csv(pr).sort_values("period")
        for tk, g in r.groupby("ticker"):
            x = g.iloc[-1]
            n = int(x[["strongBuy", "buy", "hold", "sell", "strongSell"]].sum())
            out.setdefault(tk, {})["empfehlung"] = {"monat": x["period"], "kaufen": int(x["strongBuy"] + x["buy"]),
                                                    "halten": int(x["hold"]), "verkaufen": int(x["sell"] + x["strongSell"]), "n": n}
    return out


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "alle"
    print(json.dumps(lauf() if a == "alle" else fuer(a.upper()), indent=1, default=str)[:3000])
