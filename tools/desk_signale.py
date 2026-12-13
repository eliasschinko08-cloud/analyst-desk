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
MIN_TAGE = 60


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
                    "schluss": _f(r.get("schluss")), "datum": r.get("datum"), "r_1m": _f(r.get("r_1m"))})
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
