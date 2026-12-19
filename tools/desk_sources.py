"""Freie Datensammler des Desks (ohne Schlüssel, ohne Kosten) – FIRMA §4/§5, eingeführt 06.12.2026.

    python -m tools.desk_sources macro          # FRED-Makroreihen → data/desk/macro/<ID>.csv
    python -m tools.desk_sources insider        # SEC Form 4 (US-Universum, 120 Tage) → data/desk/insider/form4.csv
    python -m tools.desk_sources fundamentals   # SEC XBRL (Umsatz, Gewinn, Cashflow je Quartal) → data/desk/fundamentals.csv
    python -m tools.desk_sources all

Quellen (Primärquellen, frei): FRED (Federal Reserve Bank of St. Louis, fredgraph.csv) und SEC EDGAR (data.sec.gov,
www.sec.gov/Archives). Netzwerk: Cloud-Umgebung „analyst-desk“ (Hosts fred.stlouisfed.org, www.sec.gov, data.sec.gov).
SEC-Regeln: ≤ 10 Anfragen/s, User-Agent mit Kontakt – der Desk nutzt einen allgemeinen Kennnamen (keine persönlichen Daten).
Alle Sammler arbeiten inkrementell: Bekanntes bleibt, Neues kommt dazu. Fehler einer Quelle stoppen die anderen nicht.
Kurse (Tageskerzen): seit 06.12.2026 spät aus Yahoo Finance (`fetch_prices`, Nutzer-Entscheidung; inoffizielle, aber frei
erreichbare Schnittstelle ohne Schlüssel – kann ausfallen). Alpha Vantage bleibt Gegenprobe und Ersatz. Stooq ist aus der Cloud
nicht nutzbar (Browser-Prüfung), Nasdaq antwortet ohne Browser-Kennung nicht (wird nicht vorgetäuscht).
"""
from __future__ import annotations

import argparse
import io
import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
UA = {"User-Agent": "AnalystDesk research-bot@example.org", "Accept-Encoding": "gzip, deflate"}

# FRED-Reihen: ID → (Name, Einheit, Gruppe). Täglich/wöchentlich/monatlich, alle frei.
FRED = {
    "SP500": ("S&P 500 (Index)", "Punkte", "Aktien"),
    "NASDAQCOM": ("Nasdaq Composite", "Punkte", "Aktien"),
    "VIXCLS": ("VIX (Volatilität S&P 500)", "Punkte", "Risiko"),
    "BAMLH0A0HYM2": ("High-Yield-Risikoaufschlag (ICE BofA)", "%", "Risiko"),
    "DGS2": ("US-Rendite 2 Jahre", "%", "Zinsen"),
    "DGS10": ("US-Rendite 10 Jahre", "%", "Zinsen"),
    "T10Y2Y": ("Zinskurve 10J–2J", "%-Punkte", "Zinsen"),
    "DFF": ("Fed Funds (effektiv)", "%", "Zinsen"),
    "T10YIE": ("Inflationserwartung 10J (Breakeven)", "%", "Inflation"),
    "DTWEXBGS": ("US-Dollar (handelsgewichtet, breit)", "Index", "Währung"),
    "DEXUSEU": ("EUR/USD", "USD je EUR", "Währung"),
    "DEXUSUK": ("GBP/USD", "USD je GBP", "Währung"),          # 13.12.2026: Europa außerhalb Euro (Umrechnung Papierdepot/Ordervorschau)
    "DEXSZUS": ("USD/CHF", "CHF je USD", "Währung"),
    "DEXSDUS": ("USD/SEK", "SEK je USD", "Währung"),
    "DEXDNUS": ("USD/DKK", "DKK je USD", "Währung"),
    "DEXNOUS": ("USD/NOK", "NOK je USD", "Währung"),
    "DCOILWTICO": ("Rohöl WTI", "USD/Barrel", "Rohstoffe"),
    "ICSA": ("Erstanträge Arbeitslosenhilfe (wöchentlich)", "Anzahl", "Konjunktur"),
    "UNRATE": ("Arbeitslosenquote", "%", "Konjunktur"),
    "CPIAUCSL": ("Verbraucherpreise (CPI, Index)", "Index", "Inflation"),
    # ergänzt 06.12.2026 (Evaluations-Ausbau): Finanzierungsbedingungen, Investment-Grade-Aufschlag, Geldmarkt, Stimmung
    "NFCI": ("Finanzierungsbedingungen (Chicago Fed NFCI, wöchentlich)", "Index", "Risiko"),
    "BAMLC0A0CM": ("Investment-Grade-Risikoaufschlag (ICE BofA)", "%", "Risiko"),
    "DTB3": ("US-Schatzwechsel 3 Monate", "%", "Zinsen"),
    "UMCSENT": ("Verbraucherstimmung (Uni Michigan)", "Index", "Konjunktur"),
    # ergänzt 12.12.2026 (Wirtschaftskalender Ist-Werte): Beschäftigung außerhalb der Landwirtschaft, Kerninflation
    "PAYEMS": ("Beschäftigte außerhalb der Landwirtschaft (Tsd.)", "Tsd.", "Konjunktur"),
    "CPILFESL": ("Kern-Verbraucherpreise (CPI ohne Energie/Nahrung, Index)", "Index", "Inflation"),
}
FRED_START = "2015-01-01"


def _get(url: str, tries: int = 3, timeout: int = 60) -> requests.Response:
    for k in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=timeout)
            if r.status_code == 200:
                return r
            if r.status_code in (403, 404):
                r.raise_for_status()
        except requests.RequestException:
            if k == tries - 1:
                raise
        time.sleep(1.5 * (k + 1))
    r.raise_for_status()
    return r


# ---------------------------------------------------------------- FRED
def fetch_macro(out: Path = DATA / "macro") -> dict:
    out.mkdir(parents=True, exist_ok=True)
    done = {}
    for sid in FRED:
        try:
            r = _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={FRED_START}")
            d = pd.read_csv(io.StringIO(r.text))
            d.columns = ["date", "value"]
            d["value"] = pd.to_numeric(d["value"], errors="coerce")
            d = d.dropna()
            p = out / f"{sid}.csv"
            if p.exists():  # Bekanntes behalten (Revisionen der Quelle überschreiben nur gleiche Tage)
                old = pd.read_csv(p)
                d = pd.concat([old[~old["date"].isin(d["date"])], d]).sort_values("date")
            d.to_csv(p, index=False)
            done[sid] = (len(d), str(d["date"].iloc[-1]))
        except Exception as e:  # eine Reihe darf die anderen nicht stoppen
            done[sid] = ("fehler", str(e)[:80])
    return done


def load_macro(sid: str, base: Path = DATA / "macro") -> pd.Series | None:
    p = base / f"{sid}.csv"
    if not p.exists():
        return None
    d = pd.read_csv(p)
    return pd.Series(d["value"].to_numpy(float), index=pd.to_datetime(d["date"]), name=sid)


# ---------------------------------------------------------------- SEC
def cik_map(cache: Path = DATA / "sec" / "company_tickers.json") -> dict:
    cache.parent.mkdir(parents=True, exist_ok=True)
    if not cache.exists() or time.time() - cache.stat().st_mtime > 7 * 86400:
        cache.write_text(_get("https://www.sec.gov/files/company_tickers.json").text, encoding="utf-8")
    j = json.loads(cache.read_text(encoding="utf-8"))
    return {v["ticker"].upper(): int(v["cik_str"]) for v in j.values()}


def us_tickers(universe: Path = ROOT / "desk" / "universe.csv") -> list[str]:
    u = pd.read_csv(universe)
    return u[(u["markt"] == "US") & (u["status"] == "aktiv")]["ticker"].tolist()


def _txt(node, path):
    x = node.find(path)
    return (x.text or "").strip() if x is not None and x.text else ""


def parse_form4(xml: str) -> list[dict]:
    """Nicht-derivative Transaktionen eines Form-4-XML (Code, Datum, Stück, Preis, Insider, Rolle, 10b5-1-Hinweis)."""
    xml = re.sub(r"\sxmlns(:\w+)?=\"[^\"]+\"", "", xml, count=5)
    root = ET.fromstring(xml)
    owners, roles, ocik = [], [], []
    for ro in root.findall("reportingOwner"):
        owners.append(_txt(ro, "reportingOwnerId/rptOwnerName"))
        ocik.append(_txt(ro, "reportingOwnerId/rptOwnerCik").lstrip("0"))
        rel = ro.find("reportingOwnerRelationship")
        r = []
        if rel is not None:
            if _txt(rel, "isDirector") in ("1", "true"):
                r.append("Director")
            if _txt(rel, "isOfficer") in ("1", "true"):
                r.append(_txt(rel, "officerTitle") or "Officer")
            if _txt(rel, "isTenPercentOwner") in ("1", "true"):
                r.append("10%-Eigner")
        roles.append("/".join(r))
    issuer = _txt(root, "issuer/issuerCik").lstrip("0")
    plan = "10b5-1" in xml or _txt(root, "aff10b5One") in ("1", "true")
    out = []
    for t in root.findall("nonDerivativeTable/nonDerivativeTransaction"):
        code = _txt(t, "transactionCoding/transactionCode")
        try:
            sh = float(_txt(t, "transactionAmounts/transactionShares/value") or 0)
            px = float(_txt(t, "transactionAmounts/transactionPricePerShare/value") or 0)
        except ValueError:
            continue
        out.append({"trade_date": _txt(t, "transactionDate/value")[:10], "code": code,
                    "ad": _txt(t, "transactionAmounts/transactionAcquiredDisposedCode/value"),
                    "shares": sh, "price": px, "value_usd": round(sh * px, 2),
                    "issuer_cik": issuer, "owner_cik": (lambda c: c[0] if len(c) == 1 else "")(sorted({x for x in ocik if x})), "insider": "; ".join(owners), "role": "; ".join(x for x in roles if x), "plan_10b5_1": plan})
    return out


def fetch_insider(days: int = 120, out: Path = DATA / "insider" / "form4.csv", tickers: list[str] | None = None,
                  limit_per_ticker: int = 60) -> dict:
    """Form-4-Meldungen der letzten `days` Tage für das US-Universum; bereits gelesene Meldungen werden übersprungen."""
    out.parent.mkdir(parents=True, exist_ok=True)
    old = pd.read_csv(out, dtype={"accession": str}) if out.exists() else pd.DataFrame()
    seen = set(old["accession"]) if len(old) else set()
    seen_path = out.parent / "gelesen.txt"   # auch Meldungen ohne Transaktion merken
    if seen_path.exists():
        seen |= set(seen_path.read_text().split())
    cmap = cik_map()
    since = (pd.Timestamp.now() - pd.Timedelta(days=days)).strftime("%Y-%m-%d")
    rows, newseen, stat = [], [], {}
    for tk in tickers or us_tickers():
        cik = cmap.get(tk.upper().replace(".", "-")) or cmap.get(tk.upper())
        if not cik:
            stat[tk] = "kein CIK"
            continue
        try:
            sub = _get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
            time.sleep(0.12)
        except Exception as e:
            stat[tk] = f"fehler {str(e)[:40]}"
            continue
        rec = sub.get("filings", {}).get("recent", {})
        n = 0
        for form, acc, fdate, doc in zip(rec.get("form", []), rec.get("accessionNumber", []),
                                         rec.get("filingDate", []), rec.get("primaryDocument", [])):
            if form != "4" or fdate < since or acc in seen or n >= limit_per_ticker:
                continue
            n += 1
            raw = doc.split("/")[-1]
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{raw}"
            try:
                tx = parse_form4(_get(url).text)
            except Exception:
                tx = []
            time.sleep(0.12)
            newseen.append(acc)
            for t in tx:
                if t.pop("issuer_cik") != str(cik):   # Meldungen, in denen die Firma selbst Käuferin anderer Aktien ist
                    continue
                rows.append({"ticker": tk, "filed": fdate, "accession": acc, **t, "url": url})
        stat[tk] = n
    new = pd.DataFrame(rows)
    allr = pd.concat([old, new], ignore_index=True) if len(old) else new
    if len(allr):
        allr = allr.sort_values(["filed", "ticker"]).reset_index(drop=True)
        allr.to_csv(out, index=False)
    with seen_path.open("a") as f:
        f.writelines(a + "\n" for a in newseen)
    return {"neue_meldungen": len(newseen), "neue_transaktionen": len(new), "gesamt": len(allr), "je_ticker": stat}


def fetch_earnings_8k(out: Path = DATA / "earnings_8k.csv", tickers: list[str] | None = None) -> dict:
    """Ergebnis-Meldungen (8-K mit Item 2.02 „Results of Operations“) aus SEC EDGAR: Zeitpunkt der Annahme (UTC) je
    Meldung. Grundlage für das Earnings-Reaktionsmodul und die Schätzung des nächsten Termins (≈ +91 Tage, nur Hinweis)."""
    cmap = cik_map()
    rows, stat = [], {}
    for tk in tickers or us_tickers():
        cik = cmap.get(tk.upper())
        if not cik:
            stat[tk] = "kein CIK"
            continue
        try:
            rec = _get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]["recent"]
        except Exception as e:
            stat[tk] = f"fehler {str(e)[:40]}"
            continue
        n = 0
        for form, items, acc, acc_t, doc in zip(rec["form"], rec["items"], rec["accessionNumber"],
                                                rec["acceptanceDateTime"], rec["primaryDocument"]):
            if form in ("8-K", "8-K/A") and "2.02" in str(items).split(","):
                rows.append({"ticker": tk, "accepted_utc": acc_t[:19] + "Z", "form": form, "items": items,
                             "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"})
                n += 1
        stat[tk] = n
        time.sleep(0.12)
    if rows:
        new = pd.DataFrame(rows)
        if out.exists():
            old = pd.read_csv(out)
            new = pd.concat([old, new]).drop_duplicates("url", keep="last")
        new.sort_values(["ticker", "accepted_utc"]).to_csv(out, index=False)
    return stat


# Europa über SEC 6-K (seit 08.12.2026): DAX-Werte mit US-Notierung melden Quartalszahlen als 6-K. Universum-Ticker → US-Kürzel.
SEC_6K = {"SAP.DE": "SAP", "FME.DE": "FMS", "QIA.DE": "QGEN"}
_RES_6K = re.compile(r"(?i)(first|second|third|fourth|q[1-4]|half[- ]year|full[- ]year|quarter|nine[- ]months?|interim)"
                     r"[^.]{0,120}?(results|financial results|figures|earnings|report|statement)")
_RES_6K_B = re.compile(r"(?i)(results|figures|earnings)[^.]{0,80}?(quarter|q[1-4]|nine[- ]months?|half[- ]year|full[- ]year)")
_DATUM_6K = re.compile(r"On (January|February|March|April|May|June|July|August|September|October|November|December) "
                       r"(\d{1,2}), (\d{4}),? [^.]{0,80}?(filed|published|announced|released|issued)")
_MONATE = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                       "September", "October", "November", "December"], 1)}


def release_date_6k(text: str) -> str | None:
    """Tatsächliches Veröffentlichungsdatum, wenn der 6-K-Text es nennt („On October 23, 2026, SAP SE … filed …“).
    SAP reicht die Quartalsmitteilung erst Tage später bei der SEC ein – das SEC-Datum ist dann nur obere Grenze."""
    m = _DATUM_6K.search(re.sub(r"\s+", " ", text)[:4000])
    return f"{m.group(3)}-{_MONATE[m.group(1)]:02d}-{int(m.group(2)):02d}" if m else None


_NICHT_6K = re.compile(r"(?i)annual general meeting|share buyback|voting rights|director.? dealing|appointment|"
                       r"capital markets day|notification of major holdings")


def is_results_6k(text: str) -> bool:
    """Ist eine 6-K-Meldung eine Ergebnis-Mitteilung? Nur Kopf (≈ 3.000 Zeichen) prüfen; Hauptversammlung, Rückkauf,
    Stimmrechte, Personalien zählen nicht."""
    head = re.sub(r"\s+", " ", text)[:3000]
    return bool(_RES_6K.search(head) or _RES_6K_B.search(head)) and not _NICHT_6K.search(head[:600])


def fetch_earnings_6k(out: Path = DATA / "earnings_8k.csv", pairs: dict | None = None, limit: int = 30,
                      pause: float = 0.15) -> dict:
    """Ergebnis-Mitteilungen der DAX-Werte mit US-Notierung aus SEC 6-K → dieselbe Datei wie 8-K 2.02 (form „6-K“,
    ticker = Universum-Ticker). Bereits erfasste Meldungen werden nicht erneut gelesen. Nur die letzten `limit` 6-K je Wert."""
    from tools.desk_8k import html_to_text
    cmap = cik_map()
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=["ticker", "accepted_utc", "form", "items", "url"])
    known = set(old["url"])
    rows, stat = [], {}
    for tk, us in (pairs or SEC_6K).items():
        cik = cmap.get(us)
        if not cik:
            stat[tk] = "kein CIK"
            continue
        try:
            rec = _get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()["filings"]["recent"]
        except Exception as e:
            stat[tk] = f"fehler {str(e)[:40]}"
            continue
        n = 0
        six = [(a, t, d) for f, a, t, d in zip(rec["form"], rec["accessionNumber"], rec["acceptanceDateTime"],
                                                rec["primaryDocument"]) if f == "6-K"][:limit]
        for acc, acc_t, doc in six:
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{doc}"
            if url in known:
                continue
            try:
                txt = html_to_text(_get(url).text)
            except Exception:
                continue
            time.sleep(pause)
            if is_results_6k(txt):
                rd = release_date_6k(txt)
                rows.append({"ticker": tk, "accepted_utc": acc_t[:19] + "Z", "form": "6-K",
                             "items": "6-K Ergebnis" + (f" (veröffentlicht {rd})" if rd else ""),
                             "url": url})
                n += 1
        stat[tk] = n
    if rows:
        new = pd.concat([old, pd.DataFrame(rows)]).drop_duplicates("url", keep="last")
        new.sort_values(["ticker", "accepted_utc"]).to_csv(out, index=False)
    return stat


def classify_insiders(path: Path = DATA / "insider" / "form4.csv", out: Path = DATA / "insider" / "kaeufer.csv",
                      years: int = 3) -> pd.DataFrame:
    """Opportunistisch vs. Routine (Cohen, Malloy & Pomorski 2012): Ein Insider ist „Routine“, wenn er in jedem der
    `years` Vorjahre im selben Kalendermonat wie der aktuelle Kauf Aktien seiner Firma gehandelt hat (Code P oder S).
    Grundlage: alle Form-4-Meldungen des Insiders (SEC, Einreicher-CIK). Nur für Käufer (Code P) der Insider-Datei."""
    d = pd.read_csv(path, dtype={"owner_cik": str})
    buys = d[(d["code"] == "P") & (d["ad"] == "A")].copy()
    if "owner_cik" not in buys or buys["owner_cik"].isna().any():   # ältere Zeilen: Einreicher aus dem XML nachtragen
        for i, r in buys[buys.get("owner_cik", pd.Series(index=buys.index, dtype=str)).isna()].iterrows():
            try:
                buys.loc[i, "owner_cik"] = parse_form4(_get(r["url"]).text)[0]["owner_cik"]
            except Exception:
                pass
            time.sleep(0.12)
    cmap = cik_map()
    rows = []
    for (tk, oc), g in buys.dropna(subset=["owner_cik"]).groupby(["ticker", "owner_cik"]):
        if not oc:
            continue
        issuer = cmap.get(tk.upper())   # Ticker → CIK (umgekehrt wäre mehrdeutig: eine CIK kann mehrere Ticker haben)
        try:
            oc = str(oc).split(".")[0]   # 18.12.2026: nachgetragene CIKs kamen teils als „2136731.0“ (Float) an
            rec = _get(f"https://data.sec.gov/submissions/CIK{int(oc):010d}.json").json()["filings"]["recent"]
            irec = _get(f"https://data.sec.gov/submissions/CIK{int(issuer):010d}.json").json()["filings"]["recent"]
        except Exception as e:
            print(f"Insider-Einstufung {tk}/{oc} übersprungen: {str(e)[:80]}")
            continue
        # nur Meldungen, die in beiden Listen stehen (Insider UND diese Firma) – Meldungen zu anderen Firmen überspringen
        own_issuer = {a for f_, a in zip(irec["form"], irec["accessionNumber"]) if f_ == "4"}
        months = set()
        first = pd.Timestamp(g["trade_date"].min())
        since = first - pd.DateOffset(years=years + 1)
        for form, acc, fdate, doc in zip(rec["form"], rec["accessionNumber"], rec["filingDate"], rec["primaryDocument"]):
            if form != "4" or acc not in own_issuer or not (since.strftime("%Y-%m-%d") <= fdate < first.strftime("%Y-%m-%d")):
                continue
            url = f"https://www.sec.gov/Archives/edgar/data/{issuer}/{acc.replace('-', '')}/{doc.split('/')[-1]}"
            try:
                for t in parse_form4(_get(url).text):
                    if t["issuer_cik"] == str(issuer) and t["code"] in ("P", "S") and t["trade_date"]:
                        months.add(t["trade_date"][:7])
            except Exception:
                pass
            time.sleep(0.12)
        m = first.month
        prior = [f"{first.year - k}-{m:02d}" for k in range(1, years + 1)]
        routine = all(x in months for x in prior)
        rows.append({"ticker": tk, "owner_cik": oc, "insider": g["insider"].iloc[0], "erster_kauf": str(first.date()),
                     "kauf_usd": float(g["value_usd"].sum()), "handelsmonate_vorher": len(months),
                     "einstufung": "Routine" if routine else "opportunistisch",
                     "regel": f"Routine = Handel in {', '.join(prior)}"})
    res = pd.DataFrame(rows)
    if len(res):
        res.to_csv(out, index=False)
    return res


# XBRL-Konzepte: erster vorhandener Name gewinnt (Unternehmen nutzen unterschiedliche Tags)
CONCEPTS = {
    "umsatz": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
               "RevenuesNetOfInterestExpense", "RevenueFromContractWithCustomerIncludingAssessedTax"],   # letzter Tag: CRWD/TJX (12.12.2026)
    "nettogewinn": ["NetIncomeLoss"],
    "op_ergebnis": ["OperatingIncomeLoss"],
    "eps_verwaessert": ["EarningsPerShareDiluted"],
    "op_cashflow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
}


def _quarterly(facts: dict, names: list[str], unit_pref=("USD", "USD/shares")) -> pd.Series:
    """Quartalswerte (Dauer ≈ 3 Monate) aus 10-Q/10-K; Q4 wird aus Jahr − Q1..Q3 ergänzt, wenn nötig."""
    best, best_nm = pd.Series(dtype=float), None
    for nm in names:
        f = facts.get("us-gaap", {}).get(nm)
        if not f:
            continue
        units = next((f["units"][u] for u in unit_pref if u in f["units"]), None)
        if not units:
            continue
        d = pd.DataFrame(units)
        if "start" not in d:
            continue
        d["start"], d["end"] = pd.to_datetime(d["start"]), pd.to_datetime(d["end"])
        d["days"] = (d["end"] - d["start"]).dt.days
        q = d[d["days"].between(80, 100)].sort_values("filed").drop_duplicates("end", keep="last")
        s = pd.Series(q["val"].to_numpy(float), index=q["end"])
        # Flussgrößen werden oft nur kumuliert gemeldet (6/9/12 Monate, z. B. Cashflow): Quartal = Differenz zweier
        # kumulierter Werte mit gleichem Beginn, deren Enden ≈ 3 Monate auseinander liegen (deckt auch Q4 = Jahr − 9 M ab).
        if nm != "EarningsPerShareDiluted":
            y = d[d["days"].between(80, 380)].sort_values("filed").drop_duplicates(["start", "end"], keep="last")
            for _, g in y.groupby("start"):
                g = g.sort_values("end")
                for (_, r0), (_, r1) in zip(g.iterrows(), g.iloc[1:].iterrows()):
                    if r1["end"] in s.index:
                        continue
                    if 80 <= (r1["end"] - r0["end"]).days <= 100:
                        s.loc[r1["end"]] = r1["val"] - r0["val"]
            # Rückfall: Geschäftsjahr minus drei gemeldete Einzelquartale
            for _, r in d[d["days"].between(350, 380)].sort_values("filed").drop_duplicates("end", keep="last").iterrows():
                inner = s[(s.index > r["start"]) & (s.index < r["end"])]
                if r["end"] not in s.index and len(inner) == 3:
                    s.loc[r["end"]] = r["val"] - inner.sum()
        s = s.sort_index()
        if len(s) and (best.empty or s.index.max() > best.index.max()):
            best, best_nm = s, nm
        elif (len(s) and nm in ("Revenues", "RevenuesNetOfInterestExpense") and best_nm == "RevenueFromContractWithCustomerExcludingAssessedTax"
              and s.index.max() == best.index.max() and s.iloc[-1] > best.iloc[-1] * 1.05):
            # 19.12.2026: Gesamterlöse vor Kundenvertrags-Erlösen, wenn beide das letzte Quartal melden und „Revenues“
            # deutlich größer ist (CRCL: 207 Mio. $ Vertragserlöse statt 864,9 Mio. $ inkl. Reserve-Zinserträgen; SOFI: 163 Mio. $
            # Gebühren statt 1,385 Mrd. $ Nettoerlöse nach Zinsaufwand).
            best, best_nm = s, nm
    return best


def sue(eps: pd.Series, min_hist: int = 4, max_hist: int = 8) -> float | None:
    """Standardisierte Gewinnüberraschung ohne Analystenschätzung (Foster/Olsen/Shevlin 1984, saisonaler Random Walk):
    SUE = (EPS_q − EPS_{q−4}) / Streuung der früheren Vorjahresdifferenzen (nur Vergangenheit, höchstens 8)."""
    eps = eps.dropna().sort_index()
    diffs = []
    for d, v in eps.items():
        prev = eps[(eps.index > d - pd.Timedelta(days=380)) & (eps.index < d - pd.Timedelta(days=350))]
        if len(prev):
            diffs.append((d, v - prev.iloc[-1]))
    if len(diffs) < min_hist + 1 or diffs[-1][0] != eps.index[-1]:
        return None
    hist = np.array([x for _, x in diffs[-1 - max_hist:-1]], float)
    sd = hist.std(ddof=1)
    return float(diffs[-1][1] / sd) if sd > 0 else None


def shares_change(facts: dict) -> tuple[float | None, float | None, str | None]:
    """Aktienzahl (dei:EntityCommonStockSharesOutstanding, Deckblatt der Berichte) jetzt und Änderung über ≈ 1 Jahr.
    Negativ = Rückkäufe überwiegen, positiv = Verwässerung (Ausgabe/Optionen)."""
    f = facts.get("dei", {}).get("EntityCommonStockSharesOutstanding")
    if not f or "shares" not in f.get("units", {}):
        return None, None, None
    d = pd.DataFrame(f["units"]["shares"])
    d["end"] = pd.to_datetime(d["end"])
    d = d.groupby("end")["val"].sum().sort_index()       # mehrere Aktiengattungen am selben Stichtag addieren
    if not len(d):
        return None, None, None
    last = d.index[-1]
    prev = d[(d.index > last - pd.Timedelta(days=430)) & (d.index < last - pd.Timedelta(days=300))]
    chg = float(d.iloc[-1] / prev.iloc[-1] - 1) if len(prev) and prev.iloc[-1] else None
    if chg is not None and not (-0.33 < chg < 0.5):
        chg = None          # Aktiensplit/Zusammenlegung wahrscheinlich (z. B. NFLX 10:1) → keine Rückkauf-Aussage möglich
    return float(d.iloc[-1]), chg, last.strftime("%Y-%m-%d")


def summarize_facts(facts: dict) -> dict:
    out = {}
    series = {k: _quarterly(facts.get("facts", {}), v) for k, v in CONCEPTS.items()}
    rev = series["umsatz"]
    if len(rev) and rev.index.max() < pd.Timestamp.now() - pd.Timedelta(days=460):
        rev = pd.Series(dtype=float)          # veraltete Reihe (Tag nicht mehr genutzt) → lieber leer als falsch
    if len(rev):
        last = rev.index.max()
        out["quartal_ende"] = last.strftime("%Y-%m-%d")
        out["umsatz_q"] = float(rev.iloc[-1])
        prev = rev[(rev.index > last - pd.Timedelta(days=380)) & (rev.index < last - pd.Timedelta(days=350))]
        out["umsatz_yoy"] = float(rev.iloc[-1] / prev.iloc[-1] - 1) if len(prev) and prev.iloc[-1] else None
        ttm = rev[rev.index > last - pd.Timedelta(days=360)]
        out["umsatz_ttm"] = float(ttm.sum()) if len(ttm) == 4 else None
    for k in ("nettogewinn", "op_ergebnis", "op_cashflow", "capex", "eps_verwaessert"):
        s = series[k]
        if len(s) and len(rev) and s.index.max() == rev.index.max():
            out[f"{k}_q"] = float(s.iloc[-1])
    if out.get("op_ergebnis_q") is not None and out.get("umsatz_q"):
        out["op_marge"] = out["op_ergebnis_q"] / out["umsatz_q"]
    if out.get("nettogewinn_q") is not None and out.get("umsatz_q"):
        out["netto_marge"] = out["nettogewinn_q"] / out["umsatz_q"]
    eps = series["eps_verwaessert"]
    if len(eps) and len(rev) and eps.index.max() == rev.index.max():
        out["sue"] = sue(eps)
    n, chg, d = shares_change(facts.get("facts", {}))
    if n is not None and d and pd.Timestamp(d) > pd.Timestamp.now() - pd.Timedelta(days=200):
        out.update({"aktien": n, "aktien_yoy": chg, "aktien_stichtag": d})
    return out


def fetch_fundamentals(out: Path = DATA / "fundamentals.csv", tickers: list[str] | None = None) -> dict:
    cmap = cik_map()
    rows, stat = [], {}
    for tk in tickers or us_tickers():
        cik = cmap.get(tk.upper())
        if not cik:
            stat[tk] = "kein CIK"
            continue
        try:
            f = _get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", timeout=90).json()
            s = summarize_facts(f)
            rows.append({"ticker": tk, "cik": cik, **s,
                         "quelle": f"SEC XBRL companyfacts CIK{cik:010d}", "abruf": pd.Timestamp.now().strftime("%Y-%m-%d")})
            stat[tk] = s.get("quartal_ende", "keine Umsatzreihe")
        except Exception as e:
            stat[tk] = f"fehler {str(e)[:40]}"
        time.sleep(0.15)
    if rows:
        new = pd.DataFrame(rows)
        if out.exists():
            old = pd.read_csv(out)
            new = pd.concat([old[~old["ticker"].isin(new["ticker"])], new]).sort_values("ticker")
        new.to_csv(out, index=False)
    return stat


YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d&includeAdjustedClose=true"
YAHOO_HOSTS = ("query1",)   # query2 ist in der Cloud-Umgebung nicht freigegeben (Proxy 403, 10.12.2026) – nur query1 mit Wartezeit


# Universum-Ticker (WKN) → Yahoo-Symbol für Krypto-ETPs (12.12.2026; ISIN-Abgleich: BITC an Euronext Amsterdam
# = GB00BLD4ZL17 laut Borsa-Italiana-Seite GB00BLD4ZL17-XAMS und CoinShares-Factsheet; ZETH.DE/ASOL.DE Xetra laut Yahoo-Suche nach ISIN).
YAHOO_SYMBOL = {"A3GPMN": "BITC.AS", "A3GMKD": "ZETH.DE", "A3GSS0": "ASOL.DE"}


def yahoo_get(sym: str, rng: str, tries: int = 3, wait: float = 8.0, sleep=time.sleep, get=None):
    """Yahoo-Abruf mit Ausweichen bei Drosselung (seit 10.12.2026): bei HTTP 429 (oder 5xx) wartend erneut versuchen,
    über query1 (query2 ist in der Umgebung gesperrt), Wartezeit wächst (8 s, 16 s …). Gibt die letzte Antwort zurück."""
    get = get or (lambda u: requests.get(u, headers=UA, timeout=30))
    sym = YAHOO_SYMBOL.get(sym, sym)
    r = None
    for i in range(tries):
        url = YAHOO.format(sym=sym, rng=rng).replace("query1", YAHOO_HOSTS[i % len(YAHOO_HOSTS)])
        __import__("tools.desk_kontingent", fromlist=["buche"]).buche("yahoo")   # nur zählen: Kurse sind Analyse-Kern
        r = get(url)
        if r.status_code == 200 or not (r.status_code == 429 or r.status_code >= 500):
            return r
        if i < tries - 1:
            sleep(wait * (2 ** i))
    return r
KURSQUELLEN = DATA / "kursquellen.csv"
TIINGO = "https://api.tiingo.com/tiingo/daily/{sym}/prices?startDate={start}"


def tiingo_daily(sym: str, start: str, get=None) -> pd.DataFrame | None:
    """Tageskerzen von Tiingo (US-Aktien/ETFs; Schlüssel setzt der Proxy ein, dieser Code sendet keinen). Unbereinigte Kurse
    wie bei Yahoo. Gibt None bei Fehler zurück."""
    get = get or (lambda u: requests.get(u, headers=UA, timeout=30))
    r = get(TIINGO.format(sym=sym.replace(".", "-"), start=start))
    if r.status_code != 200:
        return None
    rows = r.json()
    if not rows:
        return None
    d = pd.DataFrame(rows)
    d["date"] = pd.to_datetime(d["date"]).dt.strftime("%Y-%m-%d")
    return d[["date", "open", "high", "low", "close", "volume"]]


def parse_yahoo(j: dict, today: str | None = None) -> pd.DataFrame:
    """Yahoo-Chart-JSON → Tageskerzen (Datum der Heimatbörse). Kurse wie von Yahoo geliefert: um Splits bereinigt, nicht um
    Dividenden. Leere Tage (Feiertage) und der laufende, unfertige Tag werden verworfen."""
    r = j["chart"]["result"][0]
    tz = r["meta"].get("exchangeTimezoneName", "America/New_York")
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"date": pd.to_datetime(r.get("timestamp", []), unit="s", utc=True).tz_convert(tz).strftime("%Y-%m-%d"),
                      "open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"]})
    d = d.dropna(subset=["open", "high", "low", "close"])
    today = today or pd.Timestamp.now(tz=tz).strftime("%Y-%m-%d")
    end = r["meta"].get("currentTradingPeriod", {}).get("regular", {}).get("end")
    if end is None or pd.Timestamp.now(tz="UTC").timestamp() < end:
        d = d[d["date"] < today]                       # Handelstag läuft noch → Kerze unfertig
    d = d.drop_duplicates("date", keep="last")
    for c in ("open", "high", "low", "close"):
        d[c] = d[c].astype(float).round(4)
    d["volume"] = d["volume"].fillna(0).astype("int64")
    return d.reset_index(drop=True)


def _agree(old: pd.DataFrame, new: pd.DataFrame) -> float | None:
    """Median der relativen Schlusskurs-Abweichung an gemeinsamen Tagen (None ohne Überlappung)."""
    j = old.assign(date=old["date"].astype(str)).merge(new, on="date", suffixes=("_a", "_b"))
    return float((j["close_b"] / j["close_a"] - 1).abs().median()) if len(j) else None


def fetch_prices(tickers: list[str] | None = None, rng: str = "2y", base: Path = DATA / "prices", pause: float = 0.4,
                 budget_s: float = 600.0, runde2_wait: float = 60.0, get=None, tiingo: bool = True) -> dict:
    """Tageskerzen aus Yahoo für das Universum (US, XETRA, EU, ETF). Bestehende Tage werden nie überschrieben – Ideen sind
    mit diesen Kursen ausgewertet. Neue Tage kommen nur dazu, wenn Yahoo an gemeinsamen Tagen mit dem Bestand übereinstimmt
    (Median-Abweichung < 0,5 %); sonst bleibt die Datei unverändert und die Abweichung wird gemeldet (Split? falsche Quelle?).
    Seit 10.12.2026: bei Drosselung (HTTP 429) Wiederholung mit Wartezeit (`yahoo_get`) und eine zweite Runde für die
    gedrosselten Werte nach `runde2_wait` Sekunden, alles innerhalb von `budget_s`."""
    from tools import desk_data as DD
    uni = pd.read_csv(ROOT / "desk" / "universe.csv")
    if tickers is None:
        tickers = uni[uni["markt"].isin(["US", "US-ETF", "XETRA", "EU", "EUROPA", "ETF", "KRYPTO-ETP"])]["ticker"].tolist()
    stat, src = {}, []
    prev = pd.read_csv(KURSQUELLEN).set_index("ticker")["quelle"].to_dict() if KURSQUELLEN.exists() else {}
    t_end = time.time() + budget_s

    def one(t: str) -> int | None:
        """Einen Wert holen und einspielen; gibt den HTTP-Status zurück (None bei Fehler)."""
        r = yahoo_get(t, rng, get=get)
        if r.status_code != 200:
            stat[t] = f"HTTP {r.status_code}"
            return r.status_code
        new = parse_yahoo(r.json())
        if not len(new):
            stat[t] = "leer"
            return 200
        if t in YAHOO_SYMBOL:   # Krypto-ETP (dünner Handel): Hoch/Tief schließen Eröffnung/Schluss ein (12.12.2026, vgl. Korrekturen A3GPMN)
            new = new.assign(high=new[["high", "open", "close"]].max(axis=1), low=new[["low", "open", "close"]].min(axis=1))
        p = base / f"{t}.csv"
        dev = None
        if p.exists():
            dev = _agree(pd.read_csv(p), new)
            if dev is not None and dev > 0.005:
                stat[t] = f"abweichend {dev:.1%} – nicht übernommen"
                src.append({"ticker": t, "quelle": "Yahoo abgelehnt", "abweichung": round(dev, 5)})
                return 200
        n, tot = DD.merge(t, new, base)
        DD.log(t, f"yahoo chart {rng}", n, quelle="Yahoo Finance")
        q = "Yahoo Finance" if dev is None or prev.get(t) == "Yahoo Finance" else "Alpha Vantage + Yahoo Finance"
        src.append({"ticker": t, "quelle": q, "abweichung": None if dev is None else round(dev, 5)})
        stat[t] = f"+{n} ({tot})"
        return 200

    queue = list(tickers)
    for runde in (1, 2):
        gedrosselt = []
        for t in queue:
            if time.time() > t_end:
                stat.setdefault(t, "Zeitbudget erschöpft")
                continue
            try:
                if one(t) == 429:
                    gedrosselt.append(t)
            except Exception as e:
                stat[t] = f"fehler {str(e)[:40]}"
            time.sleep(pause)
        if not gedrosselt or runde == 2:
            break
        time.sleep(min(runde2_wait, max(0.0, t_end - time.time())))
        queue = gedrosselt
    # Ersatz Tiingo (seit 12.12.2026, kostenloser Schlüssel des Nutzers in der Umgebung): US-Werte, die Yahoo nicht lieferte
    if tiingo:
        mk = uni.set_index("ticker")["markt"].to_dict()
        for t in [t for t in tickers if str(stat.get(t, "")).startswith(("HTTP", "fehler", "Zeitbudget", "leer")) and mk.get(t) in ("US", "US-ETF")]:
            try:
                new = tiingo_daily(t, (pd.Timestamp.now() - pd.Timedelta(days=45)).strftime("%Y-%m-%d"), get=get)
                if new is None or not len(new):
                    continue
                n, tot = DD.merge(t, new, base, check=True)   # Plausibilitätsprüfung wie bei Ersatzkerzen
                DD.log(t, "tiingo daily 45d", n, quelle="Tiingo")
                src.append({"ticker": t, "quelle": "Yahoo + Tiingo (Ersatz)", "abweichung": None})
                stat[t] = f"+{n} ({tot}) Tiingo"
            except Exception as e:
                stat[t] = f"{stat.get(t)}; Tiingo fehler {str(e)[:30]}"
    if src:
        d = pd.DataFrame(src).assign(abruf=pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d"))
        if KURSQUELLEN.exists():
            o = pd.read_csv(KURSQUELLEN)
            d = pd.concat([o[~o["ticker"].isin(d["ticker"])], d])
        d.sort_values("ticker").to_csv(KURSQUELLEN, index=False)
    return stat


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["macro", "insider", "fundamentals", "earnings", "kaeufer", "prices", "all"])
    ap.add_argument("--tickers", help="Komma-Liste statt US-Universum")
    ap.add_argument("--days", type=int, default=120)
    a = ap.parse_args(argv)
    tk = a.tickers.split(",") if a.tickers else None
    if a.what in ("macro", "all"):
        print("FRED:", fetch_macro())
    if a.what in ("insider", "all"):
        r = fetch_insider(a.days, tickers=tk)
        print("SEC Form 4:", {k: v for k, v in r.items() if k != "je_ticker"})
    if a.what in ("earnings", "all"):
        r = fetch_earnings_8k(tickers=tk)
        print("SEC 8-K 2.02:", sum(v for v in r.values() if isinstance(v, int)), "Meldungen")
    if a.what in ("insider", "kaeufer", "all"):
        k = classify_insiders()
        print("Insider-Käufer eingestuft:", k["einstufung"].value_counts().to_dict() if len(k) else {})
    if a.what in ("prices", "all"):
        r = fetch_prices(tickers=tk)
        print("Yahoo-Kurse:", r)
    if a.what in ("fundamentals", "all"):
        print("SEC XBRL:", fetch_fundamentals(tickers=tk))


if __name__ == "__main__":
    main()
