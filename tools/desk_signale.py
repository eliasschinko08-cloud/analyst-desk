"""Klare Einschätzung je Aktie: LONG / SHORT / NEUTRAL (Nutzer 13.12.2026: „klare Empfehlungen für long oder short“).

Feste Anzeigeregel (KONZEPT-Nachtrag 13.12.2026 (5)); sie ersetzt nicht den Ideen-Prozess (Team, Red Team, Risiko-Freigabe)
und ändert die Annahme-Regel nicht:
1. Offene Desk-Idee → deren Richtung, Stop und Ziel („Desk-Idee“).
2. Sonst Radar: LONG, wenn Long-Punkte ≥ 0,6 und ≥ Short-Punkte; SHORT, wenn Short-Punkte ≥ 0,6 und größer; sonst NEUTRAL.
3. Umsetzbar nur ohne Sperre (Zahlen-Termin, zu wenig Kurstage, Scalable „nicht handelbar“, EUROPA ohne Bestätigung).
4. Statistik immer dabei: Basisrate des Setups (historischer Anteil, der das Ziel vor dem Stop erreichte) gegen den Break-even.
   Liegt sie darunter, steht „Statistik spricht dagegen“ – die Einschätzung bleibt sichtbar, aber nicht als „stark“.
Stärke: „stark“ = umsetzbar und Basisrate ≥ Break-even; „mittel“ = umsetzbar, Statistik dagegen; „gesperrt“ = Sperre.
"""
from __future__ import annotations

import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCHWELLE = 0.6
MIN_TAGE = 20          # KONZEPT-Nachtrag 19.12.2026 (1): Börsengänge ab 20 Handelstagen (vorher 60)
STAT_TAGE = 60         # darunter: Kennzeichnung „Börsengang – ohne Statistik“


def _f(x):
    try:
        x = float(x)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def einschaetzen(radar: list[dict], offene_ideen: dict | None = None, scalable: dict | None = None) -> list[dict]:
    """radar = data.json quant.radar; offene_ideen = {ticker: {direction, stop_pct, target_pct, id}}; scalable = {ticker: status}."""
    offene_ideen, scalable = offene_ideen or {}, scalable or {}
    out = []
    for r in radar:
        t = r.get("ticker")
        sl, ss = _f(r.get("score")), _f(r.get("score_short"))
        stop, ziel, tage = _f(r.get("vorschlag_stop_pct")), _f(r.get("vorschlag_target_pct")), r.get("vorschlag_max_days")
        idee = offene_ideen.get(t)
        if idee:
            richtung, quelle = idee["direction"].upper(), f"Desk-Idee {idee['id']}"
            stop, ziel, tage = _f(idee.get("stop_pct")), _f(idee.get("target_pct")), idee.get("max_days")
        elif sl is not None and sl >= SCHWELLE and (ss is None or sl >= ss):
            richtung, quelle = "LONG", "Radar"
        elif ss is not None and ss >= SCHWELLE and (sl is None or ss > sl):
            richtung, quelle = "SHORT", "Radar"
        else:
            richtung, quelle = "NEUTRAL", "Radar"
        if richtung == "SHORT":
            p, be = _f(r.get("vorschlag_short_p_basis")), _f(r.get("vorschlag_short_breakeven_p"))
            grund = r.get("begruendung_short") or ""
        else:
            p, be = _f(r.get("vorschlag_p_basis")), _f(r.get("vorschlag_breakeven_p"))
            grund = r.get("begruendung") or ""
        p_emp = _f(r.get("vorschlag_short_p_emp" if richtung == "SHORT" else "vorschlag_p_emp"))
        sperren = []
        if r.get("sperre"):
            sperren.append(str(r["sperre"]))
        if (r.get("tage") or 0) < MIN_TAGE:
            sperren.append(f"weniger als {MIN_TAGE} Kurstage")
        st = scalable.get(t, "")
        if st == "nicht handelbar":
            sperren.append("bei Scalable nicht handelbar")
        elif r.get("markt") == "EUROPA" and st != "bestätigt":
            sperren.append("Scalable-Handelbarkeit noch nicht bestätigt")
        stat_ok = p is not None and be is not None and p >= be
        jung = (r.get("tage") or 0) < STAT_TAGE
        if jung:
            stat_ok = False
            grund = f"Börsengang – ohne Statistik ({int(r.get('tage') or 0)} Handelstage) · " + grund
        if richtung == "NEUTRAL":
            staerke = "—"
        elif idee:
            staerke = "Desk-Idee"
        elif sperren:
            staerke = "gesperrt"
        else:
            staerke = "stark" if stat_ok else "mittel"
        out.append({"ticker": t, "name": r.get("name"), "markt": r.get("markt"), "sektor": r.get("sektor"),
                    "richtung": richtung, "staerke": staerke, "quelle": quelle,
                    "punkte_long": sl, "punkte_short": ss, "stop_pct": stop, "ziel_pct": ziel, "tage": tage,
                    "basisrate": p, "breakeven": be, "statistik_ok": stat_ok, "grund": grund, "sperren": sperren,
                    "p_emp": p_emp, "schluss": _f(r.get("schluss")), "datum": r.get("datum"), "r_1m": _f(r.get("r_1m")),
                    "boersengang": jung})
    rang = {"Desk-Idee": 0, "stark": 1, "mittel": 2, "gesperrt": 3, "—": 4}
    out.sort(key=lambda x: (rang[x["staerke"]], -max(x["punkte_long"] or 0, x["punkte_short"] or 0)))
    return out


def offene_ideen(signals: Path = ROOT / "desk" / "signals.csv") -> dict:
    try:
        from tools.desk_abend import offene_ideen as oi
        offen = set(oi())
    except Exception:
        offen = set()
    s = pd.read_csv(signals)
    s = s[s["ticker"].isin(offen)]
    return {r["ticker"]: r for r in s.to_dict("records")}


def bauen(q: dict) -> list[dict]:
    from tools.desk_check import _scalable
    return einschaetzen(q.get("radar") or [], offene_ideen(), _scalable())


# --- Top 3 für den Tag (Nutzer 14.12.2026: „die 3 besten Ideen für heute … nutze dafür unsere App“) -------------------------
# Feste Anzeigeregel (KONZEPT-Nachtrag 14.12.2026 (1)); kein Ersatz für Team, Red Team und Risiko-Freigabe:
# 1. Kandidaten: Einschätzung LONG oder SHORT, umsetzbar („stark“ oder „mittel“), keine bereits offene Desk-Idee.
# 2. Raus, wenn die neueste gerichtete Firmennews der letzten NEWS_TAGE Tage gegen die Richtung spricht.
# 3. Rang: Basisrate / Break-even (wie nah die historische Trefferquote an der nötigen liegt), bei Gleichstand die Punkte.
# 4. Höchstens eine Aktie je Sektor (Streuung).
NEWS_TAGE = 3


def heute_berlin() -> str:
    from datetime import datetime
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Europe/Berlin")).date().isoformat()


_FIRMENWORT_RAUS = {"the", "inc", "inc.", "corp", "corp.", "group", "ag", "se", "plc", "sa", "nv", "co", "&", "holdings", "company"}


def _betrifft(i: dict, x: dict) -> bool:
    """17.12.2026: Schlagzeilen aus dem Finnhub-Firmenfeed nennen oft andere Firmen (z. B. Ciena unter CSCO).
    Eine Schlagzeile zählt nur, wenn sie den Wert nennt (Kürzel oder erstes Namenswort); Primärquellen (SEC, Insider) zählen immer."""
    if i.get("art") != "Schlagzeile":
        return True
    t = str(i.get("titel", "")).lower()
    kz = str(x.get("ticker", "")).split(".")[0].lower()
    worte = [w for w in str(x.get("name") or i.get("name") or "").lower().replace(",", " ").split() if w not in _FIRMENWORT_RAUS]
    if kz and len(kz) >= 2 and f"({kz})" in t or (kz and len(kz) >= 3 and kz in t.replace("(", " ").replace(")", " ").split()):
        return True
    return bool(worte) and len(worte[0]) >= 3 and worte[0] in t


def _news_gegen(x: dict, items: list[dict], heute: str) -> dict | None:
    from datetime import date, timedelta
    try:
        grenze = (date.fromisoformat(heute) - timedelta(days=NEWS_TAGE)).isoformat()
    except ValueError:
        grenze = ""
    L = sorted((i for i in items if i.get("ticker") == x["ticker"] and i.get("richtung") in ("positiv", "negativ")
                and str(i.get("zeit", ""))[:10] >= grenze and _betrifft(i, x)), key=lambda i: str(i.get("zeit", "")), reverse=True)
    if not L:
        return None
    r = L[0]["richtung"]
    if (x["richtung"] == "LONG" and r == "negativ") or (x["richtung"] == "SHORT" and r == "positiv"):
        return L[0]
    return None


RT_TAGE = 14   # 17.12.2026: vom Red Team abgelehnte Werte so viele Kalendertage nicht in den Top 3


def red_team_abgelehnt(heute: str, shadow=None, tage: int = RT_TAGE) -> dict:
    """{ticker: (id, datum)} aus desk/shadow.csv: Einträge „Red Team Einwand schwer“ der letzten `tage` Kalendertage."""
    import pandas as pd
    from pathlib import Path
    p = shadow or Path(__file__).resolve().parents[1] / "desk" / "shadow.csv"
    if not Path(p).exists() or not heute:
        return {}
    d = pd.read_csv(p)
    d = d[d["thesis"].astype(str).str.contains("Red Team Einwand schwer", case=False)]
    ab = (pd.Timestamp(heute) - pd.Timedelta(days=tage)).strftime("%Y-%m-%d")
    d = d[d["published_utc"].astype(str).str[:10] >= ab]
    return {t: (i, str(u)[:10]) for t, i, u in zip(d["ticker"], d["id"], d["published_utc"])}


def pruefungen(heute: str, path=None) -> dict:
    """desk/top3_pruefung.csv (17.12.2026): Red-Team-Urteile zu Top-3-Kandidaten; gilt für die letzten 3 Kalendertage."""
    import pandas as pd
    from pathlib import Path
    p = path or Path(__file__).resolve().parents[1] / "desk" / "top3_pruefung.csv"
    if not Path(p).exists() or not heute:
        return {}
    d = pd.read_csv(p)
    ab = (pd.Timestamp(heute) - pd.Timedelta(days=3)).strftime("%Y-%m-%d")
    d = d[d["datum"].astype(str) >= ab].sort_values("datum")
    return {r["ticker"]: {k: r[k] for k in ("datum", "richtung", "urteil", "kurz", "quelle")} for r in d.to_dict("records")}


def top3(signale: list[dict], news_items: list[dict] | None = None, heute: str = "", n: int = 3, abgelehnt: dict | None = None) -> dict:
    news_items = news_items or []
    abgelehnt = red_team_abgelehnt(heute) if abgelehnt is None else abgelehnt
    pr = pruefungen(heute)
    kand, raus = [], []
    for x in signale or []:
        if x["richtung"] == "NEUTRAL" or x["staerke"] not in ("stark", "mittel"):
            continue
        if x["ticker"] in abgelehnt:
            raus.append({"ticker": x["ticker"], "grund": f"Red Team abgelehnt {abgelehnt[x['ticker']][1]} ({abgelehnt[x['ticker']][0]})"})
            continue
        g = _news_gegen(x, news_items, heute)
        if g:
            raus.append({"ticker": x["ticker"], "grund": f"News gegen die Richtung: {str(g.get('titel', ''))[:90]}"})
            continue
        q = (x["basisrate"] / x["breakeven"]) if x.get("basisrate") is not None and x.get("breakeven") else 0.0
        kand.append((q, max(x.get("punkte_long") or 0, x.get("punkte_short") or 0), x))
    kand.sort(key=lambda k: (-k[0], -k[1]))
    wahl, sektoren = [], set()
    for q, _, x in kand:
        sek = x.get("sektor") or x["ticker"]
        if sek in sektoren:
            continue
        sektoren.add(sek)
        c, sh = x.get("schluss"), x["richtung"] == "SHORT"
        preis = (lambda p: round(c * (1 + p), 2) if c and p is not None else None)
        pz = pr.get(x["ticker"])
        wahl.append({**x, "quote": round(q, 3), "pruefung": pz if pz and str(pz.get("richtung", "")).upper() == x["richtung"] else None,
                     "stop_preis": preis(x["stop_pct"] if sh else -x["stop_pct"]) if x.get("stop_pct") is not None else None,
                     "ziel_preis": preis(-x["ziel_pct"] if sh else x["ziel_pct"]) if x.get("ziel_pct") is not None else None})
        if len(wahl) == n:
            break
    bester_short = next(({"ticker": x["ticker"], "name": x.get("name"), "quote": round(q, 3)} for q, _, x in kand
                         if x["richtung"] == "SHORT"), None)
    geprueft = [{"ticker": t, **v} for t, v in pr.items() if v.get("urteil") == "Einwand schwer"]
    return {"stand": heute, "liste": wahl, "bester_short": bester_short, "kandidaten": len(kand), "raus_news": raus[:10],
            "mit_vorsprung": sum(1 for q, _, _ in kand if q >= 1.0), "abgelehnt_kurz": geprueft,
            "regel": "umsetzbar · keine News gegen die Richtung (3 Tage) · Rang nach Trefferquote ÷ nötige Quote · max. 1 je Sektor · nicht vom Red Team abgelehnt (14 Tage)"}
