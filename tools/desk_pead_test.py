"""B9: Drift nach starker Zahlen-Reaktion (Universum, 8-K 2.02) – historischer Test nach
`docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026 nachmittags).

    python -m tools.desk_pead_test     # Ereignisse, Trades, IS/OOS, Placebo, Urteil → docs/desk/backtest_b9.md, data/desk/backtest_b9.json

Ausführung, Kosten, Placebo, Handelbarkeit und Bestehen wie B7/B8 (`tools/desk_backtest.py`).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from tools import desk_backtest as BT
from tools import desk_insider_test as B7
from tools import desk_quant as Q
from tools.desk_sources import DATA, ROOT

OUT_MD = ROOT / "docs" / "desk" / "backtest_b9.md"
OUT_JSON = DATA / "backtest_b9.json"
K = 2.0          # AR ≥ K × ATR-Anteil


def ereignisse(ev: pd.DataFrame, px_map: dict, spy: pd.DataFrame, k: float = K, richtung: int = 1) -> tuple[dict, dict]:
    """Je Ticker die Einstiegstage (Eröffnung i+1) nach Reaktionstagen mit AR ≥ k·ATR (richtung=+1) bzw. ≤ −k·ATR (−1)."""
    sret = spy["close"].pct_change()
    out, st = {}, {"meldungen": 0, "ohne_kurse": 0, "zu_frueh": 0, "signale": 0}
    for tk, g in ev.groupby("ticker"):
        px = px_map.get(tk)
        st["meldungen"] += len(g)
        if px is None:
            st["ohne_kurse"] += len(g)
            continue
        dates = [d.date() for d in px.index]
        a = Q.atr(px.reset_index())
        c = px["close"].to_numpy(float)
        ds = []
        for acc in g["accepted_utc"]:
            i = Q.reaction_day(acc, dates)
            if i is None or i < 20 or i + 1 >= len(px) or not np.isfinite(a.iloc[i - 1]):
                st["zu_frueh"] += 1
                continue
            d = px.index[i]
            if d not in sret.index or not np.isfinite(sret.loc[d]):
                st["zu_frueh"] += 1
                continue
            ar = c[i] / c[i - 1] - 1 - float(sret.loc[d])
            sig = a.iloc[i - 1] / c[i - 1]
            if (richtung > 0 and ar >= k * sig) or (richtung < 0 and ar <= -k * sig):
                if B7._handelbar(px, i + 1):
                    ds.append(px.index[i + 1])
        if ds:
            out[tk] = ds
            st["signale"] += len(ds)
    return out, st


def auswerten(dates: dict, px_map: dict, spy: pd.DataFrame, first, last) -> dict:
    tr = []
    for tk, ds in dates.items():
        tr += BT.strat_dates(tk, px_map[tk], ds, 20)
    tis = [t for t in tr if t.entry_date < BT.OOS_START and t.exit_date < BT.OOS_START]
    toos = [t for t in tr if t.entry_date >= BT.OOS_START]
    m_is, m_oos = BT.metrics(tis, first, BT.OOS_START), BT.metrics(toos, BT.OOS_START, last)
    m_oos15 = BT.metrics(toos, BT.OOS_START, last, 1.5)
    pl = BT.placebo(toos, px_map, BT.OOS_START, last + pd.Timedelta(days=1)) if toos else np.array([np.nan])
    p95 = float(np.nanquantile(pl, 0.95)) if np.isfinite(pl).any() else float("nan")
    urteil, why = BT.verdict(m_oos, m_oos15, m_is, p95)
    ue_oos = B7.ueberrendite(toos, spy)
    return {"is": m_is, "oos": m_oos, "oos_15": m_oos15, "placebo": {"mittel": float(np.nanmean(pl)), "p95": p95},
            "ueber_spy_oos": float(ue_oos.mean()) if len(ue_oos) else None, "urteil": urteil, "gruende": why}


def lauf(log: bool = True) -> dict:
    uni = BT.universe()
    us = set(uni[(uni["markt"] == "US") & (uni["status"] == "aktiv")]["ticker"])
    ev = pd.read_csv(DATA / "earnings_8k.csv")
    ev = ev[(ev["form"] == "8-K") & ev["ticker"].isin(us)]
    px_map = {t: BT.load(t) for t in sorted(us)}
    px_map = {t: p for t, p in px_map.items() if p is not None and len(p) > 260}
    spy = BT.load("SPY")
    dh = BT.data_hash(sorted(px_map), BT.HIST)
    first = min(p.index[0] for p in px_map.values())
    last = max(p.index[-1] for p in px_map.values())
    d_hoch, st_hoch = ereignisse(ev, px_map, spy, K, +1)
    d_tief, st_tief = ereignisse(ev, px_map, spy, K, -1)
    full = {**px_map, "SPY": spy}
    hoch = auswerten(d_hoch, full, spy, first, last)
    tief = auswerten(d_tief, full, spy, first, last)
    res = {"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "prereg": BT.PREREG, "daten": dh,
           "beginn": str(first.date()), "stand": str(last.date()), "oos_ab": str(BT.OOS_START.date()), "werte": len(px_map),
           "B9": {"id": "B9", "name": "ear_hoch", "ereignisse": st_hoch, **hoch},
           "beschreibend_tief": {"name": "ear_tief (nur beschreibend, keine Variante)", "ereignisse": st_tief, **tief}}
    if log:
        BT.log_variant({"zeit": res["erstellt"], "id": "B9", "strategie": "ear_hoch",
                        "params": json.dumps({"k_atr": K, "hold": 20, "quelle": "8-K 2.02"}, sort_keys=True), "daten": dh,
                        "n_is": hoch["is"].get("trades", 0), "pf_is": round(hoch["is"].get("pf", float("nan")), 3),
                        "n_oos": hoch["oos"].get("trades", 0), "pf_oos": round(hoch["oos"].get("pf", float("nan")), 3),
                        "pf_oos_15": round(hoch["oos_15"].get("pf", float("nan")), 3), "urteil": hoch["urteil"]})
    res["varianten_gesamt"] = int(pd.read_csv(BT.VARIANTS)[["strategie", "params"]].drop_duplicates().shape[0])
    OUT_JSON.write_text(json.dumps(BT.clean(res), ensure_ascii=False, indent=1))
    OUT_MD.write_text(bericht(res) + "\n", encoding="utf-8")
    return res


def bericht(r: dict) -> str:
    p = lambda x: "–" if x is None or x != x else f"{x * 100:+.2f} %".replace(".", ",")
    f = lambda x: "–" if x is None or x != x else f"{x:.2f}".replace(".", ",")
    L = ["# B9 – Drift nach starker Zahlen-Reaktion (historischer Test)", "",
         f"Stand {r['erstellt']} · Regeln vorab: `{r['prereg']}` (Nachtrag 12.12.2026 nachmittags) · Werkzeug `tools/desk_pead_test.py`", "",
         f"Daten: SEC 8-K 2.02 der US-Universumswerte, Kurse Yahoo {r['beginn']} bis {r['stand']} ({r['werte']} Werte, Daten-Hash {r['daten']}). "
         f"Signal: Überrendite am Reaktionstag ≥ 2 × ATR-Anteil; Einstieg Eröffnung am Folgetag, 20 Handelstage. IS bis 31.12.2021, OOS ab {r['oos_ab']}.", "",
         "| Regel | Meldungen | Signale | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in ("B9", "beschreibend_tief"):
        s = r[key]
        e = s["ereignisse"]
        name = "B9 `ear_hoch`" if key == "B9" else "`ear_tief` (nur beschreibend)"
        L.append(f"| {name} | {e['meldungen']} | {e['signale']} | {s['is'].get('trades', 0)} | {p(s['is'].get('avg'))} | {s['oos'].get('trades', 0)} | "
                 f"{p(s['oos'].get('avg'))} | {f(s['oos'].get('pf'))} | {f(s['oos_15'].get('pf'))} | {p(s['placebo']['p95'])} | {p(s['ueber_spy_oos'])} | "
                 f"**{s['urteil']}**{'' if key == 'B9' else ' (zählt nicht)'} |")
    L.append("")
    if r["B9"]["gruende"]:
        L.append("- B9 Gründe: " + "; ".join(r["B9"]["gruende"]))
    L += ["", f"Gezählte Varianten insgesamt (alle Backtests): {r['varianten_gesamt']}.",
          "Grenzen (vorab benannt): starke Survivorship (heutige Großwerte) → eher zu gut; Kurse nicht dividendenbereinigt; alte 8-K-Zeiten ggf. ungenau. "
          "Kein Einfluss auf die Annahme-Regel."]
    return "\n".join(L)


def main(argv=None):
    r = lauf()
    print({k: v for k, v in r.items() if k not in ("B9", "beschreibend_tief")}, r["B9"]["urteil"])


if __name__ == "__main__":
    main()
