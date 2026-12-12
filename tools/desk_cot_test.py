"""B11: Positionierungs-Extreme der Hebel-Fonds (CFTC COT) – historischer Test nach
`docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026 ≈ 15:00).

    python -m tools.desk_cot_test     # COT-Historie laden, Signale, IS/OOS, Placebo, Urteil → docs/desk/backtest_b11.md
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from tools import desk_backtest as BT
from tools import desk_insider_test as B7
from tools import desk_pead_test as B9
from tools import desk_positionierung as P
from tools.desk_sources import DATA, ROOT

OUT_MD = ROOT / "docs" / "desk" / "backtest_b11.md"
OUT_JSON = DATA / "backtest_b11.json"
CACHE = DATA / "positionierung" / "cot_hist"
PAARE = {"13874+": "SPY", "20974+": "QQQ"}
FENSTER, MIN_HIST, TIEF, HOCH = 156, 104, 0.10, 0.90


def historie(code: str, get=None, neu: bool = False) -> pd.DataFrame:
    p = CACHE / f"{code.replace('+', 'p')}.csv"
    if p.exists() and not neu:
        return pd.read_csv(p)
    d = P.cot_laden(code, get, wochen=2000)
    CACHE.mkdir(parents=True, exist_ok=True)
    d.to_csv(p, index=False)
    return d


def perzentile(d: pd.DataFrame) -> pd.DataFrame:
    """Netto-Anteil der Hebel-Fonds und Perzentil in den vorangehenden 156 Wochen (ohne aktuelle Woche, ≥ 104 Wochen)."""
    d = d.sort_values("datum").reset_index(drop=True)
    n = (d["lev_money_positions_long"] - d["lev_money_positions_short"]) / d["open_interest_all"].replace(0, np.nan)
    pz = [np.nan] * len(n)
    for i in range(len(n)):
        h = n.iloc[max(0, i - FENSTER):i].dropna()
        if len(h) >= MIN_HIST and pd.notna(n.iloc[i]):
            pz[i] = float((h <= n.iloc[i]).mean())
    return d.assign(netto=n, perzentil=pz)


def einstiege(d: pd.DataFrame, px: pd.DataFrame, cond) -> list[pd.Timestamp]:
    out = []
    for r in d[cond(d["perzentil"])].itertuples():
        frei = pd.Timestamp(r.datum) + pd.Timedelta(days=4)            # Veröffentlichung Freitag
        i = int(np.searchsorted(px.index, frei, side="right"))          # erster Kurstag nach dem Freitag
        if 20 <= i < len(px) and B7._handelbar(px, i):
            out.append(px.index[i])
    return out


def lauf(log: bool = True, get=None) -> dict:
    px_map = {t: BT.load(t) for t in PAARE.values()}
    spy = px_map["SPY"]
    dh = BT.data_hash(sorted(px_map), BT.HIST)
    first, last = min(p.index[0] for p in px_map.values()), max(p.index[-1] for p in px_map.values())
    tief, hoch, st = {}, {}, {}
    for code, tk in PAARE.items():
        d = perzentile(historie(code, get))
        st[tk] = {"wochen": len(d), "von": d["datum"].iloc[0], "bis": d["datum"].iloc[-1],
                  "tief": int((d["perzentil"] <= TIEF).sum()), "hoch": int((d["perzentil"] >= HOCH).sum())}
        tief[tk] = einstiege(d, px_map[tk], lambda s: s <= TIEF)
        hoch[tk] = einstiege(d, px_map[tk], lambda s: s >= HOCH)
    r_tief = B9.auswerten(tief, px_map, spy, first, last)
    r_hoch = B9.auswerten(hoch, px_map, spy, first, last)
    res = {"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "prereg": BT.PREREG, "daten": dh,
           "beginn": str(first.date()), "stand": str(last.date()), "oos_ab": str(BT.OOS_START.date()), "cot": st,
           "strategien": [{"id": "B11", "name": "cot_hebel_tief", "ereignisse": {k: v["tief"] for k, v in st.items()}, **r_tief}],
           "beschreibend_hoch": {"name": "cot_hebel_hoch (nur beschreibend)", **r_hoch}}
    if log:
        BT.log_variant({"zeit": res["erstellt"], "id": "B11", "strategie": "cot_hebel_tief",
                        "params": json.dumps({"fenster": FENSTER, "schwelle": TIEF, "hold": 20, "werte": "SPY,QQQ"}, sort_keys=True),
                        "daten": dh, "n_is": r_tief["is"].get("trades", 0), "pf_is": round(r_tief["is"].get("pf", float("nan")), 3),
                        "n_oos": r_tief["oos"].get("trades", 0), "pf_oos": round(r_tief["oos"].get("pf", float("nan")), 3),
                        "pf_oos_15": round(r_tief["oos_15"].get("pf", float("nan")), 3), "urteil": r_tief["urteil"]})
    res["varianten_gesamt"] = int(pd.read_csv(BT.VARIANTS)[["strategie", "params"]].drop_duplicates().shape[0])
    OUT_JSON.write_text(json.dumps(BT.clean(res), ensure_ascii=False, indent=1))
    OUT_MD.write_text(bericht(res) + "\n", encoding="utf-8")
    return res


def bericht(r: dict) -> str:
    p = lambda x: "–" if x is None or x != x else f"{x * 100:+.2f} %".replace(".", ",")
    f = lambda x: "–" if x is None or x != x else f"{x:.2f}".replace(".", ",")
    L = ["# B11 – Positionierungs-Extreme der Hebel-Fonds (CFTC COT, historischer Test)", "",
         f"Stand {r['erstellt']} · Regeln vorab: `{r['prereg']}` (Nachtrag 12.12.2026 ≈ 15:00) · Werkzeug `tools/desk_cot_test.py`", "",
         "COT-Daten: " + "; ".join(f"{k} {v['wochen']} Wochen ({v['von']} bis {v['bis']}), Perzentil ≤ 10 %: {v['tief']}×, ≥ 90 %: {v['hoch']}×"
                                    for k, v in r["cot"].items()) + f". Kurse Yahoo {r['beginn']} bis {r['stand']} (Daten-Hash {r['daten']}).", "",
         "| Regel | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |", "|---|---|---|---|---|---|---|---|---|---|"]
    for name, s, z in (("B11 `cot_hebel_tief` (Kauf, Hebel-Fonds extrem short)", r["strategien"][0], True),
                       ("`cot_hebel_hoch` (Kauf, Hebel-Fonds extrem long – nur beschreibend)", r["beschreibend_hoch"], False)):
        L.append(f"| {name} | {s['is'].get('trades', 0)} | {p(s['is'].get('avg'))} | {s['oos'].get('trades', 0)} | {p(s['oos'].get('avg'))} | "
                 f"{f(s['oos'].get('pf'))} | {f(s['oos_15'].get('pf'))} | {p(s['placebo']['p95'])} | {p(s['ueber_spy_oos'])} | **{s['urteil']}**{'' if z else ' (zählt nicht)'} |")
    if r["strategien"][0]["gruende"]:
        L += ["", "- B11 Gründe: " + "; ".join(r["strategien"][0]["gruende"])]
    L += ["", f"Gezählte Varianten insgesamt (alle Backtests): {r['varianten_gesamt']}.",
          "Grenzen (vorab benannt): nur SPY/QQQ (wenige, stark korrelierte Trades); Hebel-Fonds-Positionen enthalten Basisgeschäfte. Kein Einfluss auf die Annahme-Regel."]
    return "\n".join(L)


if __name__ == "__main__":
    r = lauf()
    print(r["cot"], r["strategien"][0]["urteil"], r["strategien"][0]["oos"].get("trades"), r["varianten_gesamt"])
