"""Pressemitteilungen zu Quartalszahlen (SEC 8-K, Exhibit 99.1) automatisch auslesen.

Quelle: die 8-K-Meldungen mit Item 2.02 aus data/desk/earnings_8k.csv; je Meldung wird die Anlage EX-99.x (die
Pressemitteilung) aus dem SEC-Archiv geladen. Ausgelesen wird mit festen Textmustern (keine KI, nachprüfbar):
- Umsatzveränderung zum Vorjahr in %, wenn die Mitteilung sie im Satz nennt („net sales increased 7.8%“),
- verwässerter Gewinn je Aktie und Vorjahreswert („diluted EPS of $5.90 compared to $5.14“),
- Prognose-Signal: angehoben / gesenkt / bestätigt / eingeführt / keines – aus Sätzen mit outlook/guidance/expects,
- bis zu 4 Kernsätze als Beleg.
Grenze: Analysten-Konsens ist nicht frei verfügbar. Eine „Überraschung“ wird hier nur gegen das Vorjahr und die eigene
Prognose des Unternehmens gemessen, nie gegen Erwartungen. Muster können Zahlen verfehlen → leer statt geraten.
Ausgabe: data/desk/pressemitteilungen.csv (je URL eine Zeile, neuere Läufe ergänzen nur).
"""
from __future__ import annotations

import argparse
import html as H
import re
import time
from pathlib import Path

import pandas as pd

from tools.desk_sources import _get

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
OUT = DATA / "pressemitteilungen.csv"
COLS = ["ticker", "accepted_utc", "url", "ex99_url", "umsatz_yoy", "eps", "eps_vorjahr", "prognose", "kernsaetze"]

_NUM = r"\$?\(?(-?\d{1,3}(?:,\d{3})*(?:\.\d+)?)\)?"


def html_to_text(s: str) -> str:
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h\d)>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = H.unescape(s).replace("\xa0", " ").replace("\u200b", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return re.sub(r"\n\s*\n+", "\n", s).strip()


def sentences(text: str) -> list[str]:
    t = re.sub(r"\s+", " ", text)
    return [x.strip() for x in re.split(r"(?<=[.;])\s+(?=[A-Z•\-])", t) if 20 < len(x.strip()) < 600]


def revenue_yoy(sents: list[str]) -> float | None:
    for s in sents:
        if re.search(r"(?i)\b(net sales|net revenue|total revenue|revenue|sales)\b", s):
            m = re.search(r"(?i)\b(increased|grew|rose|up|decreased|declined|fell|down)\b[^.%]{0,40}?(\d+(?:\.\d+)?)\s?(%|percent)", s)
            if m:
                v = float(m.group(2))
                return -v if m.group(1).lower() in ("decreased", "declined", "fell", "down") else v
    return None


def _v(x: str) -> float:
    return -float(x.strip("()")) if x.startswith("(") else float(x)


def eps_pair(sents: list[str]) -> tuple[float | None, float | None]:
    """Erster verwässerter EPS-Wert; Vorjahr nur, wenn ausdrücklich mit compared/versus/from verglichen."""
    for s in sents:
        if re.search(r"(?i)diluted (earnings|net income|eps)|earnings per diluted share|per diluted share|diluted eps", s) \
                and not re.search(r"(?i)impact|resulted in|non-gaap measures|excluding", s):
            m = re.search(r"\$(\(?-?\d+\.\d{2}\)?)[^$]{0,80}?\b(compared (?:to|with)|versus|vs\.?|from)\b[^$]{0,40}?\$(\(?-?\d+\.\d{2}\)?)", s)
            if m:
                return _v(m.group(1)), _v(m.group(3))
            m = re.search(r"\$(\(?-?\d+\.\d{2}\)?)", s)
            if m:
                return _v(m.group(1)), None
    return None, None


def _mid(a: str, b: str) -> float:
    return (float(a.replace(",", "")) + float(b.replace(",", ""))) / 2


def table_guidance(text: str) -> str | None:
    """Tabelle „Prior … Outlook | Updated … Outlook“: EPS-Spanne alt gegen neu (Mittelwert)."""
    if not re.search(r"(?i)prior[^\n]{0,40}(outlook|guidance)", text) or not re.search(r"(?i)(updated|new|current)[^\n]{0,40}(outlook|guidance)", text):
        return None
    m = re.search(r"(?is)diluted (?:earnings per share|eps)\W{0,40}\$(\d[\d,.]*)\s*(?:to|-|–)\s*\$(\d[\d,.]*)\W{0,40}\$(\d[\d,.]*)\s*(?:to|-|–)\s*\$(\d[\d,.]*)", text)
    if not m:
        return None
    alt, neu = _mid(m.group(1), m.group(2)), _mid(m.group(3), m.group(4))
    return "angehoben" if neu > alt * 1.001 else "gesenkt" if neu < alt * 0.999 else "bestätigt"


def headline_guidance(text: str) -> str | None:
    h = text[:700].lower()
    if re.search(r"rais(es|ed|ing)[^.\n]{0,60}(guidance|outlook|forecast)", h):
        return "angehoben"
    if re.search(r"(lower(s|ed)|cuts?|reduc(es|ed))[^.\n]{0,60}(guidance|outlook|forecast)", h):
        return "gesenkt"
    if re.search(r"(reaffirm|reiterat)\w*[^.\n]{0,60}(guidance|outlook)", h):
        return "bestätigt"
    return None


def guidance(sents: list[str]) -> tuple[str, list[str]]:
    hits = [s for s in sents if re.search(r"(?i)\b(outlook|guidance|expects?|forecast|full[- ]year|fiscal 20\d\d)\b", s)
            and not re.search(r"(?i)forward-looking|safe harbor|such as “outlook", s)]
    sig = "keines"
    for s in hits:
        l = s.lower()
        # Verb muss sich auf die Prognose beziehen: „raising our full-year guidance“ (≤ 6 Wörter dazwischen)
        m = re.search(r"\b(rais|increas|lift|upgrad)\w*\s+(?:[\w\-’'$.,%]+\s+){0,6}?(outlook|guidance|forecast)", l)
        if m and not re.search(r"expense|cost|capital expenditure|capex|tax rate", m.group(0)):   # Kostenprognose ≠ positiv
            sig = "angehoben"; break
        if re.search(r"\b(lower|reduc|cut|withdr[ae]w|trim)\w*\s+(?:[\w\-’'$.,%]+\s+){0,6}?(outlook|guidance|forecast)", l):
            sig = "gesenkt"; break
        if re.search(r"\b(reaffirm|reiterat|maintain|confirm)", l):
            sig = "bestätigt"
        elif sig == "keines" and re.search(r"\b(initiat|introduc|provid|issu)\w*\b.*(outlook|guidance)", l):
            sig = "eingeführt"
    return sig, hits[:2]


HEAD = re.compile(r"^EX-99\S*\s+\d+\s+\S+\s+EX-99\S*\s+Document\s+(?:Exhibit\s+99\.?\d*\s*)?")


def strip_head(s: str) -> str:
    """Kopf der EDGAR-Volltextfassung („EX-99.1 2 datei.htm EX-99.1 Document Exhibit 99.1“) entfernen."""
    return HEAD.sub("", s)


def parse_release(text: str) -> dict:
    ss = sentences(text)
    eps, eps0 = eps_pair(ss)
    sig, gs = guidance(ss)
    sig = headline_guidance(text) or table_guidance(text) or sig
    ss_k = [strip_head(s) for s in ss]       # Dokumentkopf der Anlage weg
    kern = list(dict.fromkeys([s for s in ss_k if re.search(r"(?i)net sales|revenue|diluted|comparable", s)][:2] + gs))
    return {"umsatz_yoy": revenue_yoy(ss), "eps": eps, "eps_vorjahr": eps0, "prognose": sig,
            "kernsaetze": " | ".join(k[:300] for k in kern[:4])}


def ex99_url(filing_url: str) -> str | None:
    base = filing_url.rsplit("/", 1)[0]
    items = _get(base + "/index.json").json()["directory"]["item"]
    names = [i["name"] for i in items if re.search(r"(?i)ex-?99|exhibit99|ex991|dex99", i["name"]) and
             i["name"].lower().endswith((".htm", ".html", ".txt"))]
    names.sort(key=lambda n: (not re.search(r"(?i)99[._-]?0?1|99d1|991", n), n))
    if not names:   # z. B. NVIDIA: „q3fy27pr.htm“
        names = [i["name"] for i in items if re.search(r"(?i)(pr|press|release|earnings)[^/]*\.htm", i["name"])
                 and not re.search(r"(?i)index|^r\d+\.htm", i["name"]) and i["name"] != filing_url.rsplit("/", 1)[1]]
    return f"{base}/{names[0]}" if names else None


def fetch(per_ticker: int = 2, src: Path = DATA / "earnings_8k.csv", out: Path = OUT, pause: float = 0.15) -> dict:
    d = pd.read_csv(src)
    have = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=COLS)
    done = set(have["url"])
    todo = d.sort_values("accepted_utc").groupby("ticker").tail(per_ticker)
    todo = todo[~todo["url"].isin(done)]
    rows, stat = [], {"neu": 0, "ohne_anlage": 0, "fehler": 0}
    for r in todo.itertuples():
        try:
            u = ex99_url(r.url)
            time.sleep(pause)
            if not u:
                stat["ohne_anlage"] += 1
                rows.append({"ticker": r.ticker, "accepted_utc": r.accepted_utc, "url": r.url, "ex99_url": "",
                             "prognose": "keine Anlage"})
                continue
            p = parse_release(html_to_text(_get(u).text))
            rows.append({"ticker": r.ticker, "accepted_utc": r.accepted_utc, "url": r.url, "ex99_url": u, **p})
            stat["neu"] += 1
            time.sleep(pause)
        except Exception:
            stat["fehler"] += 1
    if rows:
        new = pd.concat([have, pd.DataFrame(rows, columns=COLS)]).drop_duplicates("url", keep="last")
        new.sort_values(["ticker", "accepted_utc"]).to_csv(out, index=False)
    return stat


def latest(out: Path = OUT, n: int = 40) -> list[dict]:
    if not out.exists():
        return []
    d = pd.read_csv(out).sort_values("accepted_utc", ascending=False).head(n)
    return d.astype(object).where(d.notna(), None).to_dict("records")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--je-wert", type=int, default=2)
    a = ap.parse_args(argv)
    print(fetch(a.je_wert))


if __name__ == "__main__":
    main()
