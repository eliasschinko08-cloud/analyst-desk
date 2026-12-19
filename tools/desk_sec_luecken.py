"""SEC-Datenlücken schließen (19.12.2026) – Ergänzung zu `data/desk/fundamentals.csv`, die selbst unverändert bleibt.

    python -m tools.desk_sec_luecken                    # alle aktiven US-Universumswerte prüfen, nur Lücken laden
    python -m tools.desk_sec_luecken --ticker CEG NBIS  # nur diese Werte

Zwei Lücken aus `docs/desk/datenqualitaet.md`:
 (a) 10-Q/10-K schon eingereicht, aber noch nicht in den SEC-companyfacts (z. B. CEG, 10-Q vom 09.11.2026): die Quartalszahlen
     werden direkt aus dem XBRL des Filings gelesen (edgartools `Filing.xbrl()`), nur Fakten ohne Dimension (Konzern gesamt) und
     nur das berichtete Quartal (≈ 3 Monate). Meldet die Firma eine Flussgröße nur kumuliert (Cashflow: 6/9/12 Monate), wird das
     Quartal als Differenz zum kumulierten Wert des Vor-Filings mit gleichem Beginn gebildet (Spalte `herleitung` sagt, welches).
 (b) Ausländische Emittenten (20-F/6-K, z. B. NBIS) haben keine Quartals-XBRL: Ergebnistabellen aus Exhibit 99.1 der 6-K lesen.
     Ein Wert wird nur übernommen, wenn er eindeutig ist (Einheit „in millions/thousands“ genannt, Währung US-Dollar, Spalte über
     „Three months ended“ + Jahr bestimmbar, alle passenden Tabellen gleicher Wert). Sonst kein Eintrag, Grund im Lauf-Protokoll.

Ausgabe `data/desk/sec_luecken.csv`: ticker,form,eingereicht,periode_ende,kennzahl,wert,quelle_url,herleitung
(kennzahl = Spaltenname wie in fundamentals.csv: umsatz_q, op_ergebnis_q, nettogewinn_q, op_cashflow_q; wert in US-Dollar).
Quelle: SEC EDGAR (www.sec.gov/Archives, data.sec.gov) über das Paket edgartools; User-Agent = allgemeiner Desk-Kennname.
Rate-Limit: zusätzlich zur Drosselung von edgartools eine Pause zwischen den Werten (deutlich unter 10 Anfragen/s).
"""
from __future__ import annotations

import argparse
import re
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
OUT = DATA / "sec_luecken.csv"
FUND = DATA / "fundamentals.csv"
IDENTITY = "AnalystDesk research-bot@example.org"
SPALTEN = ["ticker", "form", "eingereicht", "periode_ende", "kennzahl", "wert", "quelle_url", "herleitung"]

# gleiche Konzept-Reihenfolge wie desk_sources.CONCEPTS (dort führend); hier nur die vier Flussgrößen der Aufgabe
KONZEPTE = {
    "umsatz_q": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
                 "RevenuesNetOfInterestExpense", "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "op_ergebnis_q": ["OperatingIncomeLoss"],
    "nettogewinn_q": ["NetIncomeLoss"],
    "op_cashflow_q": ["NetCashProvidedByUsedInOperatingActivities"],
}


# ---------------------------------------------------------------- (a) XBRL eines 10-Q/10-K
def _facts_frame(df: pd.DataFrame, konzept: str) -> pd.DataFrame:
    """Nicht-dimensionierte Dauer-Fakten eines us-gaap-Konzepts mit Beginn/Ende/Tagen."""
    if df is None or df.empty:
        return pd.DataFrame(columns=["start", "end", "days", "val"])
    d = df[(df["concept"] == f"us-gaap:{konzept}") & (~df["is_dimensioned"].astype(bool))].copy()
    d = d[d["period_start"].notna() & d["period_end"].notna()]
    d["val"] = pd.to_numeric(d["numeric_value"], errors="coerce")
    d = d.dropna(subset=["val"])
    d["start"], d["end"] = pd.to_datetime(d["period_start"]), pd.to_datetime(d["period_end"])
    d["days"] = (d["end"] - d["start"]).dt.days
    return d[["start", "end", "days", "val"]]


def _eindeutig(vals) -> float | None:
    u = sorted(set(float(v) for v in vals))
    return u[0] if len(u) == 1 else None


def quartal_wert(df: pd.DataFrame, konzept: str, periode_ende, vorher: pd.DataFrame | None = None):
    """Quartalswert (≈ 3 Monate bis `periode_ende`) eines Konzepts → (wert, herleitung) oder (None, grund).
    1. direkt gemeldetes 3-Monats-Fakt; 2. kumuliert (6/9/12 M) minus kumulierter Wert des Vor-Filings mit gleichem Beginn."""
    end = pd.Timestamp(periode_ende)
    d = _facts_frame(df, konzept)
    d = d[d["end"] == end]
    if d.empty:
        return None, "kein Fakt"
    q = d[d["days"].between(80, 100)]
    if len(q):
        v = _eindeutig(q["val"])
        return (v, f"us-gaap:{konzept} 3 Monate") if v is not None else (None, "widersprüchliche 3-Monats-Fakten")
    if vorher is None:
        return None, "nur kumuliert, kein Vor-Filing"
    p = _facts_frame(vorher, konzept)
    if p.empty:
        return None, "nur kumuliert, Vorperiode nicht gefunden"
    for _, r in d[d["days"].between(170, 380)].sort_values("days").iterrows():
        prev = p[(p["start"] == r["start"]) & ((r["end"] - p["end"]).dt.days.between(80, 100))]
        if len(prev):
            pv = _eindeutig(prev["val"])
            if pv is None:
                return None, "widersprüchliche Vorperioden-Fakten"
            m0, m1 = round((prev["end"].iloc[0] - r["start"]).days / 30.4), round(r["days"] / 30.4)
            return r["val"] - pv, f"us-gaap:{konzept} {m1} Monate − {m0} Monate (Vor-Filing)"
    return None, "nur kumuliert, Vorperiode nicht gefunden"


def kennzahlen_xbrl(df: pd.DataFrame, periode_ende, vorher: pd.DataFrame | None = None) -> dict:
    """{kennzahl: (wert, herleitung)} für das berichtete Quartal; Umsatz-Tag wie desk_sources._quarterly gewählt
    (erster Tag der Liste; „Revenues“ statt Kundenvertrags-Erlösen, wenn > 5 % größer)."""
    out = {}
    for k, namen in KONZEPTE.items():
        found = {}
        for nm in namen:
            v, h = quartal_wert(df, nm, periode_ende, vorher)
            if v is not None:
                found[nm] = (v, h)
        if not found:
            continue
        first = next(nm for nm in namen if nm in found)
        best = found[first]
        if k == "umsatz_q" and first == "RevenueFromContractWithCustomerExcludingAssessedTax":
            for alt in ("Revenues", "RevenuesNetOfInterestExpense"):
                if alt in found and found[alt][0] > best[0] * 1.05:
                    best = found[alt]
                    break
        out[k] = best
    return out


# ---------------------------------------------------------------- (b) Ex. 99.1 eines 6-K
_ZAHL = re.compile(r"\(?\s*\$?\s*\d[\d,]*(?:\.\d+)?\s*\)?\s*%?|(?<![\w])[—–-](?![\w])")
_JAHR = re.compile(r"\b(19[89]\d|20\d\d)\b")
_KOPFZEILE = re.compile(r"(?i)months? ended|quarter ended|year ended|as of|\bin\b[^0-9]{0,25}(millions|thousands)|"
                        r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d")
_MONAT = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], 1)}
_LABEL = {
    "umsatz_q": re.compile(r"^(total )?(net )?revenues?( net)?$|^total net revenues?$"),
    "op_ergebnis_q": re.compile(r"^(total )?operating (income|profit|loss)( ?/? ?\(?(loss|income|profit)\)?)?$|"
                                r"^(income|profit|loss|\(loss\))( ?/? ?\(?(loss|income|profit)\)?)? from operations$"),
    "nettogewinn_q": re.compile(r"^net (income|loss|profit|earnings)( ?/? ?\(?(loss|income|profit)\)?)?$"),
    "op_cashflow_q": re.compile(r"^net cash (provided by|from|generated|used in|\(used in\))[a-z /()]*operating activities$"),
}


def _norm(s: str) -> str:
    s = re.sub(r"\(\d\)|\*", " ", s.replace("\xa0", " ").replace("\u200b", " ")).lower()
    s = re.sub(r"[,:]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _zahl(tok: str) -> float | None | str:
    """Zellwert: Zahl (Klammern = negativ), „%“-Zellen → 'pct' (Veränderungsspalte, nicht zählen), Strich → 0."""
    t = tok.strip()
    if t.endswith("%"):
        return "pct"
    if t in ("—", "–", "-"):
        return 0.0
    neg = t.startswith("(") or t.endswith(")")
    v = float(re.sub(r"[^\d.]", "", t))
    return -v if neg else v


def tabellen(html: str) -> list[dict]:
    """HTML → Tabellen [{'kopf': str, 'zeilen': [(label, [werte])], 'vortext': str}]."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    out = []
    for t in soup.find_all("table"):
        kopf, zeilen, data = [], [], False
        roh = t.get_text(" ", strip=True)
        dollar = bool(re.search(r"(?<![A-Za-z])\$", roh)) and not re.search(r"\b(NT|HK|A|C|R|S|NZ)\$", roh)
        for tr in t.find_all("tr"):
            cells = [c.get_text(" ", strip=True).replace("\xa0", " ") for c in tr.find_all(["td", "th"])]
            cells = [c for c in cells if c and c not in ("$", "\u200b")]
            if not cells:
                continue
            zeile = " ".join(cells)
            if (re.search(r"[A-Za-z]", cells[0]) and not _JAHR.fullmatch(cells[0].strip())
                    and not _KOPFZEILE.search(zeile)):
                rest = " ".join(cells[1:])
                toks = [_zahl(m.group(0)) for m in _ZAHL.finditer(rest)]
                vals = [v for v in toks if v != "pct"]
                if vals:
                    data = True
                    zeilen.append((_norm(cells[0]), vals))
                    continue
            if not data:
                kopf.append(" ".join(cells))
        if not zeilen:
            continue
        prev = " ".join(s.strip() for s in reversed(t.find_all_previous(string=True, limit=25)))
        out.append({"kopf": re.sub(r"\s+", " ", " ".join(kopf)), "zeilen": zeilen, "vortext": re.sub(r"\s+", " ", prev)[-800:],
                    "dollar": dollar})
    return out


def _spalte(kopf: str, n: int):
    """Index der laufenden Quartalsspalte und Periodenende aus dem Tabellenkopf, oder (None, grund)."""
    k = kopf.lower()
    m3 = re.search(r"(three months|quarter|3 months) ended", k)
    if not m3:
        return None, None, "kein „Three months ended“"
    md = re.search(r"\b(" + "|".join(_MONAT) + r") (\d{1,2})\b", k[m3.end():])   # auch „Three Months Ended Nine Months Ended September 30, …“
    if not md:
        return None, None, "Monat unlesbar"
    jahre = [int(j) for j in _JAHR.findall(kopf[m3.start():])]
    if len(jahre) != n or n == 0:
        return None, None, f"Spaltenzahl {n} ≠ Jahreszahlen {len(jahre)}"
    gruppen = 2 if re.search(r"(six|nine|twelve|6|9|12) months ended|year ended", k) else 1
    if n % gruppen:
        return None, None, "Spaltengruppen uneindeutig"
    erst = jahre[: n // gruppen]
    if re.search(r"(six|nine|twelve|6|9|12) months ended|year ended", k[: m3.start()]):
        erst = jahre[n // gruppen:]      # 3-Monats-Gruppe steht hinten
        off = n // gruppen
    else:
        off = 0
    mx = max(erst)
    if erst.count(mx) != 1:
        return None, None, "laufendes Jahr nicht eindeutig"
    ende = pd.Timestamp(year=mx, month=_MONAT[md.group(1)], day=int(md.group(2))).date().isoformat()
    return off + erst.index(mx), ende, ""


def kennzahlen_presse(html: str) -> tuple[dict, str | None, list[str]]:
    """Ergebnis-Exhibit → ({kennzahl: wert in USD}, periode_ende, gründe). Nur eindeutige Werte."""
    kand: dict[str, set] = {}
    enden, gruende = set(), []
    for t in tabellen(html):
        ctx = (t["vortext"][-400:] + " " + t["kopf"]).lower()       # Einheit direkt über/in der Tabelle
        if re.search(r"\bin\b[^.\d]{0,25}millions?\b", ctx):
            faktor = 1e6
        elif re.search(r"\bin\b[^.\d]{0,25}thousands?\b", ctx):
            faktor = 1e3
        else:
            continue
        nah = (t["vortext"][-250:] + " " + t["kopf"]).lower()      # Währung nur im Tabellenumfeld suchen
        usd = re.search(r"u\.s\. dollars|\busd\b|us\$|in \$|\$ ?in|of dollars", nah)
        fremd = re.search(r"nt\$|€|\beur\b|\beuros?\b|\bdkk\b|\brmb\b|\bcny\b|¥|£|\bgbp\b|\bsek\b|\bchf\b|\bnok\b|\bjpy\b", nah)
        if not (usd or (t["dollar"] and not fremd)):
            gruende.append("Tabelle ohne US-Dollar-Angabe übersprungen")
            continue
        for k, rx in _LABEL.items():
            for label, vals in t["zeilen"]:
                if rx.match(label):
                    idx, ende, g = _spalte(t["kopf"], len(vals))
                    if idx is None:
                        gruende.append(f"{k}: {g}")
                        break
                    kand.setdefault(k, set()).add(round(vals[idx] * faktor, 2))
                    enden.add(ende)
                    break
    if len(enden) > 1:
        return {}, None, gruende + [f"mehrere Periodenenden {sorted(enden)}"]
    out = {}
    for k, vs in kand.items():
        if len(vs) == 1:
            out[k] = vs.pop()
        else:
            gruende.append(f"{k}: widersprüchliche Werte {sorted(vs)}")
    return out, (enden.pop() if enden else None), gruende


# ---------------------------------------------------------------- Zugriff (edgartools), austauschbar für Tests
class EdgarQuelle:
    def __init__(self, pause: float = 0.3):
        from edgar import set_identity
        set_identity(IDENTITY)
        self.pause = pause

    def filings(self, ticker: str, forms, n: int = 6) -> list:
        from edgar import Company
        time.sleep(self.pause)
        fs = Company(ticker).get_filings(form=list(forms))
        return list(fs.head(n)) if fs is not None and len(fs) else []

    def facts(self, filing) -> pd.DataFrame | None:
        time.sleep(self.pause)
        x = filing.xbrl()
        return None if x is None else x.facts.to_dataframe()

    def exhibits(self, filing) -> list[tuple[str, str]]:
        """[(url, html, art)] aller EX-99.x-Anhänge, danach das 6-K-Hauptdokument (manche Emittenten, z. B. CHKP/SPOT,
        stellen die Ergebnistabellen direkt hinein)."""
        out, haupt = [], []
        for a in filing.attachments:
            typ = str(a.document_type).upper()
            if typ == "6-K" and a.is_html():
                haupt.append(a)
            elif typ.startswith("EX-99") and a.is_html():
                time.sleep(self.pause)
                out.append((a.url, a.download(), f"6-K {a.document_type}"))
        for a in haupt:
            time.sleep(self.pause)
            out.append((a.url, a.download(), "6-K-Hauptdokument"))
        return out


def _url(filing) -> str:
    return getattr(filing, "filing_url", None) or getattr(filing, "homepage_url", "")


def _letztes(fund: pd.DataFrame, ticker: str) -> str:
    row = fund[fund["ticker"] == ticker]
    return str(row["quartal_ende"].iloc[0])[:10] if len(row) and pd.notna(row["quartal_ende"].iloc[0]) else ""


def luecke_10q(ticker: str, q, fund: pd.DataFrame, bekannt: set, n: int = 4) -> tuple[list[dict], str] | None:
    """Alle 10-Q/10-K (höchstens `n`), deren Periode neuer ist als das letzte Quartal in fundamentals.csv.
    None = Wert reicht keine 10-Q/10-K ein (→ 6-K-Weg prüfen)."""
    fs = q.filings(ticker, ["10-Q", "10-K"], n=n + 1)
    if not fs:
        return None
    letztes = _letztes(fund, ticker)
    rows, teile = [], []
    for i, f in enumerate(fs[:n]):
        pe = str(f.period_of_report)[:10]
        if letztes and pe <= letztes:
            break
        if (ticker, pe) in bekannt:
            teile.append(f"schon ergänzt ({pe})")
            continue
        df = q.facts(f)
        if df is None:
            teile.append(f"{f.form} {f.filing_date}: kein XBRL")
            continue
        kz = kennzahlen_xbrl(df, pe)
        if len(kz) < len(KONZEPTE) and i + 1 < len(fs):      # Flussgröße nur kumuliert → Vor-Filing für die Differenz
            kz = kennzahlen_xbrl(df, pe, q.facts(fs[i + 1]))
        rows += [{"ticker": ticker, "form": f.form, "eingereicht": str(f.filing_date)[:10], "periode_ende": pe, "kennzahl": k,
                  "wert": v, "quelle_url": _url(f), "herleitung": h} for k, (v, h) in kz.items()]
        fehlt = [k for k in KONZEPTE if k not in kz]
        teile.append(f"{f.form} {f.filing_date} Periode {pe}: {len(kz)} Werte" + (f", fehlt {fehlt}" if fehlt else ""))
    return rows, ("; ".join(teile) if teile else f"aktuell ({letztes})")


def luecke_6k(ticker: str, q, bekannt_urls: set, n: int = 12) -> tuple[list[dict], str]:
    """Neueste Ergebnisperiode aus den letzten `n` 6-K; mehrere Exhibits derselben Periode (Pressemitteilung, Lagebericht)
    werden zusammengeführt – weicht ein Wert zwischen ihnen ab, entfällt er."""
    gruende, ziel, werte, konflikt = [], None, {}, set()
    for f in q.filings(ticker, ["6-K"], n=n):
        if ziel and werte and str(f.filing_date)[:10] < werte[next(iter(werte))][1]:
            break                               # älteres Filing als das der gefundenen Periode → fertig
        for url, html, *art in q.exhibits(f):
            art = art[0] if art else "6-K Ex. 99"
            if url in bekannt_urls:
                return [], f"schon ergänzt ({url})"
            kz, pe, g = kennzahlen_presse(html)
            gruende += g
            if "umsatz_q" not in kz or not pe or (ziel and pe != ziel):
                continue
            ziel = ziel or pe
            for k, v in kz.items():
                if k in werte and abs(werte[k][0] - v) > 0.5:
                    konflikt.add(k)
                werte.setdefault(k, (v, str(f.filing_date)[:10], url, art))
    if not ziel:
        return [], "kein eindeutiges Ergebnis-Exhibit in den letzten 6-K" + (
            f" ({'; '.join(sorted(set(gruende))[:3])})" if gruende else "")
    rows = [{"ticker": ticker, "form": "6-K", "eingereicht": d, "periode_ende": ziel, "kennzahl": k, "wert": v,
             "quelle_url": url, "herleitung": f"{art}, Tabelle Spalte 3 Monate"}
            for k, (v, d, url, art) in werte.items() if k not in konflikt]
    fehlt = [k for k in KONZEPTE if k not in werte or k in konflikt]
    return rows, f"6-K Periode {ziel}: {len(rows)} Werte" + (f", fehlt {fehlt}" if fehlt else "") + (
        f", widersprüchlich {sorted(konflikt)}" if konflikt else "")


def run(tickers: list[str] | None = None, q=None, out: Path = OUT, fund_path: Path = FUND, heute: str | None = None) -> dict:
    from tools.desk_dq import AUSL_EMITTENTEN
    fund = pd.read_csv(fund_path)
    if tickers is None:
        from tools.desk_sources import us_tickers
        tickers = us_tickers()
    old = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=SPALTEN)
    bekannt = set(zip(old["ticker"], old["periode_ende"].astype(str)))
    urls = set(old["quelle_url"])
    q = q or EdgarQuelle()
    heute = heute or pd.Timestamp.now().date().isoformat()
    rows, stat = [], {}
    for t in tickers:
        try:
            res = None if t in AUSL_EMITTENTEN else luecke_10q(t, q, fund, bekannt)
            if res is None:                     # 20-F/6-K-Emittent (auch ohne Eintrag in AUSL_EMITTENTEN, z. B. CHKP)
                letztes = _letztes(fund, t)
                alt = (pd.Timestamp(heute) - pd.Timestamp(letztes)).days if letztes else 10**6
                if alt <= 120:
                    res = ([], f"kein 10-Q/10-K, companyfacts aktuell ({letztes}, 6-K mit XBRL)")
                else:
                    r6, s6 = luecke_6k(t, q, urls)
                    neu = [x for x in r6 if not letztes or x["periode_ende"] > letztes]
                    res = (neu, s6 if len(neu) == len(r6) else f"{s6} – nicht neuer als companyfacts ({letztes})")
            r, s = res
        except Exception as e:      # ein Wert darf die anderen nicht stoppen
            r, s = [], f"fehler {type(e).__name__}: {str(e)[:80]}"
        rows += r
        stat[t] = s
    if rows:
        new = pd.concat([old, pd.DataFrame(rows, columns=SPALTEN)], ignore_index=True)
        new = new.drop_duplicates(["ticker", "periode_ende", "kennzahl"], keep="last")
        new.sort_values(["ticker", "periode_ende", "kennzahl"])[SPALTEN].to_csv(out, index=False)
    return stat


def main(argv=None):
    ap = argparse.ArgumentParser(description="SEC-Datenlücken (10-Q nach companyfacts, 6-K-Ergebnistabellen) schließen")
    ap.add_argument("--ticker", nargs="*", help="nur diese Werte (Standard: alle aktiven US-Werte des Universums)")
    a = ap.parse_args(argv)
    for t, s in run([x.upper() for x in a.ticker] if a.ticker else None).items():
        print(f"{t:6s} {s}")


if __name__ == "__main__":
    main()
