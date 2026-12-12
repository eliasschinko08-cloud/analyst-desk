"""B10: Netto-Rückkauf (Aktienzahl −2 % über 12 Monate) – historischer Test nach
`docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026 abends).

    python -m tools.desk_b10_test     # SEC-Aktienzahlen, Ereignisse, IS/OOS, Placebo, Urteil → docs/desk/backtest_b10.md

Ausführung, Kosten, Placebo, Handelbarkeit und Bestehen wie B7–B9 (`tools/desk_backtest.py`, `desk_pead_test.auswerten`).
"""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

from tools import desk_backtest as BT
from tools import desk_insider_test as B7
from tools import desk_pead_test as B9
from tools.desk_sources import DATA, ROOT, _get, cik_map

OUT_MD = ROOT / "docs" / "desk" / "backtest_b10.md"
OUT_JSON = DATA / "backtest_b10.json"
CACHE = DATA / "b10_hist" / "aktienzahl.csv.gz"
SCHWELLE_RK, SCHWELLE_VW, MAX_ABS = -0.02, 0.03, 0.40


def aktienzahlen(facts: dict) -> pd.DataFrame:
    """Je Meldung (accn) aus 10-Q/10-K: filed-Datum und Summe der Deckblatt-Aktienzahl über alle Gattungen."""
    u = facts.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
    rows = [x for x in u if x.get("form") in ("10-Q", "10-K") and x.get("val")]
    if not rows:
        return pd.DataFrame(columns=["accn", "filed", "aktien"])
    d = pd.DataFrame(rows)
    # je accn und Stichtag eine Zahl je Gattung; mehrere Stichtage in einer Meldung → spätester Stichtag
    d = d.sort_values("end").groupby(["accn", "frame"] if "frame" in d and d["frame"].notna().all() else ["accn", "end"], dropna=False).tail(1)
    last_end = d.groupby("accn")["end"].transform("max")
    d = d[d["end"] == last_end]
    g = d.groupby("accn").agg(filed=("filed", "first"), aktien=("val", "sum")).reset_index()
    return g.sort_values("filed")


def daten(tickers: list[str], neu: bool = False) -> pd.DataFrame:
    if CACHE.exists() and not neu:
        return pd.read_csv(CACHE)
    cmap, out = cik_map(), []
    for tk in tickers:
        cik = cmap.get(tk.upper())
        if not cik:
            continue
        try:
            f = _get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", timeout=90).json()
            a = aktienzahlen(f)
            if len(a):
                out.append(a.assign(ticker=tk))
        except Exception:
            pass
        time.sleep(0.15)
    d = pd.concat(out) if out else pd.DataFrame(columns=["accn", "filed", "aktien", "ticker"])
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(CACHE, index=False)
    return d


def veraenderungen(a: pd.DataFrame) -> pd.DataFrame:
    """Aktienzahl-Veränderung gegen die Meldung 300–430 Tage früher (am nächsten an 365 Tagen); |Δ| > 40 % ausgeschlossen."""
    rows = []
    for tk, g in a.groupby("ticker"):
        g = g.assign(filed=pd.to_datetime(g["filed"])).sort_values("filed").reset_index(drop=True)
        for i, r in g.iterrows():
            lag = (r["filed"] - g["filed"]).dt.days
            m = g[(lag >= 300) & (lag <= 430)]
            if not len(m):
                continue
            j = (lag[m.index] - 365).abs().idxmin()
            ch = r["aktien"] / g.loc[j, "aktien"] - 1
            rows.append({"ticker": tk, "filed": r["filed"], "veraenderung": ch, "ausgeschlossen": abs(ch) > MAX_ABS})
    return pd.DataFrame(rows)


def ereignisse(v: pd.DataFrame, px_map: dict, richtung: int) -> tuple[dict, dict]:
    st = {"meldungen": len(v), "ausgeschlossen": int(v["ausgeschlossen"].sum()) if len(v) else 0, "ohne_kurse": 0, "signale": 0}
    out = {}
    v = v[~v["ausgeschlossen"]]
    sel = v[v["veraenderung"] <= SCHWELLE_RK] if richtung < 0 else v[v["veraenderung"] >= SCHWELLE_VW]
    for tk, g in sel.groupby("ticker"):
        px = px_map.get(tk)
        if px is None:
            st["ohne_kurse"] += len(g)
            continue
        ds = []
        for f in g["filed"]:
            i = int(np.searchsorted(px.index, pd.Timestamp(f), side="right")) + 1   # zweiter Handelstag nach filed
            if 20 <= i < len(px) and B7._handelbar(px, i):
                ds.append(px.index[i])
        if ds:
            out[tk] = ds
            st["signale"] += len(ds)
    return out, st


def lauf(log: bool = True, neu: bool = False) -> dict:
    uni = BT.universe()
    us = sorted(set(uni[(uni["markt"] == "US") & (uni["status"] == "aktiv")]["ticker"]))
    a = daten(us, neu)
    v = veraenderungen(a)
    px_map = {t: BT.load(t) for t in us}
    px_map = {t: p for t, p in px_map.items() if p is not None and len(p) > 260}
    spy = BT.load("SPY")
    dh = BT.data_hash(sorted(px_map), BT.HIST)
    first = min(p.index[0] for p in px_map.values())
    last = max(p.index[-1] for p in px_map.values())
    d_rk, st_rk = ereignisse(v, px_map, -1)
    d_vw, st_vw = ereignisse(v, px_map, +1)
    full = {**px_map, "SPY": spy}
    rk = B9.auswerten(d_rk, full, spy, first, last)
    vw = B9.auswerten(d_vw, full, spy, first, last)
    res = {"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "prereg": BT.PREREG, "daten": dh,
           "beginn": str(first.date()), "stand": str(last.date()), "oos_ab": str(BT.OOS_START.date()), "werte": len(px_map),
           "werte_mit_aktienzahl": int(a["ticker"].nunique()) if len(a) else 0,
           "strategien": [{"id": "B10", "name": "rueckkauf", "ereignisse": st_rk, **rk}],
           "beschreibend_verwaesserung": {"name": "verwaesserung (nur beschreibend, keine Variante)", "ereignisse": st_vw, **vw}}
    if log:
        BT.log_variant({"zeit": res["erstellt"], "id": "B10", "strategie": "rueckkauf",
                        "params": json.dumps({"schwelle": SCHWELLE_RK, "hold": 20, "quelle": "dei SharesOutstanding 10-Q/10-K"}, sort_keys=True),
                        "daten": dh, "n_is": rk["is"].get("trades", 0), "pf_is": round(rk["is"].get("pf", float("nan")), 3),
                        "n_oos": rk["oos"].get("trades", 0), "pf_oos": round(rk["oos"].get("pf", float("nan")), 3),
                        "pf_oos_15": round(rk["oos_15"].get("pf", float("nan")), 3), "urteil": rk["urteil"]})
    res["varianten_gesamt"] = int(pd.read_csv(BT.VARIANTS)[["strategie", "params"]].drop_duplicates().shape[0])
    OUT_JSON.write_text(json.dumps(BT.clean(res), ensure_ascii=False, indent=1))
    OUT_MD.write_text(bericht(res) + "\n", encoding="utf-8")
    return res


def bericht(r: dict) -> str:
    p = lambda x: "–" if x is None or x != x else f"{x * 100:+.2f} %".replace(".", ",")
    f = lambda x: "–" if x is None or x != x else f"{x:.2f}".replace(".", ",")
    L = ["# B10 – Netto-Rückkauf (historischer Test)", "",
         f"Stand {r['erstellt']} · Regeln vorab: `{r['prereg']}` (Nachtrag 12.12.2026 abends) · Werkzeug `tools/desk_b10_test.py`", "",
         f"Daten: SEC XBRL Deckblatt-Aktienzahl (10-Q/10-K) von {r['werte_mit_aktienzahl']} US-Universumswerten, Kurse Yahoo {r['beginn']} bis {r['stand']} "
         f"({r['werte']} Werte, Daten-Hash {r['daten']}). Signal: Aktienzahl ≤ −2 % gegen ≈ 12 Monate früher; Einstieg Eröffnung am 2. Handelstag "
         f"nach der Meldung, 20 Handelstage. IS bis 31.12.2021, OOS ab {r['oos_ab']}.", "",
         "| Regel | Meldungen mit Vorjahr | ausgeschl. (>40 %) | Signale | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, s, zaehlt in (("B10 `rueckkauf`", r["strategien"][0], True), ("`verwaesserung` ≥ +3 % (nur beschreibend)", r["beschreibend_verwaesserung"], False)):
        e = s["ereignisse"]
        L.append(f"| {name} | {e['meldungen']} | {e['ausgeschlossen']} | {e['signale']} | {s['is'].get('trades', 0)} | {p(s['is'].get('avg'))} | "
                 f"{s['oos'].get('trades', 0)} | {p(s['oos'].get('avg'))} | {f(s['oos'].get('pf'))} | {f(s['oos_15'].get('pf'))} | {p(s['placebo']['p95'])} | "
                 f"{p(s['ueber_spy_oos'])} | **{s['urteil']}**{'' if zaehlt else ' (zählt nicht)'} |")
    L.append("")
    if r["strategien"][0]["gruende"]:
        L.append("- B10 Gründe: " + "; ".join(r["strategien"][0]["gruende"]))
    L += ["", f"Gezählte Varianten insgesamt (alle Backtests): {r['varianten_gesamt']}.",
          "Grenzen (vorab benannt): starke Survivorship (heutige Großwerte) → eher zu gut; 20 Tage kurz für einen Rückkauf-Effekt; "
          "Deckblatt-Stichtage je Firma verschieden; Kurse nicht dividendenbereinigt. Kein Einfluss auf die Annahme-Regel."]
    return "\n".join(L)


if __name__ == "__main__":
    r = lauf()
    print(r["strategien"][0]["urteil"], r["strategien"][0]["oos"], r["varianten_gesamt"])
