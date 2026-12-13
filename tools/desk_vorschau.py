"""Nächster Börsentag (13.12.2026, Nutzer: „detaillierte Analyse für den nächsten Börsentag, vor allem heute, damit ich
sehe, was abgeht, wenn morgen die Börse öffnet“).

Baut eine Vorschau aus freien Quellen – **keine Prognose und kein Signal**, nur Lage, Termine und Rechengrößen:

* Handelstag: nächster Tag, an dem NYSE bzw. Xetra offen sind (Feiertagslisten unten, Quelle NYSE / Deutsche Börse).
* US-Wirtschaftsdaten: FRED-Veröffentlichungskalender (fred.stlouisfed.org/releases/calendar, Zeiten in US-Central,
  robots.txt erlaubt, Crawl-delay 1 s eingehalten). Nur eine Auswahl marktbewegender Veröffentlichungen wird hervorgehoben.
* Quartalszahlen: Finnhub-Kalender `/calendar/earnings` (freier Schlüssel liegt als Netzwerk-Geheimnis der Umgebung,
  nie im Repo) – Zeitpunkt bmo = vor US-Eröffnung, amc = nach US-Schluss.
* Vorbörse: Yahoo-Chartdaten (query1, Intervall 15 min) für US-Terminkontrakte, Asien, Devisen, Öl, Gold, Bitcoin –
  Stand zum Abrufzeitpunkt, **keine Echtzeit**, Veränderung gegen den letzten Abrechnungs-/Schlusskurs.
* Positionen: aus den Desk-Tageskursen (data/desk/prices) – Schwankung (20-Tage-Standardabweichung), ATR 14, Hoch/Tief,
  gleitende Durchschnitte, Abstand zu Stop/Ziel in Tagesschwankungen und eine grobe Modellzahl, wie wahrscheinlich der
  Stop an einem Tag berührt wird (Normalverteilung ohne Drift, Spiegelungsprinzip) – nur Größenordnung, nicht getestet.

    python -m tools.desk_vorschau          # abrufen (FRED, Finnhub, Yahoo) und Vorschau drucken
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
OUT = DATA / "vorschau"
BER, ET, CT = ZoneInfo("Europe/Berlin"), ZoneInfo("America/New_York"), ZoneInfo("America/Chicago")

# Börsenfeiertage (ganztägig geschlossen). Quellen: nyse.com/markets/hours-calendars, deutsche-boerse.com Handelskalender.
FEIERTAGE = {
    "NYSE": {"2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
             "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
             "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"},
    "XETRA": {"2026-01-01", "2026-04-03", "2026-04-06", "2026-05-01", "2026-12-24", "2026-12-25", "2026-12-31",
              "2027-01-01", "2027-03-26", "2027-03-29", "2027-12-24", "2027-12-31"},
}

# FRED-Veröffentlichung (Teilstring) → (deutscher Name, Gewicht 1–3)
WICHTIG = [
    ("Consumer Price Index", "Verbraucherpreise (CPI)", 3), ("Employment Situation", "Arbeitsmarktbericht", 3),
    ("Personal Income and Outlays", "Einkommen/Konsum + PCE-Preise", 3), ("Producer Price Index", "Erzeugerpreise (PPI)", 2),
    ("Advance Monthly Sales for Retail", "Einzelhandelsumsatz", 2), ("Gross Domestic Product", "BIP", 2),
    ("Job Openings and Labor Turnover", "Offene Stellen (JOLTS)", 2), ("Unemployment Insurance Weekly Claims", "Erstanträge Arbeitslosenhilfe", 1),
    ("G.17 Industrial Production", "Industrieproduktion", 1), ("Empire State Manufacturing", "Empire-State-Index (NY)", 1),
    ("Manufacturing Business Outlook", "Philly-Fed-Index", 1), ("New Residential Construction", "Baubeginne/-genehmigungen", 1),
    ("New Residential Sales", "Neubauverkäufe", 1), ("Existing Home Sales", "Bestandsimmobilien-Verkäufe", 1),
    ("Surveys of Consumers", "Verbraucherstimmung (Michigan)", 1), ("Advance Economic Indicators", "Vorab-Indikatoren (Handel, Lager)", 1),
    ("Manufacturers' Shipments, Inventories", "Auftragseingänge Industrie", 1), ("Durable Goods", "Langlebige Güter", 1),
    ("Import and Export Price", "Import-/Exportpreise", 1), ("U.S. International Trade in Goods and Services", "Handelsbilanz", 1),
]

VORBOERSE = [
    ("US-Terminkontrakte", [("ES=F", "S&P-500-Future"), ("NQ=F", "Nasdaq-100-Future"), ("YM=F", "Dow-Future"), ("RTY=F", "Russell-2000-Future")]),
    ("Asien & Europa", [("^N225", "Nikkei 225"), ("^HSI", "Hang Seng"), ("000001.SS", "Shanghai"), ("^KS11", "KOSPI"), ("^GDAXI", "DAX (letzter Schluss)")]),
    ("Devisen, Rohstoffe, Krypto", [("EURUSD=X", "EUR/USD"), ("CL=F", "Öl WTI"), ("GC=F", "Gold"), ("^TNX", "US-Rendite 10 J (%)"), ("BTC-USD", "Bitcoin")]),
]


# ------------------------------------------------------------------ Handelstage

def ist_handelstag(d: date, boerse: str = "NYSE") -> bool:
    return d.weekday() < 5 and d.isoformat() not in FEIERTAGE[boerse]


def naechster_handelstag(jetzt: datetime | None = None, boerse: str = "NYSE") -> date:
    """Heute, solange die Börse heute noch nicht geschlossen hat; sonst der nächste offene Tag."""
    jetzt = (jetzt or datetime.now(timezone.utc)).astimezone(ET if boerse == "NYSE" else BER)
    schluss = (16, 0) if boerse == "NYSE" else (17, 30)
    d = jetzt.date()
    if ist_handelstag(d, boerse) and (jetzt.hour, jetzt.minute) < schluss:
        return d
    d += timedelta(days=1)
    while not ist_handelstag(d, boerse):
        d += timedelta(days=1)
    return d


def _ber(d: date, h: int, m: int, tz: ZoneInfo) -> str:
    return datetime(d.year, d.month, d.day, h, m, tzinfo=tz).astimezone(BER).strftime("%H:%M")


def zeitplan(d: date) -> list[dict]:
    """Ablauf des Handelstags in Berliner Zeit (Sommer-/Winterzeit über zoneinfo)."""
    vortag = d - timedelta(days=1)
    z = [
        {"zeit": _ber(vortag, 18, 0, ET), "was": "US-Terminkontrakte starten den Handel (18:00 New York am Vorabend)", "art": "Markt"},
        {"zeit": _ber(d, 9, 0, ZoneInfo("Asia/Tokyo")), "was": "Tokio öffnet", "art": "Markt"},
        {"zeit": _ber(d, 9, 30, ZoneInfo("Asia/Hong_Kong")), "was": "Hongkong und Shanghai öffnen", "art": "Markt"},
        {"zeit": _ber(d, 15, 30, ZoneInfo("Asia/Tokyo")), "was": "Tokio schließt", "art": "Markt"},
        {"zeit": "08:00", "was": "Tradegate / außerbörslicher Handel in Deutschland beginnt", "art": "Markt"},
        {"zeit": "09:00", "was": "Xetra öffnet (DAX)" if ist_handelstag(d, "XETRA") else "Xetra geschlossen (Feiertag)", "art": "Markt"},
        {"zeit": _ber(d, 9, 30, ET), "was": "NYSE / Nasdaq öffnen – Kurslücken der Positionen werden sichtbar", "art": "Markt"},
        {"zeit": "17:30", "was": "Xetra-Schluss", "art": "Markt"},
        {"zeit": _ber(d, 16, 0, ET), "was": "NYSE / Nasdaq schließen", "art": "Markt"},
    ]
    return z


# ------------------------------------------------------------------ FRED-Kalender

def _wichtig(name: str) -> tuple[str, int]:
    if name.startswith("State "):                      # Bundesstaaten-Detail, nicht die Hauptveröffentlichung
        return "", 0
    for k, de, w in WICHTIG:
        if k.lower() in name.lower():
            return de, w
    return "", 0


def fred_parse(html: str) -> list[dict]:
    import html as H
    rows, tag, zeit = [], None, ""
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S):
        m = re.search(r'font-weight: bold;">([A-Z][a-z]+day [A-Z][a-z]+ \d\d, \d{4})', r)
        if m:
            tag, zeit = datetime.strptime(m.group(1).split(" ", 1)[1], "%B %d, %Y").date(), ""
            continue
        a = re.search(r'href="/release\?rid=(\d+)">([^<]+)</a>', r)
        if not a or tag is None:
            continue
        t = re.sub(r"<[^>]+>", "", r.split("</td>")[0]).strip()
        if t:
            zeit = t                                  # leere Zeitzelle = gleiche Zeit wie die Zeile davor
        rows.append({"datum": tag.isoformat(), "zeit_ct": zeit, "release": H.unescape(a.group(2)).strip(), "rid": int(a.group(1))})
    return rows


def fred_laden(von: date, bis: date, get=None, pause: float = 1.2) -> list[dict]:
    from tools import desk_sources as SRC
    get = get or (lambda u: SRC._get(u))
    alle, seite = [], 1
    while seite <= 8:
        url = f"https://fred.stlouisfed.org/releases/calendar?vs={von.isoformat()}&ve={bis.isoformat()}" + (f"&pageID={seite}" if seite > 1 else "")
        html = get(url).text
        rows = fred_parse(html)
        alle += rows
        if not rows or f"pageID={seite + 1}" not in html:
            break
        seite += 1
        time.sleep(pause)                              # robots.txt: Crawl-delay 1
    seen, out = set(), []
    for r in alle:
        k = (r["datum"], r["release"])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def _ct_zu_berlin(datum: str, zeit_ct: str) -> str:
    m = re.match(r"(\d{1,2}):(\d\d) ([ap]m)", zeit_ct or "")
    if not m:
        return ""
    h = int(m.group(1)) % 12 + (12 if m.group(3) == "pm" else 0)
    return _ber(date.fromisoformat(datum), h, int(m.group(2)), CT)


# ------------------------------------------------------------------ Quartalszahlen (Finnhub)

def zahlen_laden(von: date, bis: date, get=None) -> list[dict]:
    from tools import desk_finnhub as F
    r = F._get("calendar/earnings", {"from": von.isoformat(), "to": bis.isoformat()}, get=get)
    return [{"ticker": x.get("symbol"), "datum": x.get("date"), "zeit": x.get("hour") or "", "eps_schaetzung": x.get("epsEstimate"),
             "umsatz_schaetzung": x.get("revenueEstimate")} for x in (r.get("earningsCalendar") or []) if x.get("symbol")]


# ------------------------------------------------------------------ Vorbörse (Yahoo)

def vorboerse_laden(get=None, pause: float = 1.0) -> list[dict]:
    import requests
    from urllib.parse import quote
    from tools import desk_sources as SRC
    get = get or (lambda u: requests.get(u, headers=SRC.UA, timeout=30))
    out = []
    for gruppe, syms in VORBOERSE:
        for sym, name in syms:
            row = {"gruppe": gruppe, "symbol": sym, "name": name}
            try:
                __import__("tools.desk_kontingent", fromlist=["buche"]).buche("yahoo")
                r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(sym)}?range=5d&interval=15m")
                if r.status_code != 200:
                    row["fehlt"] = f"HTTP {r.status_code}"
                else:
                    m = r.json()["chart"]["result"][0]["meta"]
                    p, v = m.get("regularMarketPrice"), m.get("previousClose") or m.get("chartPreviousClose")
                    pp = sym == "^TNX"
                    row.update({"preis": p, "vortag": v, "einheit": "%" if pp else "", "veraend": ((p - v) if pp else (p / v - 1)) if p and v else None,
                                "zeit_utc": datetime.fromtimestamp(m.get("regularMarketTime") or 0, timezone.utc).strftime("%Y-%m-%d %H:%M")})
            except Exception as e:
                row["fehlt"] = str(e)[:60]
            out.append(row)
            time.sleep(pause)
    return out


# ------------------------------------------------------------------ Positionen

def kennzahlen(px: pd.DataFrame) -> dict | None:
    if px is None or len(px) < 25:
        return None
    px = px.sort_values("date").reset_index(drop=True)
    c, h, l = px["close"].astype(float), px["high"].astype(float), px["low"].astype(float)
    r = (c / c.shift(1)).apply(math.log).dropna()
    sig = float(r.tail(20).std())
    tr = pd.concat([h - l, (h - c.shift(1)).abs(), (l - c.shift(1)).abs()], axis=1).max(axis=1)
    last = float(c.iloc[-1])
    f = lambda v: None if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), 4)
    return {"datum": str(px["date"].iloc[-1])[:10], "letzter": f(last), "veraend_1t": f(last / float(c.iloc[-2]) - 1),
            "sigma": f(sig), "atr_pct": f(tr.tail(14).mean() / last), "hoch_vortag": f(h.iloc[-1]), "tief_vortag": f(l.iloc[-1]),
            "hoch20": f(h.tail(20).max()), "tief20": f(l.tail(20).min()), "hoch52": f(h.tail(252).max()),
            "sma50": f(c.tail(50).mean()) if len(c) >= 50 else None, "sma200": f(c.tail(200).mean()) if len(c) >= 200 else None}


def p_beruehrt(abstand: float, sigma: float, tage: int = 1) -> float | None:
    """Wahrscheinlichkeit, dass ein Kurs (Brownsche Bewegung ohne Drift) eine Marke im Abstand `abstand` (log, > 0)
    innerhalb `tage` Handelstagen berührt: 2·(1 − Φ(a / (σ·√t))). Grobe Modellzahl."""
    if not sigma or abstand is None or abstand <= 0:
        return None
    z = abstand / (sigma * math.sqrt(tage))
    return round(min(1.0, 2 * (1 - 0.5 * (1 + math.erf(z / math.sqrt(2))))), 4)


def _px(t: str) -> pd.DataFrame | None:
    p = DATA / "prices" / f"{t}.csv"
    return pd.read_csv(p) if p.exists() else None


def positionen() -> list[dict]:
    """Desk-Ideen (offen/wartend) und Papierdepot mit Stop/Ziel; Watchlist ohne Stop."""
    rows = []
    try:
        from tools import desk_eval as E
        mm = E.mark_to_market(ROOT / "desk" / "signals.csv", DATA / "prices")
        for x in mm.to_dict("records"):
            if x.get("status") in ("offen", "wartet"):
                rows.append({"ticker": x["ticker"], "art": "Idee", "id": x["id"], "richtung": x.get("direction", "long"),
                             "einstieg": x.get("entry_px"), "stop": x.get("stop_px"), "ziel": x.get("ziel_px"), "rest_tage": x.get("rest")})
    except Exception:
        pass
    try:
        from tools import desk_paper as PP
        for p in PP.simulate_book().get("positionen", []):
            if p.get("status") in ("offen", "wartet") and p.get("entry_px"):
                e = float(p["entry_px"])
                rows.append({"ticker": p["ticker"], "art": "Papier", "id": p["id"], "richtung": "long", "einstieg": e,
                             "stop": round(e * (1 - float(p["stop_pct"])), 4), "ziel": round(e * (1 + float(p["target_pct"])), 4),
                             "rest_tage": (int(p["max_days"]) - int(p.get("tage") or 0)) if p.get("max_days") else None})
    except Exception:
        pass
    try:
        from tools.desk_news import _positionen
        for t in _positionen().get("watchlist", []):
            rows.append({"ticker": t, "art": "Watchlist", "id": "", "richtung": "", "einstieg": None, "stop": None, "ziel": None, "rest_tage": None})
    except Exception:
        pass
    for r in rows:
        k = kennzahlen(_px(r["ticker"]))
        r["k"] = k
        if not k:
            continue
        last, sig = k["letzter"], k["sigma"]
        if r["stop"] and last:
            ab = abs(math.log(last / float(r["stop"])))
            r["stop_sigma"] = round(ab / sig, 2) if sig else None
            r["p_stop_1t"] = p_beruehrt(ab, sig, 1)
            r["p_stop_5t"] = p_beruehrt(ab, sig, 5)
        if r["ziel"] and last:
            ab = abs(math.log(float(r["ziel"]) / last))
            r["ziel_sigma"] = round(ab / sig, 2) if sig else None
            r["p_ziel_5t"] = p_beruehrt(ab, sig, 5)
    return rows


def alle_kennzahlen() -> dict:
    """Kompakte Kennzahlen für jeden Wert mit Kursdatei (für das eigene Depot im Browser)."""
    out = {}
    for p in sorted((DATA / "prices").glob("*.csv")):
        try:
            k = kennzahlen(pd.read_csv(p))
        except Exception:
            k = None
        if k:
            out[p.stem] = k
    return out


# ------------------------------------------------------------------ Zusammenbau

def laden(jetzt: datetime | None = None) -> dict:
    jetzt = jetzt or datetime.now(timezone.utc)
    tag = naechster_handelstag(jetzt)
    bis = tag + timedelta(days=6)
    OUT.mkdir(parents=True, exist_ok=True)
    stat = {}
    for name, fn in (("fred", lambda: fred_laden(tag - timedelta(days=1), bis)), ("zahlen", lambda: zahlen_laden(tag, bis)),
                     ("vorboerse", vorboerse_laden)):
        try:
            rows = fn()
            (OUT / f"{name}.json").write_text(json.dumps({"abruf_utc": jetzt.strftime("%Y-%m-%d %H:%M"), "rows": rows}, ensure_ascii=False, indent=0), encoding="utf-8")
            stat[name] = len(rows)
        except Exception as e:
            stat[name] = f"fehler {str(e)[:60]}"
    try:                                              # frische Schlagzeilen vor der Eröffnung (Firmen + Markt)
        from tools import desk_finnhub as FH
        stat["schlagzeilen"] = __import__("tools.desk_firmennews", fromlist=["laden"]).laden(us_budget=240, eu_budget=300)
        stat["markt_nachrichten"] = FH.allgemein()
    except Exception as e:
        stat["schlagzeilen"] = f"fehler {str(e)[:60]}"
    return stat


def _lies(name: str) -> dict:
    p = OUT / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"abruf_utc": None, "rows": []}


def uebersicht(q: dict | None = None, jetzt: datetime | None = None) -> dict:
    q = q or {}
    jetzt = jetzt or datetime.now(timezone.utc)
    tag = naechster_handelstag(jetzt)
    xetra = naechster_handelstag(jetzt, "XETRA")
    try:
        u = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
        uni = dict(zip(u["ticker"], u["name"]))
    except Exception:
        uni = {}
    pos = positionen()
    meine = {p["ticker"] for p in pos}
    # US-Daten
    F = _lies("fred")
    daten = []
    for r in F["rows"]:
        de, w = _wichtig(r["release"])
        if not w:
            continue
        daten.append({"datum": r["datum"], "zeit_berlin": _ct_zu_berlin(r["datum"], r["zeit_ct"]), "name": de, "release": r["release"],
                      "gewicht": w, "quelle": f"https://fred.stlouisfed.org/release?rid={r['rid']}"})
    for w in q.get("wirtschaftskalender") or []:                       # FOMC u. a. aus dem Desk-Kalender
        if tag.isoformat() <= str(w.get("datum")) <= (tag + timedelta(days=6)).isoformat() and "FOMC" in str(w.get("ereignis")):
            hh, mm = (str(w.get("zeit_et") or "14:00") + ":00").split(":")[:2]
            daten.append({"datum": w["datum"], "zeit_berlin": _ber(date.fromisoformat(w["datum"]), int(hh), int(mm), ET), "name": w["ereignis"],
                          "release": w["ereignis"], "gewicht": 3, "quelle": w.get("quelle", "")})
    daten.sort(key=lambda x: (x["datum"], x["zeit_berlin"]))
    # Quartalszahlen
    Z = _lies("zahlen")
    zahlen = []
    for z in Z["rows"]:
        gross = (z.get("umsatz_schaetzung") or 0) >= 2e9
        if z["ticker"] in uni or z["ticker"] in meine or gross:
            dt = str(((q.get("termine") or {}).get(z["ticker"]) or {}).get("datum") or "")[:10]
            zahlen.append({**z, "desk_termin": dt if dt and dt != z["datum"] else "", "name": uni.get(z["ticker"], ""), "im_universum": z["ticker"] in uni, "meine": z["ticker"] in meine,
                           "wann": {"bmo": "vor US-Eröffnung", "amc": "nach US-Schluss", "dmh": "während des Handels"}.get(z["zeit"], "Zeit offen")})
    zahlen.sort(key=lambda x: (x["datum"], {"bmo": 0, "dmh": 1, "amc": 2}.get(x["zeit"], 3), -(x.get("umsatz_schaetzung") or 0)))
    # erwartete Bewegung der Indizes
    bew = []
    vix = next((p for p in (q.get("regime") or {}).get("punkte", []) if p.get("name") == "VIX"), None)
    for g in q.get("welt") or []:
        for z in g.get("zeilen", []):
            if z.get("name") in ("S&P 500", "Nasdaq-100", "DAX 40") and z.get("verlauf"):
                v = pd.Series(z["verlauf"], dtype=float)
                s = float((v / v.shift(1)).apply(math.log).dropna().tail(20).std())
                bew.append({"name": z["name"], "letzter": z.get("letzter"), "datum": z.get("datum"), "sigma_20t": round(s, 4)})
    if vix and vix.get("wert"):
        bew.insert(0, {"name": "S&P 500 laut VIX", "letzter": None, "datum": vix.get("datum"), "sigma_vix": round(vix["wert"] / 100 / math.sqrt(252), 4), "vix": vix["wert"]})
    # Meldungen seit dem letzten Schluss (aus News & Auswirkung)
    letzter_schluss = (tag - timedelta(days=1))
    while not ist_handelstag(letzter_schluss):
        letzter_schluss -= timedelta(days=1)
    seit = letzter_schluss.isoformat() + " 21:00"
    news = [n for n in ((q.get("news") or {}).get("items") or []) if n.get("kategorie") != "Termin" and str(n.get("zeit", "")) >= seit]
    V = _lies("vorboerse")
    return {"stand_utc": jetzt.strftime("%Y-%m-%d %H:%M"), "tag": tag.isoformat(), "tag_xetra": xetra.isoformat(),
            "letzter_schluss": letzter_schluss.isoformat(), "zeitplan": zeitplan(tag), "us_daten": daten, "zahlen": zahlen[:80],
            "zahlen_abruf": Z["abruf_utc"], "daten_abruf": F["abruf_utc"], "vorboerse": V["rows"], "vorboerse_abruf": V["abruf_utc"],
            "bewegung": bew, "positionen": pos, "kennzahlen": alle_kennzahlen(), "news_seit_schluss": news[:60],
            "ampel": {"farbe": (q.get("regime") or {}).get("ampel"), "punkte": (q.get("regime") or {}).get("punkte", [])}}


def main(argv=None) -> None:
    print(laden())
    u = uebersicht()
    print("Nächster US-Handelstag:", u["tag"], "· Xetra:", u["tag_xetra"])
    for d in u["us_daten"]:
        print(" ", d["datum"], d["zeit_berlin"], d["name"])
    for z in u["zahlen"][:15]:
        print(" ", z["datum"], z["ticker"], z["wann"])
    for p in u["positionen"]:
        print(" ", p["art"], p["ticker"], p.get("stop_sigma"), p.get("p_stop_1t"))


if __name__ == "__main__":
    main(sys.argv[1:])
