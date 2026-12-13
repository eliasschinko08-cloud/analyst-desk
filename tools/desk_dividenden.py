"""Dividenden je Wert (13.12.2026, Bloomberg-Funktion „DVD“ mit freien Daten): Ausschüttungen der letzten 5 Jahre aus dem
kostenlosen Yahoo-Chart-Endpunkt (events=div, kein Schlüssel). Dividendenrendite = Summe der letzten 12 Monate / letzter
Schluss. Je Ausschüttung das Ex-Datum laut Yahoo (Zahltag/Beschlusstag liefert die Quelle nicht). Nur Anzeige.
Abruf höchstens wöchentlich (Datei-Alter), ≈ 1,5 s Pause je Wert.

    python -m tools.desk_dividenden [--neu]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "dividenden.json"
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=5y&interval=1mo&events=div"


def parse(j: dict) -> list[dict]:
    """Yahoo-Chart-JSON → [{ex, betrag}] aufsteigend nach Datum."""
    r = j["chart"]["result"][0]
    tz = r.get("meta", {}).get("exchangeTimezoneName", "UTC")
    ev = (r.get("events") or {}).get("dividends") or {}
    out = [{"ex": pd.Timestamp(v["date"], unit="s", tz="UTC").tz_convert(tz).strftime("%Y-%m-%d"), "betrag": round(float(v["amount"]), 6)}
           for v in ev.values() if v.get("amount") is not None]
    return sorted(out, key=lambda x: x["ex"])


def kennzahlen(div: list[dict], kurs: float | None, heute: str) -> dict:
    t = pd.Timestamp(heute)
    j12 = [d for d in div if pd.Timestamp(d["ex"]) > t - pd.DateOffset(years=1)]
    summe = round(sum(d["betrag"] for d in j12), 6)
    jahre = {}
    for d in div:
        jahre[d["ex"][:4]] = round(jahre.get(d["ex"][:4], 0) + d["betrag"], 6)
    return {"anzahl_12m": len(j12), "summe_12m": summe, "rendite_12m": round(summe / kurs, 5) if kurs and summe else None,
            "letzte": div[-1] if div else None, "je_jahr": jahre}


def laden(tickers: list[str], prices: Path = ROOT / "data" / "desk" / "prices", out: Path = OUT, pause: float = 1.5,
          neu: bool = False, get=None) -> dict:
    import requests
    from urllib.parse import quote
    from tools import desk_sources as SRC
    if out.exists() and not neu and time.time() - out.stat().st_mtime < 6 * 86400:
        return {"übersprungen": "jünger als 6 Tage"}
    get = get or (lambda u: requests.get(u, headers=SRC.UA, timeout=30))
    heute = pd.Timestamp.now().strftime("%Y-%m-%d")
    alt = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    werte, fehler = alt.get("werte", {}), 0
    for t in tickers:
        sym = SRC.YAHOO_SYMBOL.get(t, t)
        try:
            r = get(URL.format(sym=quote(sym)))
            if r.status_code != 200:
                fehler += 1
                continue
            div = parse(r.json())
            p = prices / f"{t}.csv"
            kurs = float(pd.read_csv(p)["close"].iloc[-1]) if p.exists() else None
            werte[t] = {"ausschuettungen": div[-24:], **kennzahlen(div, kurs, heute)}
        except Exception:
            fehler += 1
        time.sleep(pause)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"stand": heute, "quelle": "Yahoo Finance (events=div, Ex-Tage)", "werte": werte}, ensure_ascii=False),
                   encoding="utf-8")
    return {"werte": len(werte), "mit_dividende": sum(1 for v in werte.values() if v.get("summe_12m")), "fehler": fehler}


def app_daten(path: Path = OUT) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    from tools import desk_sources as SRC
    uni = pd.read_csv(ROOT / "desk" / "universe.csv")
    print(laden(uni[uni["status"] == "aktiv"]["ticker"].tolist(), neu="--neu" in argv))


if __name__ == "__main__":
    main()
