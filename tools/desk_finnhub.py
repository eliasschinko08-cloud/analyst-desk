"""Finnhub (kostenloser Schlüssel des Nutzers, 12.12.2026; liegt nur in der Umgebung, der Proxy setzt ihn ein – dieser Code
sendet keinen). Sekundärquelle – vor Verwendung in einer Idee an der Primärquelle (8-K/Pressemitteilung) prüfen.

- `ueberraschungen()`: je US-Universumswert die letzten 4 Quartale Ist-EPS gegen Konsens (/stock/earnings; Finnhub meint meist
  bereinigtes EPS – Abgleich ORCL Q1 GJ27: Finnhub-Ist 1,92 $ = Oracle non-GAAP 1,92 $). → `data/desk/finnhub/ueberraschungen.csv`
- `empfehlungen()`: Analysten-Empfehlungen je Monat (/stock/recommendation: strongBuy … strongSell). → `…/empfehlungen.csv`
- `fuer(ticker)`: frischer Abruf eines Werts (Abendanalyse direkt nach den Zahlen).
- `kennzahlen()` (seit 12.12. nachmittags): Bewertung je Wert aus /stock/metric (KGV TTM/erwartet, EV/EBITDA, EV/Umsatz, Beta, Börsenwert,
  Dividendenrendite, operative Marge, EPS-Wachstum) + Vergleichswerte (/stock/peers). → `kennzahlen.csv` (Stand überschrieben)
- `nachrichten(tickers)`: Firmennachrichten der letzten Tage (/company-news) für offene Ideen, Watchlist und Werte mit Zahlen → `nachrichten.csv`.
- Kostenpflichtig (403 im kostenlosen Plan, geprüft 12.12.): Kursziele, Hoch-/Herabstufungen.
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
    from tools import desk_kontingent as K           # 13.12.2026: Kontingent-Buch (News dürfen die Analyse-Reserve nicht anrühren)
    if get is None:
        if not K.darf("finnhub"):
            raise RuntimeError("Kontingent Finnhub für heute ausgeschöpft")
        K.buche("finnhub")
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


KZ = {"peExclExtraTTM": "kgv_ttm", "forwardPE": "kgv_erwartet", "evEbitdaTTM": "ev_ebitda", "evRevenueTTM": "ev_umsatz", "beta": "beta",
      "marketCapitalization": "boersenwert_mio", "currentDividendYieldTTM": "dividende_pct", "operatingMarginTTM": "op_marge_pct",
      "epsGrowthTTMYoy": "eps_wachstum_pct", "52WeekHigh": "hoch_52w", "52WeekLow": "tief_52w"}


def kennzahlen(tickers: list[str] | None = None, get=None, pause: float = 2.2) -> dict:
    rows, fehler = [], []
    now = pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    for tk in tickers or _us():
        try:
            m = (_get("stock/metric", {"symbol": tk, "metric": "all"}, get) or {}).get("metric") or {}
            peers = [x for x in (_get("stock/peers", {"symbol": tk}, get) or []) if x != tk][:8]
            rows.append({"ticker": tk, **{v: m.get(k) for k, v in KZ.items()}, "vergleich": " ".join(peers), "abruf_utc": now})
        except Exception as ex:
            fehler.append(f"{tk}: {str(ex)[:30]}")
        time.sleep(pause)
    if rows:
        OUT.mkdir(parents=True, exist_ok=True)
        p = OUT / "kennzahlen.csv"
        new = pd.DataFrame(rows)
        if p.exists():
            old = pd.read_csv(p)
            new = pd.concat([old[~old["ticker"].isin(new["ticker"])], new])
        new.sort_values("ticker").to_csv(p, index=False)
    return {"werte": len(rows), "fehler": fehler[:10]}


def nachrichten(tickers: list[str], tage: int = 3, get=None, pause: float = 1.1, je_wert_max: int = 8) -> dict:
    a = (pd.Timestamp.now() - pd.Timedelta(days=tage)).strftime("%Y-%m-%d")
    b = pd.Timestamp.now().strftime("%Y-%m-%d")
    rows = []
    for tk in tickers:
        try:
            for x in (_get("company-news", {"symbol": tk, "from": a, "to": b}, get) or [])[:je_wert_max]:
                rows.append({"ticker": tk, "zeit_utc": pd.Timestamp(x.get("datetime", 0), unit="s").strftime("%Y-%m-%d %H:%M"),
                             "titel": x.get("headline"), "quelle": x.get("source"), "url": x.get("url"), "id": x.get("id")})
        except Exception:
            pass
        time.sleep(pause)
    if rows:
        OUT.mkdir(parents=True, exist_ok=True)
        p = OUT / "nachrichten.csv"
        new = pd.DataFrame(rows)
        if p.exists():
            new = pd.concat([pd.read_csv(p), new]).drop_duplicates(["ticker", "id"], keep="last")
        new = new[pd.to_datetime(new["zeit_utc"]) >= pd.Timestamp.now() - pd.Timedelta(days=30)]   # 30 Tage behalten
        new.sort_values(["ticker", "zeit_utc"]).to_csv(p, index=False)
    return {"werte": len(tickers), "meldungen": len(rows)}


def wichtige_werte() -> list[str]:
    """Ideen, aktive Watchlist-Einträge im Universum, Werte mit Zahlen in den letzten 3 bzw. nächsten 4 Tagen."""
    us = set(_us())
    s = pd.read_csv(ROOT / "desk" / "signals.csv")["ticker"].tolist()
    import re as _re
    wl = (ROOT / "desk" / "watchlist.md").read_text(encoding="utf-8").split("## Archiv")[0]
    w = _re.findall(r"^\| \*\*([A-Z][A-Z.]{0,6})\*\*", wl, flags=_re.M)
    from tools import desk_earnings as DE
    e = DE.events(tage=3)["ticker"].tolist()
    from tools import desk_quant as Q
    bald = pd.Timestamp.now() + pd.Timedelta(days=4)
    k = [t for t, v in Q.next_earnings().items() if pd.Timestamp(v["datum"]) <= bald]   # Zahlen in den nächsten Tagen (z. B. ORCL)
    try:                                                   # 13.12.2026: offene Papierdepot-Positionen gehören dazu
        from tools import desk_paper as PP
        pa = [p["ticker"] for p in PP.simulate_book().get("positionen", []) if p.get("status") in ("offen", "wartet")]
    except Exception:
        pa = []
    return sorted({t for t in s + w + e + k + pa if t in us})


def allgemein(get=None) -> dict:
    """Allgemeine Marktnachrichten (Finnhub /news?category=general, frei). Speicher: allgemein.csv, 14 Tage."""
    rows = [{"zeit_utc": pd.Timestamp(x.get("datetime", 0), unit="s").strftime("%Y-%m-%d %H:%M"), "titel": x.get("headline"),
             "quelle": x.get("source"), "url": x.get("url"), "id": x.get("id")} for x in (_get("news", {"category": "general"}, get) or [])]
    if rows:
        OUT.mkdir(parents=True, exist_ok=True)
        p = OUT / "allgemein.csv"
        new = pd.DataFrame(rows)
        if p.exists():
            new = pd.concat([pd.read_csv(p), new]).drop_duplicates(["id"], keep="last")
        new = new[pd.to_datetime(new["zeit_utc"]) >= pd.Timestamp.now() - pd.Timedelta(days=14)]
        new.sort_values("zeit_utc").to_csv(p, index=False)
    return {"meldungen": len(rows)}


def faellig(tage: int = 7, datei: str = "ueberraschungen.csv") -> bool:
    p = OUT / datei
    return not p.exists() or (pd.Timestamp.now() - pd.Timestamp(p.stat().st_mtime, unit="s")).days >= tage


def _hoch_kurse(tk: str) -> float | None:
    """Höchster Schlusskurs der letzten 252 Tage aus den App-Kursdateien (Yahoo, Handelswährung des Listings)."""
    p = ROOT / "app" / "desk" / "kurse" / f"{tk}.json"
    try:
        rows = json.loads(p.read_text())[-252:]
        xs = [float(r[1]) for r in rows if r and r[1] is not None]
        return max(xs) if xs else None
    except Exception:
        return None


def heimwaehrung(tk: str, hoch_52w) -> bool:
    """True, wenn Finnhub-Beträge offenbar in der Währung der Heimatbörse stehen (z. B. TSM → 2330.TW in NT$, NVO → DKK):
    52-Wochen-Hoch laut Finnhub weicht um mehr als Faktor 1,6 vom Hoch der eigenen Kursreihe ab (18.12.2026)."""
    try:
        h = float(hoch_52w)
    except (TypeError, ValueError):
        return False
    k = _hoch_kurse(tk)
    return bool(k and h > 0 and not (1 / 1.6 <= h / k <= 1.6))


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
    pk, pn = OUT / "kennzahlen.csv", OUT / "nachrichten.csv"
    if pk.exists():
        for r in pd.read_csv(pk).to_dict("records"):
            b = {k: (None if pd.isna(v) else v) for k, v in r.items() if k != "ticker"}
            if heimwaehrung(r["ticker"], b.get("hoch_52w")):
                # Beträge in Heimatwährung: Börsenwert/Hoch/Tief nicht als $ zeigen; Verhältniszahlen (KGV, EV/Umsatz) bleiben gültig.
                b.update({"heimwaehrung": True, "boersenwert_mio": None, "hoch_52w": None, "tief_52w": None})
                out.setdefault(r["ticker"], {})["eps_heimwaehrung"] = True
            out.setdefault(r["ticker"], {})["bewertung"] = b
    if pn.exists():
        n = pd.read_csv(pn).sort_values("zeit_utc", ascending=False)
        for tk, g in n.groupby("ticker"):
            out.setdefault(tk, {})["nachrichten"] = g.head(8)[["zeit_utc", "titel", "quelle", "url"]].fillna("").to_dict("records")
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
