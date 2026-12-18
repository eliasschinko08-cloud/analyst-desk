"""Firmen-News für ALLE Werte (13.12.2026, Nutzer: „du musst einbauen, dass auch Firmennews von allen erfasst werden“).

* US-Werte des Universums + US-Depotwerte: Finnhub `company-news` (freier Schlüssel liegt als Netzwerk-Geheimnis der
  Umgebung, nie im Repo; freies Kontingent 60 Abrufe/Minute → Pause ≥ 1,05 s). Europäische Kürzel liefert Finnhub frei nicht (HTTP 403).
* Europäische Werte (XETRA/EU im Universum + europäische Depotwerte): GDELT DOC-API, Suche nach dem Firmennamen
  (frei, höchstens eine Anfrage je 5 s → Pause 6 s). Reihum: jeder Lauf macht im Zeitbudget weiter, wo der letzte aufgehört hat.
* Seit 18.12.2026 für Europa zuerst Yahoo-Finance-Suche (query1.finance.yahoo.com/v1/finance/search, gleiche inoffizielle
  Schnittstelle wie die Kurse, Desk-Kennname als User-Agent): GDELT trennt aus der Cloud seit dem 18.12. früh jede Verbindung.
  Nur Meldungen, die Yahoo dem Kürzel zuordnet (relatedTickers) oder deren Titel den Firmennamen nennt. Höchstens 30 Werte je Lauf
  (reihum, Kontingent „yahoo“ Zweck news), Pause 1,5 s. GDELT bleibt Ersatz, falls Yahoo nichts liefert.
* Depot des Nutzers: liegt privat im App-Speicher. Die geplanten Läufe der Entwickler-Sitzung lesen ihn (Nutzer 13.12.: News auch
  für das eigene Depot) und schreiben **nur die Kürzel und Namen offener Positionen** nach `desk/depot_ticker.txt` – nie Stückzahlen,
  Preise oder Daten.

Alles landet in data/desk/finnhub/nachrichten.csv (gleiche Spalten; Quelle „… via GDELT“ bei Europa) und damit in News & Auswirkung.

    python -m tools.desk_firmennews                      # laden (Zeitbudget US 4 min, Europa 6 min)
    python -m tools.desk_firmennews --depot <datei.json> # Depot-Kürzel aus einem App-Datenexport (db_list) übernehmen
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEPOT = ROOT / "desk" / "depot_ticker.txt"
STAND = ROOT / "data" / "desk" / "kontingent" / "eu_reihum.json"   # Arbeitsstand je Umgebung, nicht im Repo
NEWS = ROOT / "data" / "desk" / "finnhub" / "nachrichten.csv"


# ------------------------------------------------------------------ Depot-Kürzel

def depot_aus_docs(docs: list[dict]) -> list[tuple[str, str]]:
    """Offene Positionen (Käufe − Verkäufe > 0) aus den App-Dokumenten → [(Kürzel, Name)]. Mengen werden nicht zurückgegeben."""
    qty, name = {}, {}
    for d in docs:
        x = d.get("data", d) or {}
        typ, tk = x.get("typ"), str(x.get("ticker") or "").strip().upper()
        if typ not in ("kauf", "verkauf") or not tk:
            continue
        try:
            n = float(x.get("stueck") or 0)
        except (TypeError, ValueError):
            continue
        qty[tk] = qty.get(tk, 0.0) + (n if typ == "kauf" else -n)
        if x.get("name"):
            name[tk] = str(x["name"]).strip()[:60]
    return sorted((t, name.get(t, "")) for t, q in qty.items() if q > 1e-9)


def depot_schreiben(paare: list[tuple[str, str]], path: Path = DEPOT) -> bool:
    """Schreibt die Kürzel-Liste; gibt True zurück, wenn sie sich geändert hat."""
    neu = "# Offene Depot-Positionen des Nutzers – nur Kürzel;Name (keine Mengen/Preise). Automatisch aus dem App-Speicher.\n" + \
          "".join(f"{t};{n}\n" for t, n in paare)
    alt = path.read_text(encoding="utf-8") if path.exists() else ""
    if alt != neu:
        path.write_text(neu, encoding="utf-8")
        return True
    return False


def depot_lesen(path: Path = DEPOT) -> list[tuple[str, str]]:
    if not path.exists():
        return []
    out = []
    for z in path.read_text(encoding="utf-8").splitlines():
        if z.strip() and not z.startswith("#"):
            t, _, n = z.partition(";")
            out.append((t.strip().upper(), n.strip()))
    return out


# ------------------------------------------------------------------ Ziel-Listen

def _ist_us(t: str) -> bool:
    return bool(re.fullmatch(r"[A-Z]{1,5}(\.[AB])?", t))


def ziele() -> tuple[list[str], list[tuple[str, str]]]:
    """(US-Kürzel, [(EU-Kürzel, Suchname)]) – Universum + Depot; Ideen/Watchlist/Papier zuerst."""
    u = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
    u = u[u["status"].isin(["aktiv", ""])]
    try:
        from tools.desk_finnhub import wichtige_werte
        zuerst = wichtige_werte()
    except Exception:
        zuerst = []
    dep = depot_lesen()
    us = [t for t, _ in dep if _ist_us(t)] + zuerst + list(u.loc[u["markt"] == "US", "ticker"])
    eu_u = [(t, n) for t, n in zip(u["ticker"], u["name"]) if u.loc[u["ticker"] == t, "markt"].iloc[0] in ("XETRA", "EU", "EUROPA")]
    namen = dict(zip(u["ticker"], u["name"]))
    eu = [(t, n or namen.get(t, "")) for t, n in dep if not _ist_us(t) and (n or namen.get(t))] + eu_u
    seen, us2, eu2 = set(), [], []
    for t in us:
        if t not in seen:
            seen.add(t); us2.append(t)
    for t, n in eu:
        if t not in seen and n:
            seen.add(t); eu2.append((t, n))
    return us2, eu2


# ------------------------------------------------------------------ Laden

def _anhaengen(rows: list[dict]) -> int:
    if not rows:
        return 0
    NEWS.parent.mkdir(parents=True, exist_ok=True)
    new = pd.DataFrame(rows)
    if NEWS.exists():
        new = pd.concat([pd.read_csv(NEWS), new]).drop_duplicates(["ticker", "id"], keep="last")
    new = new[pd.to_datetime(new["zeit_utc"]) >= pd.Timestamp.now() - pd.Timedelta(days=30)]
    new.sort_values(["ticker", "zeit_utc"]).to_csv(NEWS, index=False)
    return len(rows)


def us_laden(tickers: list[str], tage: int = 3, budget_s: float = 240, pause: float = 1.1, get=None) -> dict:
    from tools.desk_finnhub import _get
    a = (pd.Timestamp.now() - pd.Timedelta(days=tage)).strftime("%Y-%m-%d")
    b = pd.Timestamp.now().strftime("%Y-%m-%d")
    t0, rows, n = time.time(), [], 0
    for tk in tickers:
        if time.time() - t0 > budget_s:
            break
        n += 1
        try:
            for x in (_get("company-news", {"symbol": tk, "from": a, "to": b}, get) or [])[:8]:
                rows.append({"ticker": tk, "zeit_utc": pd.Timestamp(x.get("datetime", 0), unit="s").strftime("%Y-%m-%d %H:%M"),
                             "titel": x.get("headline"), "quelle": x.get("source"), "url": x.get("url"), "id": x.get("id")})
        except Exception as e:
            if "Kontingent" in str(e):                # Reserve für die Analyse erreicht → aufhören
                break
        time.sleep(pause)
    return {"werte": n, "von": len(tickers), "meldungen": _anhaengen(rows)}


def _gdelt_query(name: str) -> str:
    n = re.sub(r"\b(SE|AG|N\.V\.|NV|plc|S\.A\.|SA|Holding)\b", "", name).strip(" .,&")   # KGaA/Group bleiben (Merck KGaA ≠ Merck & Co.)
    return f'"{n}" (aktie OR shares OR stock OR börse OR konzern)'


def eu_laden(werte: list[tuple[str, str]], budget_s: float = 360, pause: float = 6.0, get=None) -> dict:
    """Reihum mit Zeitbudget. GDELT-Artikelliste der letzten 3 Tage je Firmenname (höchstens 6)."""
    from tools.desk_geo import _gdelt
    if not werte:
        return {"werte": 0}
    st = json.loads(STAND.read_text()) if STAND.exists() else {"i": 0}
    i0 = st.get("i", 0) % len(werte)
    t0, rows, n, i, fehl = time.time(), [], 0, i0, 0
    holen = get or (lambda p: _gdelt(p, tries=1, wait=0))      # gedrosselt → nicht warten, nächster Lauf macht weiter
    while n < len(werte) and time.time() - t0 < budget_s:
        tk, name = werte[i]
        j = holen({"query": _gdelt_query(name), "mode": "artlist", "maxrecords": 6, "timespan": "3d", "sort": "datedesc"})
        if j is None:
            fehl += 1
            if fehl >= 2:                                       # zweimal abgelehnt (Drosselung) → Lauf beenden, Stelle merken
                break
            time.sleep(max(pause, 10))
            continue
        fehl = 0
        for x in (j or {}).get("articles", []) or []:
            sd = str(x.get("seendate", ""))                     # 20261213T101500Z
            z = f"{sd[:4]}-{sd[4:6]}-{sd[6:8]} {sd[9:11]}:{sd[11:13]}" if len(sd) >= 13 else ""
            if z:
                rows.append({"ticker": tk, "zeit_utc": z, "titel": x.get("title", ""), "quelle": f"{x.get('domain', '')} via GDELT",
                             "url": x.get("url", ""), "id": int(hashlib.sha1(str(x.get("url", "")).encode()).hexdigest()[:12], 16)})
        n += 1
        i = (i + 1) % len(werte)
        time.sleep(pause)
    STAND.parent.mkdir(parents=True, exist_ok=True)
    STAND.write_text(json.dumps({"i": i}))
    return {"werte": n, "von": len(werte), "meldungen": _anhaengen(rows), **({"gedrosselt": True} if fehl >= 2 else {})}


STAND_Y = ROOT / "data" / "desk" / "kontingent" / "eu_reihum_yahoo.json"
YAHOO_SUCHE = "https://query1.finance.yahoo.com/v1/finance/search"


def _yahoo_suche(q: str) -> dict | None:
    import requests
    from tools import desk_kontingent as K
    from tools.desk_sources import UA
    if not K.darf("yahoo", wofuer="news"):
        return None
    with K.zweck("news"):
        K.buche("yahoo")
    try:
        r = requests.get(YAHOO_SUCHE, params={"q": q, "newsCount": 8, "quotesCount": 0}, headers=UA, timeout=30)
        return r.json() if r.status_code == 200 else None
    except Exception:
        return None


def _suchname(name: str) -> str:
    return re.sub(r"\b(SE|AG|N\.V\.|NV|plc|S\.A\.|SA|Holding)\b", "", name).strip(" .,&")


def eu_yahoo(werte: list[tuple[str, str]], max_werte: int = 30, tage: int = 3, pause: float = 1.5, get=None) -> dict:
    """Reihum höchstens `max_werte` europäische Werte über die Yahoo-Suche; nur eindeutig zugeordnete Meldungen."""
    if not werte:
        return {"werte": 0}
    holen = get or _yahoo_suche
    st = json.loads(STAND_Y.read_text()) if STAND_Y.exists() else {"i": 0}
    i = st.get("i", 0) % len(werte)
    grenze = time.time() - tage * 86400
    rows, n, fehl = [], 0, 0
    while n < min(max_werte, len(werte)):
        tk, name = werte[i]
        nm = _suchname(name)
        j = holen(nm)
        if j is None:
            fehl += 1
            if fehl >= 2:
                break
            continue
        fehl = 0
        for x in j.get("news", []) or []:
            ts = int(x.get("providerPublishTime") or 0)
            titel = str(x.get("title") or "")
            if ts < grenze or not (tk in (x.get("relatedTickers") or []) or nm.lower() in titel.lower()):
                continue
            rows.append({"ticker": tk, "zeit_utc": pd.Timestamp(ts, unit="s").strftime("%Y-%m-%d %H:%M"), "titel": titel,
                         "quelle": f"{x.get('publisher', '')} via Yahoo", "url": x.get("link", ""),
                         "id": int(hashlib.sha1(str(x.get("link") or x.get("uuid") or titel).encode()).hexdigest()[:12], 16)})
        n += 1
        i = (i + 1) % len(werte)
        if get is None:
            time.sleep(pause)
    STAND_Y.parent.mkdir(parents=True, exist_ok=True)
    STAND_Y.write_text(json.dumps({"i": i}))
    return {"quelle": "Yahoo", "werte": n, "von": len(werte), "meldungen": _anhaengen(rows), **({"gestoppt": True} if fehl >= 2 else {})}


def laden(us_budget: float = 240, eu_budget: float = 360) -> dict:
    us, eu = ziele()
    eu_r = eu_yahoo(eu)
    if not eu_r.get("werte"):                        # Yahoo liefert nichts → GDELT als Ersatz
        eu_r = {"yahoo": eu_r, "gdelt": eu_laden(eu, budget_s=eu_budget)}
    return {"us": us_laden(us, budget_s=us_budget), "europa": eu_r, "depot": len(depot_lesen())}


def main(argv=None) -> None:
    argv = argv if argv is not None else sys.argv[1:]
    if "--depot" in argv:
        p = Path(argv[argv.index("--depot") + 1])
        raw = p.read_text(encoding="utf-8")
        try:                                                     # db_list: {"docs": [...]}, eine Liste oder JSON-Zeilen
            j = json.loads(raw)
            docs = j.get("docs", []) if isinstance(j, dict) else j
        except ValueError:
            docs = [json.loads(z) for z in raw.splitlines() if z.strip().startswith("{")]
        docs = [d for d in docs if isinstance(d, dict) and "data" in d]
        paare = depot_aus_docs(docs)
        print(f"{len(paare)} offene Depot-Werte", "· Liste geändert" if depot_schreiben(paare) else "· unverändert")
        return
    print(laden())


if __name__ == "__main__":
    main()
