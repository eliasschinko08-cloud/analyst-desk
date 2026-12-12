"""B8: 13D-Erstmeldungen marktweit – historischer Test nach `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 12.12.2026).

    python -m tools.desk_13d_test daten     # SEC Full-Index form.idx je Quartal → data/desk/13d_hist/meldungen.csv.gz
    python -m tools.desk_13d_test kurse     # Ereignisse, Stichprobe (≤ 500 Kürzel, Seed 7) + Yahoo-Kurse 10 J.
    python -m tools.desk_13d_test lauf      # Trades, IS/OOS, Placebo, Urteil → docs/desk/backtest_b8.md, data/desk/backtest_b8.json

Ausführung, Kosten, Placebo, Handelbarkeit und Bestehen wie B7 (`tools/desk_insider_test.py`, `tools/desk_backtest.py`).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import time
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_backtest as BT
from tools import desk_insider_test as B7
from tools.desk_sources import DATA, ROOT, UA, cik_map

BASE = DATA / "13d_hist"
KURSE = BASE / "kurse"                # nicht im Repo (Hash im Bericht)
MELD = BASE / "meldungen.csv.gz"
EVENTS = BASE / "ereignisse.csv"
OUT_MD = ROOT / "docs" / "desk" / "backtest_b8.md"
OUT_JSON = DATA / "backtest_b8.json"
IDX = "https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx"
ZEILE = re.compile(r"^(SC 13D|SCHEDULE 13D)\s{2,}(.+?)\s{2,}(\d+)\s{2,}(\d{4}-\d{2}-\d{2})\s{2,}(\S+)\s*$")


def quartale(start: int = 2016, heute=None) -> list[tuple[int, int]]:
    """Alle Quartale ab `start`, nur vollständig abgeschlossene."""
    heute = pd.Timestamp(heute) if heute is not None else pd.Timestamp.now()
    out, y = [], start
    while True:
        for q in range(1, 5):
            ende = pd.Timestamp(year=y, month=3 * q, day=1) + pd.offsets.MonthEnd(0)
            if ende >= heute.normalize():
                return out
            out.append((y, q))
        y += 1


def parse_idx(text: str) -> list[dict]:
    """Nur Erstmeldungen (kein /A). Eine Zeile je beteiligter Partei."""
    rows = []
    for l in text.splitlines():
        m = ZEILE.match(l)
        if m:
            rows.append({"form": m.group(1), "name": m.group(2).strip(), "cik": int(m.group(3)), "filed": m.group(4),
                         "datei": m.group(5)})
    return rows


def daten(pause: float = 0.5, get=None) -> dict:
    import requests
    get = get or (lambda u: requests.get(u, headers=UA, timeout=120))
    BASE.mkdir(parents=True, exist_ok=True)
    alt = pd.read_csv(MELD) if MELD.exists() else pd.DataFrame(columns=["form", "name", "cik", "filed", "datei", "quartal"])
    fertig = set(alt["quartal"]) if len(alt) else set()
    neu, st = [], {}
    for y, q in quartale():
        key = f"{y}Q{q}"
        if key in fertig:
            continue
        r = get(IDX.format(y=y, q=q))
        if r.status_code != 200:
            st[key] = f"HTTP {r.status_code}"
            continue
        rows = parse_idx(r.text)
        for x in rows:
            x["quartal"] = key
        neu += rows
        st[key] = len(rows)
        time.sleep(pause)
    if neu:
        pd.concat([alt, pd.DataFrame(neu)]).to_csv(MELD, index=False)
    return {"quartale_neu": len(st), "zeilen_neu": len(neu), "fehler": {k: v for k, v in st.items() if isinstance(v, str)}}


def ereignisse(m: pd.DataFrame, tick: dict, hold_tage: int = 28) -> tuple[pd.DataFrame, dict]:
    """Zielfirma = die einzige beteiligte CIK mit Kürzel (heutige SEC-Liste); sonst verworfen. Nicht-Überlappung je Zielfirma."""
    st = {"meldungen": 0, "ohne_kuerzel": 0, "mehrdeutig": 0}
    out = []
    # Dieselbe Meldung steht je Partei unter edgar/data/<CIK der Partei>/<Aktenzeichen>.txt → nach Aktenzeichen gruppieren (12.12.2026,
    # vor dem ersten Lauf korrigiert)
    m = m.assign(akte=m["datei"].astype(str).str.rsplit("/", n=1).str[-1])
    for datei, g in m.groupby("akte"):
        st["meldungen"] += 1
        mit = sorted({int(c) for c in g["cik"] if int(c) in tick})
        if not mit:
            st["ohne_kuerzel"] += 1
            continue
        if len(mit) > 1:
            st["mehrdeutig"] += 1
            continue
        out.append({"ticker": tick[mit[0]], "cik": mit[0], "meldedatum": g["filed"].iloc[0], "datei": datei})
    ev = pd.DataFrame(out)
    if not len(ev):
        return ev, st
    keep = []
    for tk, g in ev.sort_values("meldedatum").groupby("ticker"):
        frei = pd.Timestamp.min
        for r in g.itertuples():
            d = pd.Timestamp(r.meldedatum)
            if d >= frei:
                keep.append(r._asdict())
                frei = d + pd.Timedelta(days=hold_tage)
    ev = pd.DataFrame(keep).drop(columns=["Index"], errors="ignore")
    st["ereignisse"] = len(ev)
    return ev, st


def _tickmap() -> dict:
    return {cik: tk for tk, cik in cik_map().items()}


def kurse(pause: float = 0.6) -> dict:
    ev, st = ereignisse(pd.read_csv(MELD), _tickmap())
    ev.to_csv(EVENTS, index=False)
    tk = B7.stichprobe(ev) + ["SPY"]
    KURSE.mkdir(parents=True, exist_ok=True)
    for t in tk:                                   # schon für B7 geladene Kurse wiederverwenden (gleiche Quelle)
        src = B7.KURSE / f"{t.replace('.', '-')}.csv.gz"
        dst = KURSE / src.name
        if src.exists() and not dst.exists():
            shutil.copy(src, dst)
    fehlt = [t for t in tk if not (KURSE / f"{t.replace('.', '-')}.csv.gz").exists()]
    res = BT.fetch_history([t.replace(".", "-") for t in fehlt], base=KURSE, pause=pause)
    ok = sum(isinstance(v, int) for v in res.values())
    return {**st, "emittenten": int(ev["ticker"].nunique()) if len(ev) else 0, "stichprobe": len(tk) - 1,
            "neu_geladen": ok, "ohne_kurse": len(fehlt) - ok}


def lauf(log: bool = True) -> dict:
    m = pd.read_csv(MELD)
    ev_all, st0 = ereignisse(m, _tickmap())
    px_map = {p.name[:-7]: BT.load(p.name[:-7], KURSE) for p in KURSE.glob("*.csv.gz")}
    px_map = {t: p for t, p in px_map.items() if p is not None and len(p) > 260}
    spy = px_map.get("SPY")
    tick = sorted(t for t in px_map if t != "SPY")
    dh = BT.data_hash(tick, KURSE)
    first = min(p.index[0] for p in px_map.values())
    last = max(p.index[-1] for p in px_map.values())
    samp = set(B7.stichprobe(ev_all))
    ev = ev_all[ev_all["ticker"].isin(samp)]
    tr, st = B7.trades_b7(ev, px_map)
    tis = [t for t in tr if t.entry_date < BT.OOS_START and t.exit_date < BT.OOS_START]
    toos = [t for t in tr if t.entry_date >= BT.OOS_START]
    m_is, m_oos = BT.metrics(tis, first, BT.OOS_START), BT.metrics(toos, BT.OOS_START, last)
    m_oos15 = BT.metrics(toos, BT.OOS_START, last, 1.5)
    pl = BT.placebo(toos, px_map, BT.OOS_START, last + pd.Timedelta(days=1)) if toos else np.array([np.nan])
    p95 = float(np.nanquantile(pl, 0.95)) if np.isfinite(pl).any() else float("nan")
    urteil, why = BT.verdict(m_oos, m_oos15, m_is, p95)
    ue_is, ue_oos = B7.ueberrendite(tis, spy), B7.ueberrendite(toos, spy)
    res = {"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "prereg": BT.PREREG, "daten": dh,
           "beginn": str(first.date()), "stand": str(last.date()), "oos_ab": str(BT.OOS_START.date()),
           "zuordnung": st0, "stichprobe": len(samp), "mit_kursen": len(tick),
           "strategien": [{"id": "B8", "name": "dreizehn_d", "ereignisse": st, "is": m_is, "oos": m_oos, "oos_15": m_oos15,
                           "placebo": {"mittel": float(np.nanmean(pl)), "p95": p95, "n": BT.N_PLACEBO, "seed": BT.SEED},
                           "ueber_spy_is": float(ue_is.mean()) if len(ue_is) else None,
                           "ueber_spy_oos": float(ue_oos.mean()) if len(ue_oos) else None, "urteil": urteil, "gruende": why}]}
    if log:
        BT.log_variant({"zeit": res["erstellt"], "id": "B8", "strategie": "dreizehn_d",
                        "params": json.dumps({"form": "SC 13D|SCHEDULE 13D", "hold": 20, "sperre_tage": 28}, sort_keys=True),
                        "daten": dh, "n_is": m_is.get("trades", 0), "pf_is": round(m_is.get("pf", float("nan")), 3),
                        "n_oos": m_oos.get("trades", 0), "pf_oos": round(m_oos.get("pf", float("nan")), 3),
                        "pf_oos_15": round(m_oos15.get("pf", float("nan")), 3), "urteil": urteil})
    res["varianten_gesamt"] = int(pd.read_csv(BT.VARIANTS)[["strategie", "params"]].drop_duplicates().shape[0])
    OUT_JSON.write_text(json.dumps(BT.clean(res), ensure_ascii=False, indent=1))
    OUT_MD.write_text(bericht(res) + "\n", encoding="utf-8")
    return res


def bericht(r: dict) -> str:
    p = lambda x: "–" if x is None or x != x else f"{x * 100:+.2f} %".replace(".", ",")
    f = lambda x: "–" if x is None or x != x else f"{x:.2f}".replace(".", ",")
    z = r["zuordnung"]
    s = r["strategien"][0]
    e = s["ereignisse"]
    L = ["# B8 – 13D-Erstmeldungen marktweit (historischer Test)", "",
         f"Stand {r['erstellt']} · Regeln vorab: `{r['prereg']}` (Nachtrag 12.12.2026) · Werkzeug `tools/desk_13d_test.py`", "",
         f"Daten: SEC Full-Index ab 2016Q1, {z['meldungen']} Erstmeldungen (SC 13D / SCHEDULE 13D); Zielfirma nicht bestimmbar: "
         f"{z['ohne_kuerzel']} ohne Kürzel, {z['mehrdeutig']} mehrdeutig. Kurse Yahoo {r['beginn']} bis {r['stand']} (Daten-Hash {r['daten']}). "
         f"Stichprobe {r['stichprobe']} Kürzel (Seed 7), davon {r['mit_kursen']} mit Kursen. IS bis 31.12.2021, OOS ab {r['oos_ab']}.", "",
         "| ID | Ereignisse | ohne Kurse | nicht handelbar | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
         f"| B8 `dreizehn_d` | {e['ereignisse']} | {e['ohne_kurse']} | {e['nicht_handelbar']} | {s['is'].get('trades', 0)} | {p(s['is'].get('avg'))} | "
         f"{s['oos'].get('trades', 0)} | {p(s['oos'].get('avg'))} | {f(s['oos'].get('pf'))} | {f(s['oos_15'].get('pf'))} | {p(s['placebo']['p95'])} | "
         f"{p(s['ueber_spy_oos'])} | **{s['urteil']}** |", ""]
    if s["gruende"]:
        L.append("- Gründe: " + "; ".join(s["gruende"]))
    L += ["", f"Gezählte Varianten insgesamt (alle Backtests): {r['varianten_gesamt']}.",
          "Grenzen (vorab benannt): Survivorship doppelt (Tickerliste von heute, Yahoo ohne gestrichene Kürzel) → eher zu gut; Zielfirma per "
          "Kürzel-Regel geschätzt; Ankündigungstag nicht im Trade; Kurse nicht dividendenbereinigt. Kein Einfluss auf die Annahme-Regel."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=["daten", "kurse", "lauf"])
    a = ap.parse_args(argv)
    print({"daten": daten, "kurse": kurse, "lauf": lambda: {k: v for k, v in lauf().items() if k != "strategien"}}[a.was]())


if __name__ == "__main__":
    main()
