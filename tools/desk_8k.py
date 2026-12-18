"""Pressemitteilungen zu Quartalszahlen (SEC 8-K, Exhibit 99.1) automatisch auslesen.

Quelle: die 8-K-Meldungen mit Item 2.02 aus data/desk/earnings_8k.csv; je Meldung wird die Anlage EX-99.x (die
Pressemitteilung) aus dem SEC-Archiv geladen. Ausgelesen wird mit festen Textmustern (keine KI, nachprüfbar):
- Umsatzveränderung zum Vorjahr in %, wenn die Mitteilung sie im Satz nennt („net sales increased 7.8%“),
- verwässerter Gewinn je Aktie und Vorjahreswert („diluted EPS of $5.90 compared to $5.14“),
- Prognose-Signal: angehoben / gesenkt / bestätigt / eingeführt / gegeben (Zahlen ohne Richtungswort, seit 18.12.2026) / keines – aus Sätzen mit outlook/guidance/expects,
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
COLS = ["ticker", "accepted_utc", "url", "ex99_url", "umsatz_yoy", "eps", "eps_vorjahr", "prognose", "kernsaetze", "prognose_zahlen"]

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


SEGMENT = re.compile(r"(?i)\b(cloud|aws|azure|segment|division|services revenue|subscription|product revenue|iphone|mac|"
                     r"data center|gaming|international|organic|constant currency|comparable|same[- ]store|comps?|"
                     r"backlog|bookings|remaining performance|advertising|search|youtube|card|payments volume)\b")


def revenue_yoy(sents: list[str]) -> float | None:
    """Umsatzwachstum des Gesamtunternehmens: Sätze mit „total revenue / net sales / revenue of $…“ zuerst, Sätze über
    Sparten (Cloud, AWS, Segment, vergleichbare Flächen …) nur, wenn es nichts anderes gibt (Vermessung 07.12.2026)."""
    best = None
    for i, s in enumerate(sents[:120]):
        k = re.search(r"(?i)\b(total (?:net )?revenues?|total net sales|net sales|net revenues?|consolidated revenues?|revenues?|sales)\b", s)
        if not k:
            continue
        if re.search(r"(?i)(percentage of|% of|percent of)\s*(total )?(net )?$", s[max(0, k.start() - 25):k.start()]):
            continue  # „As a percentage of net sales, gross profit increased to 40.5%“ ist eine Marge (Vermessung 07.12.2026)
        m = re.search(r"(?i)\b(increased|grew|rose|up|decreased|declined|fell|down)\b(?!\s+to\b)[^.%]{0,40}?(\d+(?:\.\d+)?)\s?(%|percent)", s[k.start():k.start() + 220])
        if not m:
            continue
        v = float(m.group(2))
        v = -v if m.group(1).lower() in ("decreased", "declined", "fell", "down") else v
        seg = bool(SEGMENT.search(s[max(0, k.start() - 60):k.start() + m.end()]))  # nur bis zur Zahl, nicht der Nachbar-Stichpunkt
        score = (0 if seg else 2) + (1 if re.search(r"(?i)total|consolidated|net sales|revenues? of \$|revenue was \$", s) else 0)
        if best is None or score > best[0]:
            best = (score, i, v)
        if score >= 3:
            break
    return None if best is None else best[2]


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
        if re.search(r"\bwithdr[ae]w\w*\s+(?:[\w\-’'$.,%]+\s+){0,6}?(outlook|guidance|forecast)", l):   # z. B. wegen Übernahme (ZS 23.11.2026)
            sig = "zurückgezogen"; break
        m2 = re.search(r"\b(lower|reduc|cut|trim)\w*\s+(?:[\w\-’'$.,%]+\s+){0,6}?(outlook|guidance|forecast)[^.]{0,60}", l)
        # Kostenprognose gesenkt ≠ negativ (HOOD 28.10.2026: „lowering the top end of … expenses outlook“) – 12.12.2026
        if m2 and not re.search(r"expense|cost|opex|capital expenditure|capex|tax rate|sbc|efficien|savings", l):
            sig = "gesenkt"; break
        # „updating our full-year outlook to reflect softer sales trends“ (LULU 08.12.2026) – Richtung aus dem Grund
        u = re.search(r"\b(updat|revis|adjust)\w*\s+(?:[\w\-’'$.,%]+\s+){0,6}?(outlook|guidance|forecast)[^.]{0,80}", l)
        if u and re.search(r"soft|weak|lower|slow|challeng|pressure|declin|headwind", u.group(0)):
            sig = "gesenkt"; break
        if u and re.search(r"strong|higher|better|outperform|momentum|ahead", u.group(0)):
            sig = "angehoben"; break
        # „maintain“ nur, wenn es sich auf die Prognose bezieht (nicht „maintaining a disciplined approach“)
        if re.search(r"\b(reaffirm|reiterat|confirm)", l) or re.search(
                r"\bmaintain\w*\s+(?:[\w\-’'$.,%]+\s+){0,4}?(outlook|guidance|forecast)", l):
            sig = "bestätigt"
        elif sig == "keines" and re.search(r"\b(initiat|introduc|provid|issu)\w*\b.*(outlook|guidance)", l):
            sig = "eingeführt"
    # 18.12.2026: Zahlen-Prognose ohne Vergleichswort (NET/ANET/APP/KLAC: „For the fourth quarter … we expect: Revenue of $3.9 - $4.0 billion“)
    # war bisher „keines“ – jetzt „gegeben“ (Prognose vorhanden, Richtung gegenüber der alten Prognose offen).
    if sig == "keines" and any(re.search(r"(?i)\b(we expect|is expected to be|are expected to be|guidance summary|following details our guidance)\b", s)
                               and re.search(r"\d", s) for s in hits):
        sig = "gegeben"
    return sig, hits[:2]


HEAD = re.compile(r"^EX-99\S*\s+\d+\s+\S+\s+EX-99\S*\s+Document\s+(?:Exhibit\s+99\.?\d*\s*)?")


def strip_head(s: str) -> str:
    """Kopf der EDGAR-Volltextfassung („EX-99.1 2 datei.htm EX-99.1 Document Exhibit 99.1“) entfernen."""
    return HEAD.sub("", s)


# „and“ nur nach „between“ (sonst „$207 million and $0.03“ = zwei Werte, keine Spanne; MSFT 12.12.2026)
RANGE = re.compile(r"(?i)(\$\s?\d[\d,.]*\s*(?:billion|million|bn|b|m)?\s*(?:to|-|–)\s*\$?\s?\d[\d,.]*\s*(?:billion|million|bn|b|m)?"
                   r"|between\s+\$?\s?\d[\d,.]*\s*(?:%|billion|million)?\s*and\s+\$?\s?\d[\d,.]*\s*(?:%|billion|million)?"
                   r"|\d[\d,.]*\s*%\s*(?:to|-|–)\s*\d[\d,.]*\s*%|\$\s?\d[\d,.]*\s*(?:billion|million)?\s*(?:±|\+/-|plus or minus)\s*\$?\s?\d[\d,.]*)")
GKEY = re.compile(r"(?i)\b(outlook|guidance|expects?|expected|anticipates?|forecast|full[- ]year|fiscal (?:year )?20\d\d|for (?:the )?(?:first|second|third|fourth) quarter)\b")


def prognose_zahlen(sents: list[str], n: int = 3) -> str:
    """Bis zu `n` Sätze mit Prognose-Bezug **und** Zahlenspanne (12.12.2026: „$1.85 to $1.93“, „4.9% to 5.2%“, „$61.5 billion ± $1.5 billion“).
    Nur Wortlaut aus der Primärquelle (gekürzt), keine Deutung."""
    out = []
    for s in sents:
        if GKEY.search(s) and RANGE.search(s) and not re.search(r"(?i)forward-looking|safe harbor|prior year period", s):
            t = strip_head(s).strip()
            m = RANGE.search(t)
            a = max(0, m.start() - 140)
            out.append(("…" if a else "") + t[a:m.end() + 80].strip())
        if len(out) >= n:
            break
    return " | ".join(dict.fromkeys(out))


def parse_release(text: str) -> dict:
    ss = sentences(text)
    eps, eps0 = eps_pair(ss)
    sig, gs = guidance(ss)
    sig = headline_guidance(text) or table_guidance(text) or sig
    ss_k = [strip_head(s) for s in ss]       # Dokumentkopf der Anlage weg
    kern = list(dict.fromkeys([s for s in ss_k if re.search(r"(?i)net sales|revenue|diluted|comparable", s)][:2] + gs))
    return {"umsatz_yoy": revenue_yoy(ss), "eps": eps, "eps_vorjahr": eps0, "prognose": sig,
            "kernsaetze": " | ".join(k[:300] for k in kern[:4]), "prognose_zahlen": prognose_zahlen(ss)}


def ex99_url(filing_url: str) -> str | None:
    base = filing_url.rsplit("/", 1)[0]
    items = _get(base + "/index.json").json()["directory"]["item"]
    names = [i["name"] for i in items if re.search(r"(?i)ex-?99|exhibit99|ex991|dex99|x99[._-]?\d", i["name"]) and   # „wday-10312026x991.htm“ (18.12.2026)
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


HIST_OUT = DATA / "pressemitteilungen_historie.csv"


def fetch_history(since: str = "2015-06-01", out: Path = HIST_OUT) -> dict:
    """Alle Ergebnis-Pressemitteilungen seit `since` für das Backtest-Labor (B5, PREREG-Nachtrag 07.12.2026).
    Inkrementell: schon gelesene Meldungen werden übersprungen."""
    src = pd.read_csv(DATA / "earnings_8k.csv")
    src = src[(src["form"] == "8-K") & (src["accepted_utc"] >= since)]
    tmp = DATA / "_earnings_8k_hist_src.csv"
    src.to_csv(tmp, index=False)
    try:
        return fetch(per_ticker=10_000, src=tmp, out=out, pause=0.11)
    finally:
        tmp.unlink(missing_ok=True)


def reparse(out: Path = OUT, pause: float = 0.12) -> dict:
    """Alle gespeicherten Anlagen mit dem aktuellen Leser neu lesen (nach einer Leser-Korrektur; nur SEC-Abrufe)."""
    d = pd.read_csv(out)
    stat = {"neu_gelesen": 0, "fehler": 0, "umsatz_geaendert": 0}
    for i, r in d.iterrows():
        if not isinstance(r["ex99_url"], str) or not r["ex99_url"]:
            continue
        try:
            p = parse_release(html_to_text(_get(r["ex99_url"]).text))
        except Exception:
            stat["fehler"] += 1
            continue
        alt = r["umsatz_yoy"]
        for k, v in p.items():
            d.at[i, k] = v
        stat["neu_gelesen"] += 1
        stat["umsatz_geaendert"] += int(not ((pd.isna(alt) and p["umsatz_yoy"] is None) or alt == p["umsatz_yoy"]))
        time.sleep(pause)
    d.to_csv(out, index=False)
    return stat


def latest(out: Path = OUT, n: int = 40) -> list[dict]:
    if not out.exists():
        return []
    d = pd.read_csv(out).sort_values("accepted_utc", ascending=False).head(n)
    return d.astype(object).where(d.notna(), None).to_dict("records")


def validate(out: Path = OUT, fund: Path = DATA / "fundamentals.csv") -> dict:
    """Vergleich mit einer unabhängigen Quelle (SEC XBRL, tools/desk_sources.fetch_fundamentals): für die jüngste
    Pressemitteilung je Wert, die 5–75 Tage nach dem XBRL-Quartalsende kam, Umsatz J/J (±1,5 Pp.) und verwässertes EPS
    (±0,02 $ oder ±2 %). Liefert Abdeckung und Trefferquote – ehrliches Maß für den Muster-Leser."""
    pm, fu = pd.read_csv(out), pd.read_csv(fund)
    pm["t"] = pd.to_datetime(pm["accepted_utc"], utc=True).dt.tz_localize(None)
    rows = []
    for f in fu.to_dict("records"):
        qe = pd.Timestamp(f["quartal_ende"])
        g = pm[(pm["ticker"] == f["ticker"]) & (pm["t"] > qe + pd.Timedelta(days=5)) & (pm["t"] < qe + pd.Timedelta(days=75))]
        if g.empty:
            continue
        r = g.sort_values("t").iloc[-1]
        x_u = None if pd.isna(f["umsatz_yoy"]) else 100 * f["umsatz_yoy"]
        x_e = None if pd.isna(f.get("eps_verwaessert_q")) else f["eps_verwaessert_q"]
        p_u = None if pd.isna(r["umsatz_yoy"]) else r["umsatz_yoy"]
        p_e = None if pd.isna(r["eps"]) else r["eps"]
        rows.append({"ticker": f["ticker"], "quartal_ende": f["quartal_ende"], "pm_umsatz": p_u, "xbrl_umsatz": x_u,
                     "umsatz_ok": None if p_u is None or x_u is None else abs(p_u - x_u) <= 1.5,
                     "pm_eps": p_e, "xbrl_eps": x_e,
                     "eps_ok": None if p_e is None or x_e is None else abs(p_e - x_e) <= max(0.02, 0.02 * abs(x_e)),
                     "url": r["ex99_url"]})
    d = pd.DataFrame(rows)
    q = lambda c: (int(d[c].notna().sum()), int((d[c] == True).sum())) if len(d) else (0, 0)   # noqa: E712
    return {"vergleichbar": len(d), "umsatz": q("umsatz_ok"), "eps": q("eps_ok"),
            "umsatz_fehlt_pm": int((d["pm_umsatz"].isna() & d["xbrl_umsatz"].notna()).sum()) if len(d) else 0,
            "eps_fehlt_pm": int((d["pm_eps"].isna() & d["xbrl_eps"].notna()).sum()) if len(d) else 0, "tabelle": d}


def report(path: Path = ROOT / "docs" / "desk" / "pruefung_8k.md") -> dict:
    v = validate()
    d = v.pop("tabelle")
    pct = lambda a: f"{a[1]} von {a[0]} ({100 * a[1] / a[0]:.0f} %)" if a[0] else "–"
    bad = d[(d["umsatz_ok"] == False) | (d["eps_ok"] == False)]   # noqa: E712
    txt = f"""# Prüfung des Pressemitteilungs-Lesers (tools/desk_8k.py)

Stand {pd.Timestamp.now().strftime("%d.%m.%Y")}. Vergleich der jüngsten gelesenen Ergebnis-Pressemitteilung je Wert mit den
strukturierten SEC-XBRL-Zahlen desselben Quartals (tools/desk_sources, `data/desk/fundamentals.csv`).
Toleranz: Umsatz J/J ± 1,5 Prozentpunkte, verwässertes EPS ± 0,02 $ bzw. ± 2 %.

| | Ergebnis |
|---|---|
| Vergleichbare Werte | {v["vergleichbar"]} |
| Umsatz J/J übereinstimmend | {pct(v["umsatz"])} |
| Umsatz nicht gelesen (XBRL hat ihn) | {v["umsatz_fehlt_pm"]} |
| EPS übereinstimmend | {pct(v["eps"])} |
| EPS nicht gelesen (XBRL hat ihn) | {v["eps_fehlt_pm"]} |

**Folgerung:** Der Textmuster-Leser trifft beim EPS meist, wenn er einen Wert findet, liest ihn aber oft nicht. Beim Umsatz
greift er manchmal eine Sparte (Cloud, vergleichbare Flächen) statt des Gesamtumsatzes. Auch XBRL ist nicht fehlerfrei
(einzelne Quartalswerte werden aus Jahreszahlen abgeleitet). Deshalb zeigt die App Umsatz und EPS **vorrangig aus SEC XBRL**;
aus der Pressemitteilung kommen das **Prognose-Signal** und die Kernsätze (mit Link zur Quelle). Vor jeder Verwendung im
Urteil die Quelle öffnen.

## Abweichungen ({len(bad)})

""" + (bad[["ticker", "quartal_ende", "pm_umsatz", "xbrl_umsatz", "pm_eps", "xbrl_eps"]].round(2)
          .to_markdown(index=False) if len(bad) else "keine") + "\n"
    path.write_text(txt, encoding="utf-8")
    return v


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--je-wert", type=int, default=2)
    ap.add_argument("--neu-lesen", action="store_true", help="alle gespeicherten Anlagen mit dem aktuellen Leser neu lesen")
    a = ap.parse_args(argv)
    print(reparse() if a.neu_lesen else fetch(a.je_wert))


if __name__ == "__main__":
    main()
