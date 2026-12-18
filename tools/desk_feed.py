"""Meldungs-Feed mit Herkunft: Quelle, Veröffentlichungszeit, erster Abruf durch den Desk, neu/bekannt (07.12.2026).

Gegen Look-ahead: Für jede Meldung wird festgehalten, wann der Desk sie zum ersten Mal gesehen hat
(data/desk/feed_gesehen.csv, nur anhängen). Was beim Start dieses Protokolls schon im Bestand war, trägt den Vermerk
„bestand“ – der genaue Abrufzeitpunkt davor wurde nicht protokolliert, das wird nicht nachträglich erfunden.

Quellen: SEC EDGAR 8-K (Item 2.02 Ergebnisse) mit Annahmezeit der SEC, SEC Form 4 (Insider-Käufe/-Verkäufe) mit
Einreichungsdatum, FRED (Beobachtungsdatum; der Veröffentlichungstermin der Reihe wird nicht gespeichert).
Seit 11.12.2026 zusätzlich: SEC 6-K (Europa), Fed/EZB-Mitteilungen, GDELT-Konfliktschlagzeilen, Börsengänge (424B4); je Wert der Sektor.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
SEEN = DATA / "feed_gesehen.csv"

# Typische Verzögerung je Quelle (öffentliche Angaben der Anbieter / eigener Abrufrhythmus des Desks)
VERZOEGERUNG = {
    "Kurse (Yahoo Finance)": "Tagesschluss; Abruf im Tageslauf (Mo–Fr 13:39 und 22:41 Berlin) – keine Echtzeit",
    "SEC 8-K": "SEC-Annahmezeit; Abruf im Tageslauf",
    "SEC Form 4": "Einreichung bis 2 Werktage nach dem Geschäft (SEC-Regel); Abruf im Tageslauf",
    "FRED": "je Reihe 1 Tag bis 1 Monat hinter dem Beobachtungsdatum (Veröffentlichungsrhythmus der Quelle)",
    "Indizes (Yahoo Finance)": "Tagesschluss, nur Indikator",
    "Fed / EZB": "RSS der Notenbank; Abruf im Tageslauf",
    "GDELT": "Schlagzeilen der letzten 24 Std.; aus der Cloud oft gedrosselt (dann alter Stand)",
    "SEC 424B4": "aktuelle Prospekte der SEC (wenige Tage); Abruf im Tageslauf",
}



# 18.12.2026: 8-K-Items lesbar statt „Items 2.02,9.01“ (Bezeichnungen nach SEC Form 8-K, General Instructions B)
ITEMS = {"1.01": "Wesentlicher Vertrag", "1.02": "Vertrag beendet", "2.01": "Kauf/Verkauf von Vermögen",
         "2.02": "Quartalszahlen", "2.03": "Neue Finanzierungspflicht", "2.05": "Restrukturierungskosten",
         "2.06": "Wertminderung", "3.01": "Börsennotiz-Hinweis", "3.02": "Aktienausgabe ohne Registrierung",
         "5.02": "Wechsel in Vorstand/Aufsichtsrat", "5.03": "Satzungsänderung", "5.07": "Hauptversammlung: Abstimmung",
         "7.01": "Mitteilung (Reg FD)", "8.01": "Sonstige Mitteilung"}


def items_text(items) -> str:
    codes = [c.strip() for c in str(items).split(",") if c.strip() and c.strip() != "9.01"]   # 9.01 = nur Anlagen
    namen = [ITEMS.get(c, f"Item {c}") for c in codes]
    return " · ".join(namen) if namen else "Anlagen (Item 9.01)"

def _min(ts) -> str | None:
    """Erster Abruf laut eigenem Protokoll der Quelle (z. B. notenbank_gesehen.csv) im Feed-Format JJJJ-MM-TTTHH:MMZ."""
    t = pd.to_datetime(ts, utc=True, errors="coerce")
    return None if pd.isna(t) else t.strftime("%Y-%m-%dT%H:%MZ")


def _items(days: int = 30, today: pd.Timestamp | None = None) -> list[dict]:
    today = today or pd.Timestamp.now(tz="UTC")
    lo = today - pd.Timedelta(days=days)
    out = []
    p = DATA / "earnings_8k.csv"
    if p.exists():
        x = pd.read_csv(p)
        x["t"] = pd.to_datetime(x["accepted_utc"], utc=True, errors="coerce")
        pm = {}
        if (DATA / "pressemitteilungen.csv").exists():
            pm = {r["url"]: r for r in pd.read_csv(DATA / "pressemitteilungen.csv").to_dict("records")}
        for r in x[x["t"] >= lo].to_dict("records"):
            six = str(r.get("form")) == "6-K"
            q = pm.get(r["url"]) or {}
            extra = []
            if pd.notna(q.get("umsatz_yoy", float("nan"))):
                extra.append(f"Umsatz {q['umsatz_yoy']:+.1f} % J/J")
            if q.get("prognose") and q.get("prognose") not in ("keines", "keine Anlage"):
                extra.append(f"Prognose {q['prognose']}")
            out.append({"key": f"8K|{r['url']}", "art": "Ergebnismeldung (6-K)" if six else "Ergebnismeldung (8-K 2.02)",
                        "ticker": r["ticker"], "veroeffentlicht": r["accepted_utc"], "quelle": "SEC 6-K" if six else "SEC 8-K",
                        "url": q.get("ex99_url") if isinstance(q.get("ex99_url"), str) else r["url"],
                        "text": " · ".join(extra) or items_text(r["items"])})
    p = DATA / "insider" / "form4.csv"
    if p.exists():
        x = pd.read_csv(p)
        x = x[x["code"].isin(["P", "S"])]
        x["t"] = pd.to_datetime(x["filed"], utc=True, errors="coerce")
        x = x[x["t"] >= lo]
        g = (x.groupby(["url", "ticker", "code", "insider", "filed"], as_index=False)
             .agg(value=("value_usd", "sum"), role=("role", "first"), plan=("plan_10b5_1", "max")))
        for r in g.to_dict("records"):
            art = "Insider-Kauf" if r["code"] == "P" else "Insider-Verkauf"
            out.append({"key": f"F4|{r['url']}|{r['code']}|{r['insider']}", "art": art, "ticker": r["ticker"],
                        "veroeffentlicht": r["filed"], "quelle": "SEC Form 4", "url": r["url"],
                        "text": f"{r['insider']} ({r['role']}) {r['value']:,.0f} $".replace(",", ".")
                        + (" · Plan 10b5-1" if r["plan"] else "")})
    # Seit 11.12.2026 (Terminal Punkt 5, Nachrichten-Leiste): Notenbanken, GDELT-Schlagzeilen, Börsengänge
    p = DATA / "notenbank_gesehen.csv"
    if p.exists():
        x = pd.read_csv(p)
        x["t"] = pd.to_datetime(x["veroeffentlicht_utc"], utc=True, errors="coerce")
        for r in x[x["t"] >= lo].to_dict("records"):
            out.append({"key": f"CB|{r['id']}", "art": f"Notenbank ({r['quelle']})", "ticker": None,
                        "veroeffentlicht": r["veroeffentlicht_utc"], "quelle": r["quelle"], "url": r["url"], "text": r["titel"],
                        "gesehen_vorher": _min(r.get("erstmals_gesehen"))})
    p = DATA / "geo" / "gdelt_schlagzeilen.json"
    if p.exists():
        import json
        for r in json.loads(p.read_text(encoding="utf-8")):
            t = pd.to_datetime(r.get("zeit_utc"), format="%Y%m%dT%H%M%SZ", utc=True, errors="coerce")
            if pd.isna(t) or t < lo:
                continue
            out.append({"key": f"GD|{r['url']}", "art": "Schlagzeile (GDELT, Konflikt)", "ticker": None,
                        "veroeffentlicht": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "quelle": f"GDELT · {r.get('quelle', '')}",
                        "url": r["url"], "text": r["titel"]})
    p = DATA / "boersengaenge.csv"
    if p.exists():
        x = pd.read_csv(p)
        x["t"] = pd.to_datetime(x["prospekt_utc"], utc=True, errors="coerce")
        for r in x[x["t"] >= lo].to_dict("records"):
            out.append({"key": f"IPO|{r['cik']}", "art": "Börsengang (424B4)", "ticker": r["ticker"] if pd.notna(r["ticker"]) else None,
                        "veroeffentlicht": r["prospekt_utc"], "quelle": "SEC 424B4", "url": r["prospekt_url"],
                        "text": f"{r['name']} – {r['boerse'] if pd.notna(r['boerse']) else 'Börse offen'}, Erstregistrierung {r['erstregistrierung']}",
                        "gesehen_vorher": _min(r.get("erkannt_utc"))})
    md = DATA / "macro"
    if md.exists():
        for f in sorted(md.glob("*.csv")):
            d = pd.read_csv(f).dropna()
            d = d[pd.to_numeric(d.iloc[:, 1], errors="coerce").notna()]
            if not len(d):
                continue
            obs = str(d.iloc[-1, 0])[:10]
            out.append({"key": f"FRED|{f.stem}|{obs}", "art": "Makrodaten", "ticker": None, "veroeffentlicht": obs,
                        "quelle": "FRED", "url": f"https://fred.stlouisfed.org/series/{f.stem}",
                        "text": f"{f.stem} = {float(d.iloc[-1, 1]):g} (Beobachtung {obs})"})
    return out


def feed(days: int = 30, seen: Path = SEEN, now: pd.Timestamp | None = None, record: bool = True) -> list[dict]:
    """Meldungen der letzten `days` Tage mit erstmals_gesehen; „neu“ = vom Desk in den letzten 24 Stunden zuerst gesehen."""
    now = now or pd.Timestamp.now(tz="UTC")
    stamp = now.strftime("%Y-%m-%dT%H:%MZ")
    items = _items(days, now)
    old = pd.read_csv(seen, dtype=str) if seen.exists() else pd.DataFrame(columns=["key", "erstmals_gesehen"])
    known = dict(zip(old["key"], old["erstmals_gesehen"]))
    first_run = not len(old)
    new_rows = []
    for it in items:
        k = it["key"]
        if k not in known:
            # Wurde die Meldung schon vorher von einem anderen Desk-Protokoll gesehen, gilt dieser Zeitpunkt (11.12.2026)
            known[k] = "bestand" if first_run else (it.pop("gesehen_vorher", None) or stamp)
            new_rows.append({"key": k, "erstmals_gesehen": known[k]})
        it.pop("gesehen_vorher", None)
        it["erstmals_gesehen"] = known[k]
        it["neu"] = known[k] != "bestand" and now - pd.Timestamp(known[k]) < pd.Timedelta(hours=24)
    if record and new_rows:
        pd.DataFrame(new_rows).to_csv(seen, mode="a", header=not seen.exists(), index=False)
    uni = ROOT / "desk" / "universe.csv"
    sek = pd.read_csv(uni).set_index("ticker")["sector"].to_dict() if uni.exists() else {}
    for it in items:
        it["sektor"] = sek.get(it.get("ticker")) if it.get("ticker") else None
    items.sort(key=lambda r: str(r["veroeffentlicht"]), reverse=True)
    return items
