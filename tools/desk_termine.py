"""Exakte Termine der Quartalszahlen (07.12.2026) – aus dem Alpha-Vantage-Ergebniskalender statt geschätzt.

    python -m tools.desk_termine plan            # welche Werte eine Sitzung abfragen sollte (höchstens 6)
    python -m tools.desk_termine ingest <datei>  # Antwort von EARNINGS_CALENDAR (CSV-Text) einspielen
    python -m tools.desk_termine zeigen          # Termine der Universumswerte

Quelle: Alpha Vantage EARNINGS_CALENDAR (Gratis-Kontingent, je Abfrage ein Wert, symbol=…, horizon=3month).
Die Abfrage läuft über das Alpha-Vantage-Werkzeug der Sitzung; dieses Modul plant und speichert nur. Weil das Kontingent
klein ist (25/Tag), fragt der Desk nur Werte ab, deren geschätzter Termin in den nächsten 35 Tagen liegt und für die noch
kein exakter Termin vorliegt (bzw. der vorliegende älter als 14 Tage ist).
Ein Versuch mit dem Nasdaq-Kalender (07.12.) wurde verworfen: Die Seite blockiert automatische Abrufe.
**Seit 12.12.2026:** `fetch_finnhub()` (Finnhub-Kalender mit EPS- und Umsatz-Konsens, kostenloser Schlüssel des Nutzers in der
Umgebung) läuft im Tageslauf; `fetch_nasdaq()` liest den Nasdaq-Ergebniskalender (api.nasdaq.com, frei, ohne Anmeldung) für die nächsten
Handelstage – Termin, Zeit, EPS-Konsens und Zahl der Schätzungen – ersetzt die Finnhub-Idee (Nutzer 12.12., kein Konto nötig).
Reihenfolge im Desk (tools/desk_quant.next_earnings): desk/kalender.md (von Hand bestätigt) > Alpha Vantage > Schätzung.
"""
from __future__ import annotations

import argparse
import io
from pathlib import Path

import time

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "termine.csv"
ZEIT = {"pre-market": "vor Börse", "post-market": "nach Börse"}
COLS = ["ticker", "datum", "zeit", "quartal_ende", "eps_konsens", "abgerufen_utc", "quelle"]


def parse_av(csv_text: str, now: str | None = None) -> pd.DataFrame:
    now = now or pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    d = pd.read_csv(io.StringIO(csv_text.strip()))
    if "symbol" not in d.columns or d.empty:
        return pd.DataFrame(columns=COLS)
    return pd.DataFrame({"ticker": d["symbol"].str.upper(), "datum": d["reportDate"], "quartal_ende": d["fiscalDateEnding"],
                         "zeit": d.get("timeOfTheDay", pd.Series([""] * len(d))).map(lambda x: ZEIT.get(x, "unbekannt")),
                         "eps_konsens": pd.to_numeric(d.get("estimate"), errors="coerce"),
                         "abgerufen_utc": now, "quelle": "Alpha Vantage"})[COLS]


NASDAQ = "https://api.nasdaq.com/api/calendar/earnings?date={d}"
NZEIT = {"time-pre-market": "vor Börse", "time-after-hours": "nach Börse"}


def _eps(x) -> float | None:
    x = str(x or "").replace("$", "").replace(",", "").strip()
    if not x or x in ("N/A", "--"):
        return None
    neg = x.startswith("(") and x.endswith(")")
    try:
        v = float(x.strip("()"))
    except ValueError:
        return None
    return -v if neg else v


def parse_nasdaq(js: dict, datum: str, now: str) -> pd.DataFrame:
    rows = ((js or {}).get("data") or {}).get("rows") or []
    q = lambda r: pd.to_datetime(r.get("fiscalQuarterEnding"), format="%b/%Y", errors="coerce")
    return pd.DataFrame([{"ticker": str(r.get("symbol", "")).upper(), "datum": datum, "zeit": NZEIT.get(r.get("time"), "unbekannt"),
                          "quartal_ende": (q(r) + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d") if pd.notna(q(r)) else "",
                          "eps_konsens": _eps(r.get("epsForecast")), "abgerufen_utc": now,
                          "quelle": f"Nasdaq-Kalender ({r.get('noOfEsts') or '?'} Schätzungen, Vorjahr {r.get('lastYearEPS') or '–'})"}
                         for r in rows], columns=COLS)


def fetch_nasdaq(tage: int = 30, out: Path = OUT, get=None, pause: float = 0.4, nur_universum: bool = True) -> dict:
    """Nasdaq-Ergebniskalender für die nächsten `tage` Werktage; nur Universumswerte (Standard)."""
    import time
    import requests
    if get is None:
        # 13.12.2026 deaktiviert: Der Abruf gab sich als Browser aus („Mozilla/5.0“); ob Nasdaq automatisierte Abrufe erlaubt, ist
        # nicht geklärt. Zahlentermine kommen aus Finnhub (Schlüssel freigegeben) und den Firmen-Finanzkalendern. Nur noch mit
        # übergebenem Abrufer (Tests, gespeicherte Antworten) nutzbar.
        return {"übersprungen": "Nasdaq-Abruf deaktiviert (13.12.2026, Zulässigkeit ungeklärt) – Finnhub/IR-Kalender nutzen"}
    now = pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    uni = set(pd.read_csv(ROOT / "desk" / "universe.csv")["ticker"])
    frames, fehler = [], 0
    for d in pd.bdate_range(pd.Timestamp.now().normalize(), periods=tage):
        try:
            r = get(NASDAQ.format(d=d.strftime("%Y-%m-%d")))
            if r.status_code != 200:
                fehler += 1
                continue
            f = parse_nasdaq(r.json(), d.strftime("%Y-%m-%d"), now)
            frames.append(f[f["ticker"].isin(uni)] if nur_universum else f)
        except Exception:
            fehler += 1
        time.sleep(pause)
    new = pd.concat(frames) if frames else pd.DataFrame(columns=COLS)
    st = _merge(new, out)
    return {**st, "tage": tage, "fehler": fehler}


FINNHUB = "https://finnhub.io/api/v1/calendar/earnings?from={a}&to={b}"
FZEIT = {"bmo": "vor Börse", "amc": "nach Börse", "dmh": "während Börse"}


def parse_finnhub(js: dict, now: str) -> pd.DataFrame:
    rows = (js or {}).get("earningsCalendar") or []
    def ume(v):
        return f", Umsatz-Konsens {v / 1e9:.2f} Mrd." if isinstance(v, (int, float)) and v else ""
    return pd.DataFrame([{"ticker": str(r.get("symbol", "")).upper(), "datum": r.get("date"), "zeit": FZEIT.get(r.get("hour"), "unbekannt"),
                          "quartal_ende": f"Q{r.get('quarter')}/{r.get('year')}" if r.get("quarter") else "",
                          "eps_konsens": r.get("epsEstimate"), "abgerufen_utc": now,
                          "quelle": "Finnhub" + ume(r.get("revenueEstimate"))} for r in rows if r.get("date")], columns=COLS)


def fetch_finnhub(tage: int = 45, out: Path = OUT, get=None) -> dict:
    """Finnhub-Ergebniskalender (kostenloser Schlüssel des Nutzers, 12.12.2026; der Schlüssel liegt nur in der Umgebung und
    wird vom Proxy eingesetzt – dieser Code sendet keinen). Ein Abruf für `tage` Kalendertage, nur Universumswerte."""
    import requests
    get = get or (lambda u: requests.get(u, timeout=60))
    now = pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    a = pd.Timestamp.now().normalize()
    r = get(FINNHUB.format(a=a.strftime("%Y-%m-%d"), b=(a + pd.Timedelta(days=tage)).strftime("%Y-%m-%d")))
    if r.status_code != 200:
        return {"fehler": f"HTTP {r.status_code}"}
    uni = set(pd.read_csv(ROOT / "desk" / "universe.csv")["ticker"])
    new = parse_finnhub(r.json(), now)
    new = new[new["ticker"].isin(uni)]
    return {**_merge(new, out), "tage": tage}


ADR_MAP = ROOT / "desk" / "adr_map.csv"


def fetch_finnhub_adr(tage: int = 150, out: Path = OUT, get=None, max_werte: int = 40, alter_tage: int = 7,
                      pause: float = 1.1, karte: Path = ADR_MAP) -> dict:
    """Zahlentermine europäischer Werte über ihr US-Kürzel (ADR/OTC), seit 17.12.2026. Finnhub kostenlos liefert den
    Kalender je Symbol nur für US-Kürzel (EU-Börsenkürzel → HTTP 403). Die Zuordnung in desk/adr_map.csv ist je Paar über
    das Finnhub-Firmenprofil geprüft. Termine sind SEKUNDÄR (gleiche Firma, US-Notiz) – vor einer Idee auf der IR-Seite
    bestätigen. Je Lauf höchstens `max_werte` Werte, deren letzter Abruf älter als `alter_tage` ist (Kontingent schonen)."""
    from tools import desk_finnhub as F
    if not karte.exists():
        return {"fehler": "keine ADR-Zuordnung"}
    m = pd.read_csv(karte)
    now = pd.Timestamp.now("UTC")
    alt = {}
    if out.exists():
        d = pd.read_csv(out)
        d = d[d["quelle"].astype(str).str.startswith("Finnhub (ADR")]
        alt = d.groupby("ticker")["abgerufen_utc"].max().to_dict()
    def faellig(t):
        a = alt.get(t)
        return a is None or (now - pd.Timestamp(a)) > pd.Timedelta(days=alter_tage)
    m = m[m["ticker"].map(faellig)]
    m = m.assign(_a=m["ticker"].map(lambda t: alt.get(t, ""))).sort_values("_a").head(max_werte)
    a = now.tz_localize(None).normalize()
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    rows, fehler, leer = [], [], []
    for i, (t, adr) in enumerate(zip(m["ticker"], m["adr"])):
        try:
            js = F._get("calendar/earnings", {"symbol": adr, "from": a.strftime("%Y-%m-%d"),
                                              "to": (a + pd.Timedelta(days=tage)).strftime("%Y-%m-%d")}, get)
        except RuntimeError as e:
            fehler.append(f"{t}: {e}")
            if "Kontingent" in str(e):
                break
            continue
        df = parse_finnhub(js, stamp)        # Einzelabfrage: Finnhub liefert oft die Zeilen der Heimatnotiz (z. B. SAP.DE)
        if not len(df):
            leer.append(t)
        geliefert = "/".join(sorted(df["ticker"].unique()))
        df = df.assign(ticker=t, quelle=f"Finnhub (ADR {adr}" + (f" → {geliefert}" if geliefert and geliefert != str(adr).upper() else "")
                       + "), sekundär")
        rows.append(df)
        if pause and get is None and i < len(m) - 1:
            time.sleep(pause)
    new = pd.concat(rows) if rows else pd.DataFrame(columns=COLS)
    res = _merge(new, out) if len(new) else {"eingespielt": 0, "werte": []}
    return {**res, "abgefragt": len(m), "ohne_termin": leer, "fehler": fehler[:5]}


def _merge(new: pd.DataFrame, out: Path) -> dict:
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=COLS)
    heute = pd.Timestamp.now("UTC").strftime("%Y-%m-%d")
    old = old[~(old["ticker"].isin(new["ticker"]) & (old["datum"] >= heute))]
    allr = pd.concat([old, new]).drop_duplicates(["ticker", "datum"], keep="last").sort_values(["datum", "ticker"])
    out.parent.mkdir(parents=True, exist_ok=True)
    allr.to_csv(out, index=False)
    return {"eingespielt": len(new), "werte": sorted(new["ticker"].unique().tolist())}


def ingest(csv_text: str, out: Path = OUT) -> dict:
    new = parse_av(csv_text)
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=COLS)
    # künftige Termine eines abgefragten Werts ersetzen (Termine verschieben sich), vergangene behalten
    heute = pd.Timestamp.now("UTC").strftime("%Y-%m-%d")
    old = old[~(old["ticker"].isin(new["ticker"]) & (old["datum"] >= heute))]
    allr = pd.concat([old, new]).drop_duplicates(["ticker", "datum"], keep="last").sort_values(["datum", "ticker"])
    out.parent.mkdir(parents=True, exist_ok=True)
    allr.to_csv(out, index=False)
    return {"eingespielt": len(new), "werte": sorted(new["ticker"].unique().tolist())}


def upcoming(path: Path = OUT, today=None) -> dict:
    """Je Ticker der nächste Termin ab heute: {ticker: {datum, zeit, eps_konsens, abgerufen_utc}}."""
    if not path.exists():
        return {}
    d = pd.read_csv(path)
    today = (pd.Timestamp(today) if today is not None else pd.Timestamp.now()).strftime("%Y-%m-%d")
    d = d[d["datum"] >= today].sort_values("datum").drop_duplicates("ticker")
    return {r["ticker"]: {k: (None if pd.isna(r.get(k)) else r.get(k)) for k in ("datum", "zeit", "eps_konsens", "abgerufen_utc", "quelle")}
            for r in d.to_dict("records")}


def plan(n: int = 6, today=None) -> list[tuple[str, str]]:
    """Werte, deren Termin abgefragt werden sollte: geschätzt in ≤ 35 Tagen und kein frischer exakter Termin."""
    from tools import desk_quant as Q
    td = pd.Timestamp(today) if today is not None else pd.Timestamp.now()
    have = upcoming(today=td)
    uni = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
    us = set(uni.loc[(uni["markt"] == "US") & (uni["status"] == "aktiv"), "ticker"])
    kal = Q.earnings_dates()
    todo = []
    for t, d in sorted(Q.next_earnings_estimate(today=td).items(), key=lambda x: x[1]):
        if t not in us or t in kal or pd.Timestamp(d) > td + pd.Timedelta(days=35):
            continue
        h = have.get(t)
        if h and pd.Timestamp(h["abgerufen_utc"]).tz_localize(None) > td - pd.Timedelta(days=14):
            continue
        todo.append((t, f"geschätzt ≈ {d}"))
    return todo[:n]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("befehl", choices=["plan", "ingest", "zeigen"])
    ap.add_argument("datei", nargs="?")
    a = ap.parse_args(argv)
    if a.befehl == "plan":
        for t, why in plan():
            print(f"- {t}: {why} → EARNINGS_CALENDAR symbol={t} horizon=3month")
    elif a.befehl == "ingest":
        print(ingest(Path(a.datei).read_text(encoding="utf-8")))
    else:
        for t, v in sorted(upcoming().items(), key=lambda x: x[1]["datum"]):
            print(f"{v['datum']} {v['zeit']:>10}  {t:6} EPS-Konsens {v['eps_konsens']}")


if __name__ == "__main__":
    main()
