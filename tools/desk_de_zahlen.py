"""Jahreszahlen deutscher Universumswerte (19.12.2026) – Ergänzung zu tools/desk_esef.py.

Warum: filings.xbrl.org führt keine deutschen ESEF-Berichte (Entities vorhanden, 0 Berichte). Das Unternehmensregister /
der Bundesanzeiger haben keine dokumentierte Schnittstelle (Desk-Entscheidung 07.12.2026: keine Automatisierung).

Quellen, in dieser Reihenfolge:
1. **Primär – SEC EDGAR companyfacts** (data.sec.gov, frei, offener User-Agent): DAX-Werte, die bei der SEC einen 20-F mit
   IFRS-XBRL einreichen (SAP, Deutsche Bank, Fresenius Medical Care). Nur Geschäftsjahres-Fakten (fp=FY, Form 20-F,
   Dauer ≈ 12 Monate) bzw. Stichtagswerte aus dem 20-F; bei mehreren Meldungen derselben Periode gilt die neueste.
2. **Sekundär – Yahoo Finance Fundamentals-Zeitreihen** (seit 19.12. abends auch Schweiz und Europa-Werte ohne ESEF-Treffer) (query1.finance.yahoo.com, inoffizielle Schnittstelle wie bei den
   Kursen, offener Desk-User-Agent, ≥ 1,5 s Abstand): für alle übrigen Werte ohne ESEF- und ohne SEC-Daten. Die Werte sind
   von einem Datenanbieter vereinheitlicht (z. B. „Operating Income“ nach eigener Definition) – in der App als Sekundärquelle
   gekennzeichnet. Wie gut sie sind, misst `abgleich()`: Yahoo gegen ESEF/SEC bei allen Werten, die beides haben.

Ausgabe:
- data/desk/de_zahlen/kennzahlen.csv – gleiche Spalten wie data/desk/esef/kennzahlen.csv plus `quelle` (sec_20f | yahoo);
  `lei` leer. Je Ticker nur eine Quelle (SEC vor Yahoo).
- data/desk/de_zahlen/abgleich.csv – ticker, periode_ende, kennzahl, primaer, primaer_quelle, yahoo, abweichung_pct.

CLI: python -m tools.desk_de_zahlen [--ticker SAP.DE ...] [--ohne-abgleich]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
import urllib.parse
from pathlib import Path

from tools import desk_esef as ESEF

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "de_zahlen"
KZ_CSV = OUT / "kennzahlen.csv"
ABGL_CSV = OUT / "abgleich.csv"
UA = {"User-Agent": "AnalystDesk research-bot@example.org"}
FELDER = ESEF.KZ_FELDER + ["quelle"]
ABGL_FELDER = ["ticker", "periode_ende", "kennzahl", "primaer", "primaer_quelle", "yahoo", "abweichung_pct"]

# DAX-Werte mit 20-F + IFRS-XBRL bei der SEC (CIK aus www.sec.gov/files/company_tickers.json, geprüft 19.12.2026)
SEC_CIK = {"SAP.DE": 1000184, "DBK.DE": 1159508, "FME.DE": 1333141}
SEC_FLUSS = {"Revenue": "umsatz", "ProfitLossFromOperatingActivities": "operatives_ergebnis", "ProfitLoss": "jahresergebnis",
             "ProfitLossAttributableToOwnersOfParent": "ergebnis_aktionaere",
             "CashFlowsFromUsedInOperatingActivities": "operativer_cashflow"}
SEC_STICHTAG = {"Equity": "eigenkapital", "EquityAttributableToOwnersOfParent": "eigenkapital_aktionaere",
                "CashAndCashEquivalents": "zahlungsmittel", "LongtermBorrowings": "finanzschulden_langfristig"}

YAHOO = "https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{s}"
# Yahoo-Feld → Desk-Kennzahl. OperatingRevenue nur als Ersatz, wenn TotalRevenue fehlt (z. B. Siemens).
Y_FLUSS = {"TotalRevenue": "umsatz", "OperatingRevenue": "umsatz_ersatz", "OperatingIncome": "operatives_ergebnis",
           "NetIncomeIncludingNoncontrollingInterests": "jahresergebnis", "NetIncomeCommonStockholders": "ergebnis_aktionaere",
           "OperatingCashFlow": "operativer_cashflow"}
Y_STICHTAG = {"TotalEquityGrossMinorityInterest": "eigenkapital", "StockholdersEquity": "eigenkapital_aktionaere",
              "CashAndCashEquivalents": "zahlungsmittel", "LongTermDebt": "finanzschulden_langfristig"}
ABSTAND_Y = 1.5


def _get(url: str, session=None) -> dict:
    import requests
    s = session or requests
    for i in range(4):
        try:
            r = s.get(url, headers=UA, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503):
                time.sleep(5 * 2 ** i)
                continue
            raise RuntimeError(f"HTTP {r.status_code} für {url}")
        except (ValueError, OSError) as e:
            if i == 3:
                raise RuntimeError(str(e)[:200])
            time.sleep(5 * 2 ** i)
    raise RuntimeError(f"keine Antwort: {url}")


# ---------------------------------------------------------------- SEC (primär)
def sec_zeilen(ticker: str, facts: dict, cik: int, abgerufen: str) -> list[dict]:
    i = (facts.get("facts") or {}).get("ifrs-full") or {}
    beste: dict[tuple, dict] = {}
    for konzept, name in {**SEC_FLUSS, **SEC_STICHTAG}.items():
        fluss = konzept in SEC_FLUSS
        for einheit, werte in ((i.get(konzept) or {}).get("units") or {}).items():
            if len(einheit) != 3:
                continue
            for x in werte:
                if not str(x.get("form", "")).startswith("20-F"):
                    continue
                if fluss:
                    if not x.get("start"):
                        continue
                    tage = (dt.date.fromisoformat(x["end"]) - dt.date.fromisoformat(x["start"])).days
                    if not 350 <= tage <= 380:
                        continue
                elif x.get("start"):
                    continue
                key = (name, x["end"], einheit)
                if key not in beste or str(x.get("filed")) > str(beste[key]["filed"]):
                    beste[key] = dict(x, _einheit=einheit)
    out = []
    for (name, ende, einheit), x in beste.items():
        accn = str(x.get("accn", ""))
        out.append({"ticker": ticker, "lei": "", "periode_ende": ende, "dauer": "12M" if name in SEC_FLUSS.values() else "stichtag",
                    "kennzahl": name, "wert": _zahl(x["val"]), "waehrung": einheit,
                    "quelle_url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{accn.replace('-', '')}/" if accn else
                    f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json",
                    "abgerufen_utc": abgerufen, "decimals": "", "quelle": "sec_20f"})
    return out


def _zahl(v) -> str:
    f = float(v)
    return str(int(f)) if f == int(f) else repr(f)


# ---------------------------------------------------------------- Yahoo (sekundär)
def yahoo_url(sym: str, start: str = "2019-01-01", ende: dt.date | None = None) -> str:
    p1 = int(dt.datetime.fromisoformat(start).replace(tzinfo=dt.timezone.utc).timestamp())
    p2 = int(dt.datetime.combine(ende or dt.date.today() + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp())
    typen = [f"{p}{k}" for p in ("annual", "quarterly") for k in {**Y_FLUSS, **Y_STICHTAG}]
    q = {"symbol": sym, "type": ",".join(typen), "period1": p1, "period2": p2}
    return YAHOO.format(s=urllib.parse.quote(sym)) + "?" + urllib.parse.urlencode(q)


def yahoo_zeilen(ticker: str, doc: dict, abgerufen: str) -> list[dict]:
    res = ((doc.get("timeseries") or {}).get("result")) or []
    roh: dict[tuple, dict] = {}
    for r in res:
        typ = ((r.get("meta") or {}).get("type") or [""])[0]
        for p, dauer in (("annual", "12M"), ("quarterly", "3M")):
            if not typ.startswith(p):
                continue
            feld = typ[len(p):]
            name = Y_FLUSS.get(feld) or Y_STICHTAG.get(feld)
            if not name:
                continue
            stichtag = feld in Y_STICHTAG
            for x in r.get(typ) or []:
                if not x or (x.get("reportedValue") or {}).get("raw") is None:
                    continue
                d = "stichtag" if stichtag else dauer
                roh[(name, x["asOfDate"], d)] = {"ticker": ticker, "lei": "", "periode_ende": x["asOfDate"], "dauer": d,
                                                 "kennzahl": name, "wert": _zahl(x["reportedValue"]["raw"]),
                                                 "waehrung": x.get("currencyCode") or "", "quelle_url":
                                                 f"https://finance.yahoo.com/quote/{urllib.parse.quote(ticker)}/financials",
                                                 "abgerufen_utc": abgerufen, "decimals": "", "quelle": "yahoo"}
    # Umsatz-Ersatz nur, wo TotalRevenue für dieselbe Periode fehlt
    out = []
    for (name, pe, d), z in roh.items():
        if name == "umsatz_ersatz":
            if ("umsatz", pe, d) in roh:
                continue
            z = dict(z, kennzahl="umsatz")
        out.append(z)
    return out


# ---------------------------------------------------------------- Abgleich Yahoo ↔ Primärquelle
VERGLEICH = ("umsatz", "operatives_ergebnis", "jahresergebnis", "operativer_cashflow", "eigenkapital")


def abgleich(primaer: list[dict], yahoo: list[dict]) -> list[dict]:
    y = {(r["ticker"], r["periode_ende"], r["kennzahl"]): r for r in yahoo if r["dauer"] in ("12M", "stichtag")}
    out = []
    for r in primaer:
        if r["kennzahl"] not in VERGLEICH or r["dauer"] not in ("12M", "stichtag"):
            continue
        g = y.get((r["ticker"], r["periode_ende"], r["kennzahl"]))
        if not g or g["waehrung"] != r["waehrung"]:
            continue
        p, w = float(r["wert"]), float(g["wert"])
        out.append({"ticker": r["ticker"], "periode_ende": r["periode_ende"], "kennzahl": r["kennzahl"], "primaer": r["wert"],
                    "primaer_quelle": r.get("quelle") or "esef", "yahoo": g["wert"],
                    "abweichung_pct": f"{(w / p - 1) * 100:.2f}" if p else ""})
    return out


def abgleich_kurz(zeilen: list[dict]) -> dict:
    """Je Kennzahl: Anzahl Vergleiche und Anteil mit |Abweichung| ≤ 1 %."""
    k: dict[str, list[float]] = {}
    for z in zeilen:
        if z["abweichung_pct"] != "":
            k.setdefault(z["kennzahl"], []).append(abs(float(z["abweichung_pct"])))
    return {n: {"n": len(v), "gleich_1pct": round(sum(1 for a in v if a <= 1) / len(v), 3)} for n, v in k.items()}


# ---------------------------------------------------------------- Ablauf
def xetra_werte() -> list[str]:
    """Seit 19.12.2026 abends: alle Europa-Werte (XETRA, EU, EUROPA) – Werte mit ESEF-Daten fallen in lauf() heraus, also
    die deutschen Werte, die Schweizer Werte (.SW, kein ESEF) und Firmen ohne LEI-Treffer (z. B. Air Liquide)."""
    return [w["ticker"] for w in ESEF.lies_europa()]


def lauf(ticker: list[str] | None = None, mit_abgleich: bool = True, verbose: bool = False) -> dict:
    import requests
    s = requests.Session()
    jetzt = ESEF.jetzt_utc()
    esef_daten = {r["ticker"] for r in ESEF.lies_csv(ESEF.KZ_CSV)}
    ziele = [t for t in (ticker or xetra_werte()) if t not in esef_daten]
    zeilen, fehler, yahoo_alle = [], {}, []
    for t in ziele:
        try:
            if t in SEC_CIK:
                cik = SEC_CIK[t]
                z = sec_zeilen(t, _get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", s), cik, jetzt)
                time.sleep(0.5)
            else:
                z = yahoo_zeilen(t, _get(yahoo_url(t), s), jetzt)
                yahoo_alle += z
                time.sleep(ABSTAND_Y)
        except Exception as e:  # einzelner Wert darf scheitern
            fehler[t], z = str(e)[:200], []
        zeilen += z
        if verbose:
            print(f"{t}: {len(z)} Zeilen ({'SEC' if t in SEC_CIK else 'Yahoo'})", flush=True)
    alt = [r for r in ESEF.lies_csv(KZ_CSV) if r["ticker"] not in set(ziele)] if KZ_CSV.exists() else []
    OUT.mkdir(parents=True, exist_ok=True)
    ESEF.schreib_csv(KZ_CSV, FELDER, sorted(alt + zeilen, key=lambda r: (r["ticker"], r["kennzahl"], r["periode_ende"], r["dauer"])))
    erg = {"werte": len(ziele), "mit_daten": sorted({r["ticker"] for r in zeilen}), "fehler": fehler, "zeilen": len(zeilen)}
    if mit_abgleich:
        # Yahoo zusätzlich für alle Werte mit Primärdaten (ESEF + SEC) holen – nur zum Messen, nicht für die App
        primaer = [dict(r, quelle="esef") for r in ESEF.lies_csv(ESEF.KZ_CSV)] + [r for r in zeilen if r["quelle"] == "sec_20f"]
        y = []
        for t in sorted({r["ticker"] for r in primaer}):
            try:
                y += yahoo_zeilen(t, _get(yahoo_url(t), s), jetzt)
            except Exception as e:
                fehler[t] = "Abgleich: " + str(e)[:150]
            time.sleep(ABSTAND_Y)
        ab = abgleich(primaer, y)
        ESEF.schreib_csv(ABGL_CSV, ABGL_FELDER, sorted(ab, key=lambda r: (r["ticker"], r["kennzahl"], r["periode_ende"])))
        erg["abgleich"] = abgleich_kurz(ab)
    return erg


def app_daten() -> dict:
    """Wie desk_esef.app_daten, je Ticker zusätzlich `quelle` (sec_20f | yahoo)."""
    if not KZ_CSV.exists():
        return {}
    zeilen = ESEF.lies_csv(KZ_CSV)
    q = {r["ticker"]: r["quelle"] for r in zeilen}
    d = ESEF.app_daten(KZ_CSV)
    for t, x in d.items():
        x["quelle"] = q.get(t)
        x.pop("lei", None)
    return d


def abgleich_stand() -> dict:
    """Kurzfassung des letzten Abgleichs für die App (aus abgleich.csv)."""
    return abgleich_kurz(ESEF.lies_csv(ABGL_CSV)) if ABGL_CSV.exists() else {}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Jahreszahlen deutscher Werte: SEC 20-F (primär), Yahoo (sekundär)")
    ap.add_argument("--ticker", nargs="*")
    ap.add_argument("--ohne-abgleich", action="store_true")
    a = ap.parse_args(argv)
    erg = lauf(a.ticker, not a.ohne_abgleich, verbose=True)
    print(json.dumps(erg, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
