"""Positionierung (CFTC COT) und Euro-Zinsen (EZB) – neue freie Quellen ohne Anmeldung (Recherche 12.12.2026; nur Information).

1. **CFTC Commitments of Traders, Traders in Financial Futures** (Socrata-API publicreporting.cftc.gov, Datensatz gpe5-46if,
   frei, ohne Schlüssel; Stichtag Dienstag, Veröffentlichung Freitag 15:30 ET). Je Kontrakt die Netto-Position von
   **Vermögensverwaltern** (asset_mgr) und **Hebel-Fonds** (lev_money) in % des offenen Interesses, dazu das Perzentil über
   3 Jahre (156 Wochen). Extreme (≤ 10 % oder ≥ 90 %) werden markiert – Literatur sieht Extreme der Spekulanten-Positionierung
   als Gegenindikator nur schwach belegt → **kein Signal, keine Regel** (erst nach eigener Prüfung als PREREG-Test).
2. **EZB-Zinsstrukturkurve** (SDMX-API data-api.ecb.europa.eu, Datensatz YC, AAA-Staatsanleihen Euroraum, Kassazins 2 J/10 J):
   Niveau, Steigung (10 J − 2 J) und Veränderung über 20 Handelstage – Gegenstück zu den US-Zinsen aus FRED im Monitor.

    python -m tools.desk_positionierung
"""
from __future__ import annotations

import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "desk" / "positionierung"
UA = {"User-Agent": "AnalystDesk research-bot@example.org"}
COT_URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
ECB_URL = "https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.{laufzeit}?startPeriod={start}&format=csvdata"
# Kontrakt-Code → Anzeigename (CFTC, Stand 08.12.2026)
KONTRAKTE = {"13874+": "S&P 500 (alle E-Mini-Größen)", "20974+": "Nasdaq-100 (alle Größen)", "239742": "Russell 2000 E-Mini",
             "043602": "US-Staatsanleihe 10 J", "042601": "US-Staatsanleihe 2 J", "099741": "Euro FX", "097741": "Japanischer Yen",
             "1170E1": "VIX-Futures", "133741": "Bitcoin (CME)"}
WOCHEN = 156


def cot_laden(code: str, get=None, wochen: int = WOCHEN + 4) -> pd.DataFrame:
    get = get or (lambda u, p: requests.get(u, params=p, headers=UA, timeout=60))
    cols = ["report_date_as_yyyy_mm_dd", "open_interest_all", "asset_mgr_positions_long", "asset_mgr_positions_short",
            "lev_money_positions_long", "lev_money_positions_short", "dealer_positions_long_all", "dealer_positions_short_all"]
    r = get(COT_URL, {"$select": ",".join(cols), "$where": f"cftc_contract_market_code='{code}'",
                      "$order": "report_date_as_yyyy_mm_dd DESC", "$limit": wochen})
    r.raise_for_status()
    d = pd.DataFrame(r.json())
    if not len(d):
        return d
    d["datum"] = pd.to_datetime(d.pop("report_date_as_yyyy_mm_dd")).dt.date.astype(str)
    for c in cols[1:]:
        d[c] = pd.to_numeric(d[c], errors="coerce")
    return d.sort_values("datum").reset_index(drop=True)


def kennzahlen(d: pd.DataFrame) -> dict:
    """Netto in % des offenen Interesses (letzte Woche), Veränderung zur Vorwoche, Perzentil über die vorliegenden ≤ 156 Wochen."""
    oi = d["open_interest_all"].replace(0, np.nan)
    out = {"stand": d["datum"].iloc[-1], "offenes_interesse": int(d["open_interest_all"].iloc[-1]), "wochen": int(min(len(d), WOCHEN))}
    for k, (lo, sh) in {"verwalter": ("asset_mgr_positions_long", "asset_mgr_positions_short"),
                        "hebel": ("lev_money_positions_long", "lev_money_positions_short"),
                        "haendler": ("dealer_positions_long_all", "dealer_positions_short_all")}.items():
        n = ((d[lo] - d[sh]) / oi).tail(WOCHEN)
        if n.notna().sum() < 10:
            continue
        x = float(n.iloc[-1])
        out[k] = {"netto_anteil": round(x, 4), "veraenderung_1w": round(x - float(n.iloc[-2]), 4),
                  "perzentil": round(float((n <= x).mean()), 3)}
    ex = [f"{k} {v['perzentil']:.0%}" for k, v in out.items() if isinstance(v, dict) and (v["perzentil"] <= 0.1 or v["perzentil"] >= 0.9)]
    out["extrem"] = ex
    return out


def cot(get=None) -> dict:
    res = {}
    for code, name in KONTRAKTE.items():
        try:
            d = cot_laden(code, get)
            if len(d):
                OUT.mkdir(parents=True, exist_ok=True)
                d.to_csv(OUT / f"cot_{code.replace('+', 'p')}.csv", index=False)
                res[code] = {"name": name, **kennzahlen(d)}
        except Exception as e:   # ein Kontrakt darf die anderen nicht stoppen
            res[code] = {"name": name, "fehler": str(e)[:80]}
    return res


def ezb_kurve(get=None, start: str | None = None) -> dict:
    get = get or (lambda u: requests.get(u, headers=UA, timeout=60))
    start = start or (pd.Timestamp.now() - pd.Timedelta(days=120)).strftime("%Y-%m-%d")
    s = {}
    for lz in ("SR_2Y", "SR_10Y"):
        r = get(ECB_URL.format(laufzeit=lz, start=start))
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        s[lz] = pd.Series(d["OBS_VALUE"].to_numpy(float), index=d["TIME_PERIOD"].astype(str)).sort_index()
    df = pd.DataFrame(s).dropna()
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "ezb_kurve.csv", index_label="datum")
    last, prev = df.iloc[-1], df.iloc[-21] if len(df) > 21 else df.iloc[0]
    return {"stand": df.index[-1], "rendite_2j": round(float(last["SR_2Y"]), 3), "rendite_10j": round(float(last["SR_10Y"]), 3),
            "steigung": round(float(last["SR_10Y"] - last["SR_2Y"]), 3),
            "veraenderung_20t_10j_pp": round(float(last["SR_10Y"] - prev["SR_10Y"]), 3),
            "veraenderung_20t_2j_pp": round(float(last["SR_2Y"] - prev["SR_2Y"]), 3),
            "quelle": "EZB Data Portal, Zinsstrukturkurve AAA-Staatsanleihen Euroraum (YC, Kassazins)"}


def lauf(get_cot=None, get_ezb=None) -> dict:
    res = {"abruf": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"),
           "cot_quelle": "CFTC Traders in Financial Futures (publicreporting.cftc.gov, gpe5-46if)", "cot": cot(get_cot)}
    try:
        res["ezb"] = ezb_kurve(get_ezb)
    except Exception as e:
        res["ezb"] = {"fehler": str(e)[:80]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "stand.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return {"cot_kontrakte": sum(1 for v in res["cot"].values() if "stand" in v), "ezb": res["ezb"].get("stand", "fehler")}


def app_daten() -> dict | None:
    p = OUT / "stand.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    # Verläufe für die App (12.12.2026): Netto-Anteile je Kontrakt (156 Wochen) und EZB-Kurve – aus den gespeicherten CSVs, kein Abruf
    for code, v in (d.get("cot") or {}).items():
        f = OUT / f"cot_{code.replace('+', 'p')}.csv"
        if f.exists():
            c = pd.read_csv(f).tail(WOCHEN)
            oi = c["open_interest_all"].replace(0, np.nan)
            v["verlauf"] = [[r.datum, round(float(a), 4) if pd.notna(a) else None, round(float(b), 4) if pd.notna(b) else None]
                            for r, a, b in zip(c.itertuples(), (c["asset_mgr_positions_long"] - c["asset_mgr_positions_short"]) / oi,
                                               (c["lev_money_positions_long"] - c["lev_money_positions_short"]) / oi)]
    e = OUT / "ezb_kurve.csv"
    if e.exists() and isinstance(d.get("ezb"), dict):
        k = pd.read_csv(e)
        d["ezb"]["verlauf"] = [[r.datum, round(float(r.SR_2Y), 3), round(float(r.SR_10Y), 3)] for r in k.itertuples()]
    return d


if __name__ == "__main__":
    print(lauf())
    print(json.dumps(app_daten(), ensure_ascii=False, indent=1)[:3000])
