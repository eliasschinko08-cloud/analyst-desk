"""News & Auswirkung (13.12.2026, Nutzer: „Seite direkt am Anfang, ALLE relevanten News, die meine Käufe beeinflussen
können, mit Analyse, welchen Impact es haben könnte“).

Sammelt alle Meldungen, die der Desk ohnehin hat, und gibt jeder eine **regelbasierte** Einschätzung (Richtung, Stärke,
Begründung). Die Regeln stehen unten offen in `REGELN` und in der App. Es ist **keine Prognose und kein Signal**: die
Stichwort-Regeln für Schlagzeilen sind grob, und keine dieser Einschätzungen ist auf Trefferquote getestet.

Quellen (alle schon im Desk): Feed (SEC Form 4, 8-K 2.02, Fed/EZB, Makrodaten, GDELT, 424B4), gelesene Pressemitteilungen
(Prognose angehoben/gesenkt …), Finnhub-Firmennachrichten (Schlagzeilen), Zahlentermine, Wirtschaftskalender.

Welche Werte „deine“ sind, entscheidet die App: Desk-Ideen, Papierdepot und Watchlist liefert dieses Modul mit, das eigene
Depot kommt in der App aus dem Depot-Speicher des Nutzers dazu. Gleiche Branche = schwächerer Bezug.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

REGELN = [
    ("Zahlen mit Prognose angehoben / gesenkt", "positiv / negativ, stark", "Prognoseänderungen bewegen Kurse am stärksten (Pressemitteilung, SEC 8-K Anlage 99)."),
    ("Zahlen ohne Prognoseänderung", "unklar, mittel", "Richtung entscheidet die Kursreaktion gegen die Erwartung – erst am Folgetag ablesbar."),
    ("Zahlentermin in ≤ 7 Tagen (≤ 21 Tage)", "Risiko, stark (mittel)", "Kurslücke möglich; für neue Ideen gilt die Termin-Sperre."),
    ("Insider-Kauf (offener Markt)", "positiv, mittel – stark bei CEO/CFO ≥ 250 T$", "Käufe aus eigenem Geld sind das aussagekräftigere Insider-Signal."),
    ("Insider-Verkauf mit Plan 10b5-1", "neutral, gering", "Vorab festgelegt – meist Steuern/Diversifikation."),
    ("Insider-Verkauf ohne Plan, CEO/CFO ≥ 1 Mio $", "negativ, gering", "Schwaches Signal; Verkäufe haben viele Gründe."),
    ("Schlagzeile mit Stichwort (Herabstufung, Klage, Ermittlung, Rückruf, verfehlt, senkt …)", "negativ, gering–mittel", "Grobe Stichwortregel auf Englisch; Text vor Verwendung lesen."),
    ("Schlagzeile mit Stichwort (Hochstufung, übertrifft, hebt an, Rekord, Rückkauf, Zulassung, Auftrag …)", "positiv, gering–mittel", "Grobe Stichwortregel; Text vor Verwendung lesen."),
    ("Notenbank (Fed / EZB), Makrodaten, Wirtschaftstermine", "Markt, unklar, mittel (Fed, CPI, Arbeitsmarkt) / gering", "Wirkt auf alle Positionen, über Zinsen besonders auf Wachstumswerte."),
    ("Geopolitik (GDELT-Konflikt-Schlagzeilen)", "Markt, unklar, gering", "Nur Hintergrund; Ampel berücksichtigt die Lage."),
    ("Allgemeine Marktnachricht mit Thema Fed/Inflation/Zölle/Konjunktur (sonst Öl, Geopolitik, Anleihen, KI/Chips …)", "Markt, mittel (sonst gering)", "Nur Meldungen mit Markt-Stichwort; Richtung nur bei eindeutigem Stichwort."),
]

NEG = [(r"\bdowngrad", 2, "Herabstufung"), (r"\bcuts? (its )?(guidance|forecast|outlook|price target)", 2, "Prognose/Kursziel gesenkt"),
       (r"\blowers? (its )?(guidance|forecast|outlook|price target)", 2, "Prognose/Kursziel gesenkt"), (r"\bmiss(es|ed)?\b", 2, "Erwartung verfehlt"),
       (r"\blawsuit|\bsued\b|\bsues\b", 1, "Klage"), (r"\bprobe\b|\binvestigation\b|\bsubpoena", 2, "Ermittlung"), (r"\brecall", 2, "Rückruf"),
       (r"\bplunge|\bslump|\btumble|\bsinks?\b|\bfalls?\b \d", 1, "Kurssturz"), (r"\bwarns?\b|\bwarning\b", 1, "Warnung"),
       (r"\blayoffs?\b|\bjob cuts\b", 1, "Stellenabbau"), (r"\bdelay(s|ed)?\b", 1, "Verzögerung"), (r"\bhalt(s|ed)?\b", 1, "Stopp"),
       (r"\bresign", 1, "Rücktritt"), (r"\bshort seller|\bshort report", 2, "Leerverkäufer-Bericht"), (r"\bdefault|\bbankrupt", 2, "Zahlungsausfall")]
POS = [(r"\bupgrad", 2, "Hochstufung"), (r"\braises? (its )?(guidance|forecast|outlook|price target)", 2, "Prognose/Kursziel angehoben"),
       (r"\bboosts? (its )?(guidance|forecast|outlook)", 2, "Prognose angehoben"), (r"\bbeats?\b|\btops? (estimates|expectations)", 2, "Erwartung übertroffen"),
       (r"\brecord\b", 1, "Rekord"), (r"\bbuybacks?|\brepurchase", 1, "Aktienrückkauf"), (r"\bapprov(al|ed|es)\b", 2, "Zulassung/Genehmigung"),
       (r"\bwins?\b.*\b(contract|deal|order)|\bawarded\b", 1, "Auftrag"), (r"\bpartnership\b", 1, "Partnerschaft"),
       (r"\bsurge|\bjumps?\b|\bsoars?\b|\brall(y|ies)\b", 1, "Kurssprung"), (r"\bacquire[sd]?\b|\btakeover\b|\bbuyout\b", 1, "Übernahme")]

# 13.12.2026: deutsche Schlagzeilen (Europa-Werte kommen über GDELT oft auf Deutsch)
NEG += [(r"herabgestuft|abgestuft|\bsenkt\b.*(prognose|ausblick|kursziel|ziel)|prognose(senkung| gesenkt)", 2, "Prognose/Kursziel gesenkt"),
        (r"gewinnwarnung", 2, "Gewinnwarnung"), (r"verfehlt", 2, "Erwartung verfehlt"), (r"\bklage\b|verklagt", 1, "Klage"),
        (r"ermittlung|razzia", 2, "Ermittlung"), (r"rückruf", 2, "Rückruf"), (r"bricht ein|einbruch|stürzt|absturz|sackt ab|kursrutsch", 1, "Kurssturz"),
        (r"warnt\b", 1, "Warnung"), (r"stellenabbau|streicht .*stellen", 1, "Stellenabbau"), (r"\bverzöger", 1, "Verzögerung"),
        (r"rücktritt|tritt zurück", 1, "Rücktritt"), (r"insolvenz|pleite", 2, "Zahlungsausfall")]
POS += [(r"hochgestuft|heraufgestuft|\bhebt\b.*(prognose|ausblick|kursziel|ziel)|prognose(anhebung| angehoben)", 2, "Prognose/Kursziel angehoben"),
        (r"übertrifft|übertroffen", 2, "Erwartung übertroffen"), (r"\brekord", 1, "Rekord"), (r"aktienrückkauf|rückkaufprogramm", 1, "Aktienrückkauf"),
        (r"zulassung|genehmigt", 2, "Zulassung/Genehmigung"), (r"auftrag\b|großauftrag|erhält .*auftrag", 1, "Auftrag"),
        (r"springt|steigt kräftig|kurssprung|haussiert", 1, "Kurssprung"), (r"übernahme|übernimmt", 1, "Übernahme"), (r"gewinnt .*klage", 1, "Rechtsstreit gewonnen")]

WICHTIGE_TERMINE = ("FOMC", "Zinsentscheid", "CPI", "Arbeitsmarkt", "Payroll", "Nonfarm", "EZB")


def _num(text: str) -> float | None:
    """„980.905 $“ → 980905 (deutsche Tausenderpunkte)."""
    m = re.search(r"([\d.]+(?:,\d+)?)\s*\$", text or "")
    if not m:
        return None
    try:
        return float(m.group(1).replace(".", "").replace(",", "."))
    except ValueError:
        return None


def schlagzeile(titel: str) -> tuple[str, int, list[str]]:
    t = (titel or "").lower()
    n = [(w, lab) for pat, w, lab in NEG if re.search(pat, t)]
    p_ = [(w, lab) for pat, w, lab in POS if re.search(pat, t)]
    sn, sp = sum(w for w, _ in n), sum(w for w, _ in p_)
    treffer = list(dict.fromkeys(lab for _, lab in n + p_))
    if sn and sp:
        return "gemischt", min(2, max(sn, sp)), treffer
    if sn:
        return "negativ", min(2, sn), treffer
    if sp:
        return "positiv", min(2, sp), treffer
    return "unklar", 1, []


def _feed_item(x: dict, pm: dict) -> dict | None:
    art, text, tk = x.get("art", ""), x.get("text", "") or "", x.get("ticker") or None
    base = {"zeit": str(x.get("veroeffentlicht", ""))[:16], "ticker": tk, "art": art, "titel": text or art, "url": x.get("url", ""),
            "quelle": x.get("quelle", ""), "sektor": x.get("sektor") or ""}
    if art.startswith("Ergebnismeldung"):
        p = pm.get(tk) or {}
        prog = (p.get("prognose") or "").lower()
        ums = p.get("umsatz_yoy")
        zus = (f"Umsatz {ums:+.1f} % J/J" if isinstance(ums, (int, float)) else "")
        if prog.startswith("angehoben"):
            r, s, b = "positiv", 3, "Prognose angehoben"
        elif prog.startswith("gesenkt"):
            r, s, b = "negativ", 3, "Prognose gesenkt"
        elif prog.startswith("bestätigt"):
            r, s, b = "unklar", 2, "Prognose bestätigt – Reaktion hängt an der Erwartung"
        else:
            r, s, b = "unklar", 2, "Zahlen veröffentlicht – Richtung entscheidet die Kursreaktion"
        return {**base, "kategorie": "Firma", "titel": "Quartalszahlen" + (f": {zus}" if zus else "") + (f" · Prognose {prog}" if prog and prog != "keines" else ""),
                "richtung": r, "staerke": s, "begruendung": b}
    if art == "Insider-Kauf":
        v = _num(text) or 0
        chef = bool(re.search(r"CEO|CFO|Chief Executive|Chief Financial", text))
        s = 3 if chef and v >= 250_000 else 2
        return {**base, "kategorie": "Firma", "richtung": "positiv", "staerke": s,
                "begruendung": "Insider kauft mit eigenem Geld" + (" (CEO/CFO, ≥ 250 T$)" if s == 3 else "")}
    if art == "Insider-Verkauf":
        v = _num(text) or 0
        if "10b5-1" in text:
            return {**base, "kategorie": "Firma", "richtung": "neutral", "staerke": 1, "begruendung": "Verkauf nach vorab festgelegtem Plan (10b5-1)"}
        chef = bool(re.search(r"CEO|CFO|Chief Executive|Chief Financial", text))
        if chef and v >= 1_000_000:
            return {**base, "kategorie": "Firma", "richtung": "negativ", "staerke": 1, "begruendung": "Großer Verkauf der Firmenspitze ohne Plan – schwaches Signal"}
        return {**base, "kategorie": "Firma", "richtung": "neutral", "staerke": 1, "begruendung": "Insider-Verkauf – meist kein Signal"}
    if art.startswith("Notenbank"):
        fed = "Fed" in art
        return {**base, "ticker": None, "kategorie": "Markt", "richtung": "unklar", "staerke": 2 if fed else 1,
                "begruendung": "Zinspfad wirkt auf alle Positionen" + (" (Fed: stärkster Einfluss auf US-Aktien)" if fed else "")}
    if art == "Makrodaten":
        return {**base, "ticker": None, "kategorie": "Markt", "richtung": "unklar", "staerke": 1, "begruendung": "Konjunkturdaten – Hintergrund für Zinsen und Ampel"}
    if "GDELT" in art:
        return {**base, "ticker": None, "kategorie": "Markt", "richtung": "unklar", "staerke": 1, "begruendung": "Geopolitik – nur Hintergrund"}
    if "Börsengang" in art:
        return {**base, "kategorie": "Firma", "richtung": "neutral", "staerke": 1, "begruendung": "Börsengang – betrifft eigene Positionen nur indirekt"}
    return None


MARKT = [(r"\bfed\b|\bfomc\b|powell|rate (cut|hike)|interest rates?", "Zinsen/Fed"), (r"inflation|\bcpi\b|\bpce\b|consumer prices|producer prices", "Inflation"),
         (r"tariff|trade war|sanction|export (ban|control)", "Zölle/Handel"), (r"recession|jobs report|payroll|unemployment|gdp", "Konjunktur"),
         (r"\boil\b|opec|crude", "Öl"), (r"\bwar\b|attack|missile|ceasefire|military", "Geopolitik"), (r"treasury|yields?|bond market", "Anleihen"),
         (r"\bchips?\b|semiconductor|nvidia|ai (stocks|trade|spending|capex|bubble)|data cent(er|re)", "KI/Chips"), (r"\bbanks?\b|credit market|private credit|\bdefault", "Banken/Kredit"), (r"government shutdown|debt ceiling|(u\.s\.|us|federal) budget|deficit", "US-Haushalt")]


def _markt_nachrichten(ab: str, path: Path | None = None) -> list[dict]:
    """Allgemeine Marktnachrichten (Finnhub general): nur Meldungen mit Markt-Stichwort, Stärke 2 bei Fed/Inflation/Zöllen/Konjunktur."""
    p = path or ROOT / "data" / "desk" / "finnhub" / "allgemein.csv"
    if not p.exists():
        return []
    out = []
    for x in pd.read_csv(p).fillna("").to_dict("records"):
        if str(x["zeit_utc"])[:10] < ab:
            continue
        t = str(x["titel"]).lower()
        th = [lab for pat, lab in MARKT if re.search(pat, t)]
        if not th:
            continue
        r, _, tr = schlagzeile(x["titel"])
        out.append({"zeit": str(x["zeit_utc"])[:16], "ticker": None, "sektor": "", "art": "Marktnachricht", "kategorie": "Markt",
                    "titel": x["titel"], "url": x["url"], "quelle": f"{x['quelle']} via Finnhub", "richtung": r if r != "unklar" else "unklar",
                    "staerke": 2 if set(th) & {"Zinsen/Fed", "Inflation", "Zölle/Handel", "Konjunktur"} else 1,
                    "begruendung": "Thema: " + ", ".join(th) + (" · Stichwort: " + ", ".join(tr) if tr else "") + " – wirkt marktweit"})
    return out


def _positionen() -> dict:
    out = {"idee": [], "papier": [], "watchlist": [], "depot": []}
    try:                                                         # Kürzel aus dem eigenen Depot (desk/depot_ticker.txt, ohne Mengen)
        from tools.desk_firmennews import depot_lesen
        out["depot"] = sorted({t for t, _ in depot_lesen()})
    except Exception:
        pass
    try:
        from tools.desk_abend import offene_ideen
        out["idee"] = sorted(set(offene_ideen()))
    except Exception:
        pass
    try:
        from tools import desk_paper as PP
        out["papier"] = sorted({p["ticker"] for p in PP.simulate_book().get("positionen", []) if p.get("status") in ("offen", "wartet")})
    except Exception:
        pass
    try:
        wl = (ROOT / "desk" / "watchlist.md").read_text(encoding="utf-8").split("## Archiv")[0]
        out["watchlist"] = sorted(set(re.findall(r"^\| \*\*([A-Z][A-Z.]{0,6})\*\*", wl, flags=re.M)))
    except Exception:
        pass
    return out


def impact(q: dict, heute: date | None = None, tage: int = 14) -> dict:
    """q = data.json['quant'] (Feed, Finnhub, Pressemitteilungen, Termine, Wirtschaftskalender)."""
    heute = heute or datetime.now(timezone.utc).date()
    ab = (heute - timedelta(days=tage)).isoformat()
    try:
        u = pd.read_csv(ROOT / "desk" / "universe.csv", dtype=str).fillna("")
        sek = dict(zip(u["ticker"], u["sector"]))
        namen = dict(zip(u["ticker"], u["name"]))
    except Exception:
        sek, namen = {}, {}
    pm = {}
    for p in q.get("pressemitteilungen") or []:
        pm.setdefault(p.get("ticker"), p)
    items = []
    for x in q.get("feed") or []:
        if str(x.get("veroeffentlicht", "")) < ab:
            continue
        it = _feed_item(x, pm)
        if it:
            items.append(it)
    for tk, v in (q.get("finnhub") or {}).items():
        for n in v.get("nachrichten") or []:
            if str(n.get("zeit_utc", ""))[:10] < ab:
                continue
            r, s, tr = schlagzeile(n.get("titel", ""))
            items.append({"zeit": str(n.get("zeit_utc", ""))[:16].replace("T", " "), "ticker": tk, "sektor": sek.get(tk, ""), "art": "Schlagzeile",
                          "kategorie": "Firma", "titel": n.get("titel", ""), "url": n.get("url", ""), "quelle": (n.get("quelle") or "") + ("" if " via " in str(n.get("quelle") or "") else " via Finnhub"),
                          "richtung": r, "staerke": s,
                          "begruendung": ("Stichwort: " + ", ".join(tr)) if tr else "Kein eindeutiges Stichwort – Text lesen"})
    for n in _markt_nachrichten(ab):
        items.append(n)
    for tk, t in (q.get("termine") or {}).items():
        try:
            d = date.fromisoformat(str(t.get("datum", ""))[:10])
        except ValueError:
            continue
        bis = (d - heute).days
        if 0 <= bis <= 21:
            s = 3 if bis <= 7 else 2
            kons = t.get("eps_konsens")
            items.append({"zeit": d.isoformat(), "ticker": tk, "sektor": sek.get(tk, ""), "art": "Zahlentermin", "kategorie": "Termin",
                          "titel": f"Quartalszahlen in {bis} Tagen ({d.strftime('%d.%m.')}" + (f", {t.get('zeit')}" if t.get("zeit") and t.get("zeit") != "unbekannt" else "") + ")"
                                   + (f" · EPS-Konsens {kons:.2f}" if isinstance(kons, (int, float)) else ""),
                          "url": "", "quelle": t.get("quelle", ""), "richtung": "Risiko", "staerke": s,
                          "begruendung": "Kurslücke in beide Richtungen möglich; keine neue Idee in der Termin-Sperre"})
    for w in q.get("wirtschaftskalender") or []:
        tb = w.get("tage_bis")
        if tb is None or not (0 <= tb <= 10):
            continue
        wichtig = any(k.lower() in str(w.get("ereignis", "")).lower() for k in WICHTIGE_TERMINE)
        items.append({"zeit": str(w.get("datum", "")), "ticker": None, "sektor": "", "art": "Wirtschaftstermin", "kategorie": "Termin",
                      "titel": f"{w.get('ereignis', '')} in {tb} Tagen" + (f" ({w.get('zeit_et')} ET)" if w.get("zeit_et") else ""),
                      "url": "", "quelle": w.get("quelle", ""), "richtung": "Risiko", "staerke": 2 if wichtig else 1,
                      "begruendung": "Marktweites Ereignis – kann alle Positionen bewegen" + (" (wichtiger Termin)" if wichtig else "")})
    for it in items:
        if it.get("ticker"):
            it["name"] = namen.get(it["ticker"], "")
            it["sektor"] = it.get("sektor") or sek.get(it["ticker"], "")
    items.sort(key=lambda x: (x["zeit"]), reverse=True)
    return {"stand": heute.isoformat(), "abgerufen": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "tage": tage, "positionen": _positionen(), "regeln": [list(r) for r in REGELN], "items": items}
