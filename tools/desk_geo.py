"""Geopolitik messbar machen: Geopolitical-Risk-Index (GPR) und Nachrichtenvolumen (GDELT).

1. GPR täglich – Caldara & Iacoviello (2022, American Economic Review), frei unter
   https://www.matteoiacoviello.com/gpr.htm. Zählt Artikel über Kriegsgefahr, Terror, militärische Spannungen in
   10 großen Zeitungen; 100 = Durchschnitt 1985–2019. Teilindizes: Handlungen (ACT) und Drohungen (THREAT).
   Ablage: data/desk/geo/gpr_daily.csv.
2. GDELT DOC 2.0 (https://api.gdeltproject.org): Anteil der weltweiten Online-Nachrichten zu Themen (Krieg,
   Sanktionen, Zölle, Ölversorgung) je Tag, letzte 3 Monate, plus die wichtigsten Schlagzeilen der letzten 24 h zu Krieg.
   Strenge Abfragegrenze (≈ 1 Anfrage / 5 s, aus der Cloud oft 429) → Pausen und Wiederholungen; fällt es aus, bleibt
   der letzte Stand stehen. Ablage: data/desk/geo/gdelt_<thema>.csv, data/desk/geo/gdelt_schlagzeilen.json.

Nutzung: nur Information/Risikofilter-Kandidat. Ob hoher GPR künftige Renditen verändert, zeigt `spy_check` (10 Jahre
SPY aus data/desk/history) – eine Regel daraus gibt es erst nach datiertem KONZEPT-Nachtrag.
"""
from __future__ import annotations

import argparse
import io
import json
import time
import urllib.parse
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
GEO = ROOT / "data" / "desk" / "geo"
UA = {"User-Agent": "AnalystDesk research-bot@example.org"}
GPR_URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls"
THEMEN = {
    "krieg": "(war OR invasion OR airstrike OR missile strike) sourcelang:english",
    "sanktionen": "(sanctions OR embargo) sourcelang:english",
    "zoelle": "(tariff OR tariffs OR trade war) sourcelang:english",
    "oel": "(oil supply OR strait of hormuz OR opec cut) sourcelang:english",
}


def fetch_gpr(out: Path = GEO / "gpr_daily.csv") -> dict:
    r = requests.get(GPR_URL, headers=UA, timeout=90)
    r.raise_for_status()
    d = pd.read_excel(io.BytesIO(r.content))
    d["datum"] = pd.to_datetime(d["DAY"].astype(str), format="%Y%m%d").dt.strftime("%Y-%m-%d")
    keep = d[["datum", "GPRD", "GPRD_ACT", "GPRD_THREAT", "GPRD_MA7", "GPRD_MA30", "event"]].rename(columns={
        "GPRD": "gpr", "GPRD_ACT": "gpr_act", "GPRD_THREAT": "gpr_threat", "GPRD_MA7": "gpr_ma7", "GPRD_MA30": "gpr_ma30"})
    out.parent.mkdir(parents=True, exist_ok=True)
    keep.to_csv(out, index=False)
    return {"tage": len(keep), "bis": keep["datum"].iloc[-1]}


def _gdelt(params: dict, tries: int = 3, wait: float = 15.0) -> dict | None:
    url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode({**params, "format": "json"})
    from tools import desk_kontingent as K           # 13.12.2026: nach Drosselung 60 min Pause für alle Läufe
    for i in range(tries):
        if not K.darf("gdelt"):
            return None
        K.buche("gdelt")
        try:
            r = requests.get(url, headers=UA, timeout=60)
            if r.status_code == 200 and r.text.lstrip().startswith("{"):
                return r.json()
            if r.status_code == 429:
                K.sperre("gdelt", 60)
                return None
        except Exception:
            pass
        time.sleep(wait * (i + 1))
    return None


def fetch_gdelt(pause: float = 8.0, budget_s: float = 420.0) -> dict:
    """Höchstens `budget_s` Sekunden; was nicht dran kommt, behält den alten Stand."""
    GEO.mkdir(parents=True, exist_ok=True)
    stat, t0 = {}, time.time()
    for k, q in THEMEN.items():
        if time.time() - t0 > budget_s:
            stat[k] = "Zeitbudget erschöpft (alter Stand bleibt)"
            continue
        j = _gdelt({"query": q, "mode": "timelinevol", "timespan": "3m"})
        if j and j.get("timeline"):
            rows = [{"datum": f'{x["date"][:4]}-{x["date"][4:6]}-{x["date"][6:8]}', "anteil": x["value"]}
                    for x in j["timeline"][0]["data"]]
            pd.DataFrame(rows).to_csv(GEO / f"gdelt_{k}.csv", index=False)
            stat[k] = len(rows)
        else:
            stat[k] = "nicht erreichbar (alter Stand bleibt)"
        time.sleep(pause)
    j = None if time.time() - t0 > budget_s else _gdelt(
        {"query": THEMEN["krieg"], "mode": "artlist", "maxrecords": 15, "timespan": "24h", "sort": "hybridrel"})
    if j and "articles" in j:
        arts = [{"titel": a.get("title", ""), "url": a.get("url", ""), "quelle": a.get("domain", ""),
                 "zeit_utc": a.get("seendate", "")} for a in j["articles"]]
        (GEO / "gdelt_schlagzeilen.json").write_text(json.dumps(arts, ensure_ascii=False, indent=1), encoding="utf-8")
        stat["schlagzeilen"] = len(arts)
    else:
        stat["schlagzeilen"] = "nicht erreichbar"
    return stat


def spy_check(gpr_path: Path = GEO / "gpr_daily.csv", spy_path: Path = ROOT / "data" / "desk" / "history" / "SPY.csv.gz",
              h: int = 20, years: int = 10) -> dict | None:
    """Rendite SPY über die nächsten h Handelstage, getrennt nach GPR-7-Tage-Mittel im obersten Zehntel vs. Rest.
    Nur Beschreibung (überlappende Fenster → keine echte Unabhängigkeit, kein Signifikanztest)."""
    if not gpr_path.exists() or not spy_path.exists():
        return None
    g = pd.read_csv(gpr_path, parse_dates=["datum"]).set_index("datum")["gpr_ma7"]
    s = pd.read_csv(spy_path, parse_dates=["date"]).set_index("date")["close"]
    s = s[s.index >= s.index.max() - pd.DateOffset(years=years)]
    fwd = s.shift(-h) / s - 1
    df = pd.DataFrame({"fwd": fwd, "gpr": g.reindex(s.index, method="ffill")}).dropna()
    if len(df) < 500:
        return None
    hi = df["gpr"] >= df["gpr"].quantile(0.9)
    return {"tage": int(len(df)), "schwelle_ma7": round(float(df["gpr"].quantile(0.9)), 1), "h": h,
            "hoch_n": int(hi.sum()), "hoch_rendite": round(float(df.loc[hi, "fwd"].mean()), 4),
            "rest_rendite": round(float(df.loc[~hi, "fwd"].mean()), 4),
            "hoch_anteil_positiv": round(float((df.loc[hi, "fwd"] > 0).mean()), 3),
            "rest_anteil_positiv": round(float((df.loc[~hi, "fwd"] > 0).mean()), 3),
            "hinweis": "überlappende 20-Tage-Fenster, beschreibend; keine Regel"}


def b6_status(gpr_path: Path = GEO / "gpr_daily.csv", q: float = 0.9, win: int = 2520, lag_bd: int = 6,
              frisch_tage: int = 10) -> dict | None:
    """B6-Vorwärtstest (PREREG-Nachtrag 07.12.2026, gleiche Rechnung wie desk_backtest.gpr_signals): Kreuzt das
    GPR-7-Tage-Mittel das 90-%-Quantil der vorangehenden `win` Tage nach oben? Meldet die letzte Kreuzung und den
    Einstieg (t + `lag_bd` Handelstage). `signal` = Kreuzung in den letzten `frisch_tage` Kalendertagen des Datenstands →
    die Tagesanalyse trägt einen Schatteneintrag „B6“ auf SPY ein. Nur Messung, keine Regel."""
    if not gpr_path.exists():
        return None
    g = pd.read_csv(gpr_path, parse_dates=["datum"]).set_index("datum")["gpr_ma7"].dropna()
    if len(g) < win // 2 + 2:
        return None
    thr = g.shift(1).rolling(win, min_periods=win // 2).quantile(q)
    cross = ((g >= thr) & (g.shift(1) < thr.shift(1))).fillna(False)
    kreuz = g.index[cross.to_numpy()]
    stand = g.index[-1]
    letzte = kreuz[-1] if len(kreuz) else None
    signal = bool(letzte is not None and (stand - letzte).days <= frisch_tage)
    return {"stand": stand.date().isoformat(), "ma7": round(float(g.iloc[-1]), 1),
            "schwelle": round(float(thr.iloc[-1]), 1) if pd.notna(thr.iloc[-1]) else None,
            "ueber_schwelle": bool(pd.notna(thr.iloc[-1]) and g.iloc[-1] >= thr.iloc[-1]),
            "letzte_kreuzung": letzte.date().isoformat() if letzte is not None else None,
            "einstieg_ab": (letzte + pd.offsets.BDay(lag_bd)).date().isoformat() if letzte is not None else None,
            "signal": signal,
            "hinweis": "B6 nur Schattenbuch-Vorwärtstest (PREREG 07.12.2026); SPY, Einstieg Eröffnung t+6 HT, 20 HT halten"}


def overview(base: Path = GEO) -> dict:
    out: dict = {}
    p = base / "gpr_daily.csv"
    if p.exists():
        g = pd.read_csv(p)
        last = g.iloc[-1]
        hist = g["gpr_ma7"].tail(252 * 10).dropna()
        out["gpr"] = {"datum": last["datum"], "wert": round(float(last["gpr"]), 1), "ma7": round(float(last["gpr_ma7"]), 1),
                      "ma30": round(float(last["gpr_ma30"]), 1), "act": round(float(last["gpr_act"]), 1),
                      "threat": round(float(last["gpr_threat"]), 1),
                      "perzentil_10j": round(float((hist <= last["gpr_ma7"]).mean()), 3),
                      # Ereignis-Beschriftungen der Autoren nur aus den letzten 90 Tagen (ältere sind historische Spitzen)
                      "ereignisse": [f'{r.datum}: {str(r.event).strip()}' for r in g[pd.to_datetime(g["datum"]) >=
                                     pd.to_datetime(last["datum"]) - pd.Timedelta(days=90)].dropna(subset=["event"]).itertuples()
                                     if str(r.event).strip()][-5:],
                      "verlauf": [round(float(x), 1) for x in g["gpr_ma7"].tail(250).fillna(0)],
                      "quelle": "Caldara & Iacoviello, matteoiacoviello.com/gpr.htm"}
    th = {}
    for k in THEMEN:
        q = base / f"gdelt_{k}.csv"
        if q.exists():
            t = pd.read_csv(q)
            if len(t) > 10:
                t = t.iloc[:-1]          # letzter Tag ist bei GDELT noch unvollständig (springt) → nur volle Tage
                th[k] = {"stand": t["datum"].iloc[-1], "letzter": round(float(t["anteil"].iloc[-1]), 3),
                         "mittel_3m": round(float(t["anteil"].mean()), 3),
                         "verlauf": [round(float(x), 3) for x in t["anteil"]]}
    if th:
        out["gdelt"] = th
    s = base / "gdelt_schlagzeilen.json"
    if s.exists():
        out["schlagzeilen"] = json.loads(s.read_text(encoding="utf-8"))[:10]
    c = spy_check()
    if c:
        out["spy_check"] = c
    b6 = b6_status(base / "gpr_daily.csv")
    if b6:
        out["b6"] = b6
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("teil", nargs="?", default="alle", choices=["alle", "gpr", "gdelt", "zeigen"])
    a = ap.parse_args(argv)
    if a.teil in ("alle", "gpr"):
        print("GPR", fetch_gpr())
    if a.teil in ("alle", "gdelt"):
        print("GDELT", fetch_gdelt())
    if a.teil == "zeigen":
        o = overview()
        o.get("gpr", {}).pop("verlauf", None)
        print(json.dumps({k: v for k, v in o.items() if k != "gdelt"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
