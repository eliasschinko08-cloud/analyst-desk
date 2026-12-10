"""B7: Insider-Cluster marktweit – historischer Test nach `docs/desk/PREREG_2026-12-07_backtests.md` (Nachtrag 10.12.2026).

    python -m tools.desk_insider_test daten     # SEC-Quartalsdatensätze laden → data/desk/insider_hist/kaeufe.csv.gz
    python -m tools.desk_insider_test kurse     # Stichprobe (≤ 500 Kürzel, Seed 7) + Yahoo-Kurse 10 J.
    python -m tools.desk_insider_test lauf      # Trades, IS/OOS, Placebo, Urteil → docs/desk/backtest_b7.md, data/desk/backtest_b7.json

Ausführung, Kosten, Placebo und Bestehen kommen unverändert aus `tools/desk_backtest.py`.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_backtest as BT
from tools.desk_sources import DATA, ROOT, _get

BASE = DATA / "insider_hist"
CACHE = BASE / "cache"            # ZIPs, nicht im Repo
KURSE = BASE / "kurse"            # Stichproben-Kurse, nicht im Repo (Hash im Bericht)
KAEUFE = BASE / "kaeufe.csv.gz"
EVENTS = BASE / "ereignisse.csv"
OUT_MD = ROOT / "docs" / "desk" / "backtest_b7.md"
OUT_JSON = DATA / "backtest_b7.json"
SEITE = "https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets"
ERSTES = "2016q4"
CHEF = re.compile(r"CEO|CFO|Chief Executive|Chief Financial|President", re.I)


def quartals_urls() -> list[tuple[str, str]]:
    html = _get(SEITE).text
    out = {}
    for href in re.findall(r'href="([^"]*?(\d{4}q\d)_form345\.zip)"', html):
        out[href[1]] = "https://www.sec.gov" + href[0] if href[0].startswith("/") else href[0]
    return sorted((q, u) for q, u in out.items() if q >= ERSTES)


def lies_quartal(z: bytes) -> pd.DataFrame:
    """Käufe (Code P) eines Quartals mit Meldedatum, Emittent, Kürzel, 10b5-1-Kennzeichen, Melder und Rolle."""
    zf = zipfile.ZipFile(io.BytesIO(z))

    def t(name, cols):
        return pd.read_csv(zf.open(name), sep="\t", usecols=cols, dtype=str, quoting=3, on_bad_lines="skip")
    nd = t("NONDERIV_TRANS.tsv", ["ACCESSION_NUMBER", "TRANS_DATE", "TRANS_CODE", "TRANS_SHARES", "TRANS_PRICEPERSHARE"])
    nd = nd[nd["TRANS_CODE"] == "P"]
    sub_cols = ["ACCESSION_NUMBER", "FILING_DATE", "DOCUMENT_TYPE", "ISSUERCIK", "ISSUERTRADINGSYMBOL"]
    hdr = pd.read_csv(zf.open("SUBMISSION.tsv"), sep="\t", nrows=0).columns
    if "AFF10B5ONE" in hdr:
        sub_cols.append("AFF10B5ONE")
    sub = t("SUBMISSION.tsv", sub_cols)
    ro = t("REPORTINGOWNER.tsv", ["ACCESSION_NUMBER", "RPTOWNERCIK", "RPTOWNER_RELATIONSHIP", "RPTOWNER_TITLE"])
    ro = ro.groupby("ACCESSION_NUMBER").agg(owner=("RPTOWNERCIK", "first"), n_owner=("RPTOWNERCIK", "nunique"),
                                            rel=("RPTOWNER_RELATIONSHIP", lambda s: "|".join(s.fillna(""))),
                                            titel=("RPTOWNER_TITLE", lambda s: "|".join(s.fillna("")))).reset_index()
    d = nd.merge(sub, on="ACCESSION_NUMBER").merge(ro, on="ACCESSION_NUMBER")
    d = d[d["DOCUMENT_TYPE"].isin(["4", "4/A"])]
    if "AFF10B5ONE" not in d:
        d["AFF10B5ONE"] = ""
    d["shares"] = pd.to_numeric(d["TRANS_SHARES"], errors="coerce")
    d["price"] = pd.to_numeric(d["TRANS_PRICEPERSHARE"], errors="coerce")
    d["filed"] = pd.to_datetime(d["FILING_DATE"], format="%d-%b-%Y", errors="coerce")
    d["trade"] = pd.to_datetime(d["TRANS_DATE"], format="%d-%b-%Y", errors="coerce")
    return pd.DataFrame({"accession": d["ACCESSION_NUMBER"], "filed": d["filed"], "trade": d["trade"],
                         "cik": d["ISSUERCIK"].str.lstrip("0"), "ticker": d["ISSUERTRADINGSYMBOL"].str.upper().str.strip(),
                         "owner": d["owner"], "n_owner": d["n_owner"], "rel": d["rel"], "titel": d["titel"],
                         "plan": d["AFF10B5ONE"].fillna("").isin(["1", "true", "True"]),
                         "shares": d["shares"], "price": d["price"]}).dropna(subset=["filed", "trade", "price"])


def daten(pause: float = 0.5) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    parts, stat = [], {}
    for q, u in quartals_urls():
        p = CACHE / f"{q}.csv.gz"
        if not p.exists():
            try:
                lies_quartal(_get(u, timeout=180).content).to_csv(p, index=False, compression="gzip")
            except Exception as e:
                stat[q] = f"fehler {str(e)[:50]}"
                continue
            time.sleep(pause)
        d = pd.read_csv(p, dtype={"cik": str, "owner": str, "ticker": str})
        stat[q] = len(d)
        parts.append(d)
    d = pd.concat(parts, ignore_index=True).drop_duplicates(["accession", "trade", "shares", "price", "owner"])
    d.to_csv(KAEUFE, index=False, compression={"method": "gzip", "mtime": 0})
    return {"quartale": len(stat), "kaeufe": len(d), "je_quartal": stat}


def ereignisse(k: pd.DataFrame, chef: bool = False, fenster: int = 10, hold_tage: int = 28) -> pd.DataFrame:
    """Cluster nach PREREG: ≥ 2 Melder, je ≥ 10 T$ im Fenster, Kurs ≥ 5 $, ohne 10b5-1 und reine 10-%-Eigner.
    Ereignistag = Meldedatum der Meldung, mit der das Cluster vollständig wird. Für denselben Emittenten erst wieder
    nach `hold_tage` Kalendertagen (≈ 20 Handelstage) – die endgültige Nicht-Überlappung sichert BT.strat_dates."""
    k = k[(k["price"] >= 5) & ~k["plan"].astype(bool) & k["ticker"].notna() & (k["ticker"] != "NONE")].copy()
    k = k[~k["rel"].fillna("").str.fullmatch(r"(TenPercentOwner\|?)+")]
    k["wert"] = k["shares"] * k["price"]
    k["chef"] = k["titel"].fillna("").str.contains(CHEF)
    k["filed"] = pd.to_datetime(k["filed"], format="%Y-%m-%d", errors="coerce")
    k["trade"] = pd.to_datetime(k["trade"], format="%Y-%m-%d", errors="coerce")
    k = k.dropna(subset=["filed", "trade"])
    k = k[(k["trade"] <= k["filed"]) & (k["trade"] >= k["filed"] - pd.Timedelta(days=60))]   # Tippfehler/Spätmeldungen raus
    out = []
    for (cik, tk), g in k.sort_values("filed").groupby(["cik", "ticker"]):
        frei_ab = pd.Timestamp.min
        for f in sorted(g["filed"].unique()):
            f = pd.Timestamp(f)
            if f < frei_ab:
                continue
            w = g[(g["filed"] <= f) & (g["trade"] >= f - pd.Timedelta(days=fenster + 4)) & (g["trade"] <= f)]
            # Handelstage der beteiligten Käufe innerhalb von 10 Kalendertagen zueinander
            w = w[w["trade"] >= w["trade"].max() - pd.Timedelta(days=fenster)]
            je = w.groupby("owner")["wert"].sum()
            je = je[je >= 10_000]
            if len(je) >= 2 and (not chef or w[w["owner"].isin(je.index)]["chef"].any()):
                out.append({"ticker": tk, "cik": cik, "meldedatum": f.date().isoformat(), "kaeufer": len(je),
                            "summe_usd": round(float(je.sum())), "chef": bool(w[w["owner"].isin(je.index)]["chef"].any())})
                frei_ab = f + pd.Timedelta(days=hold_tage)
    return pd.DataFrame(out)


def stichprobe(ev: pd.DataFrame, n: int = 500, seed: int = 7) -> list[str]:
    tk = sorted(ev["ticker"].unique())
    if len(tk) <= n:
        return tk
    return sorted(np.random.default_rng(seed).choice(tk, n, replace=False).tolist())


def kurse(pause: float = 0.6) -> dict:
    k = pd.read_csv(KAEUFE, dtype={"cik": str, "owner": str, "ticker": str})
    ev = ereignisse(k)
    ev.to_csv(EVENTS, index=False)
    tk = stichprobe(ev) + ["SPY"]
    KURSE.mkdir(parents=True, exist_ok=True)
    fehlt = [t for t in tk if not (KURSE / f"{t}.csv.gz").exists()]
    st = BT.fetch_history([t.replace(".", "-") for t in fehlt], base=KURSE, pause=pause)
    ok = sum(isinstance(v, int) for v in st.values())
    return {"ereignisse": len(ev), "emittenten": int(ev["ticker"].nunique()), "stichprobe": len(tk) - 1,
            "neu_geladen": ok, "ohne_kurse": len(fehlt) - ok}


def _handelbar(px: pd.DataFrame, j: int) -> bool:
    return j >= 61 and px["close"].iloc[j - 1] >= 5 and BT._turnover(px, j) >= 5e6


def trades_b7(ev: pd.DataFrame, px_map: dict, hold: int = 20) -> tuple[list, dict]:
    out, stat = [], {"ereignisse": 0, "ohne_kurse": 0, "nicht_handelbar": 0}
    for tk, g in ev.groupby("ticker"):
        stat["ereignisse"] += len(g)
        px = px_map.get(tk.replace(".", "-"))
        if px is None:
            stat["ohne_kurse"] += len(g)
            continue
        dates = []
        for d in pd.to_datetime(g["meldedatum"]):
            j = int(px.index.searchsorted(d, side="right"))          # erster Handelstag NACH dem Meldedatum
            if j >= len(px) or not _handelbar(px, j):
                stat["nicht_handelbar"] += 1
                continue
            dates.append(px.index[j])
        out += BT.strat_dates(tk.replace(".", "-"), px, dates, hold)
    return out, stat


def ueberrendite(trades: list, spy: pd.DataFrame) -> np.ndarray:
    o = spy["open"]
    x = []
    for t in trades:
        if t.entry_date in o.index and t.exit_date in o.index:
            x.append(t.gross - (o[t.exit_date] / o[t.entry_date] - 1))
    return np.array(x, float)


def lauf(log: bool = True) -> dict:
    k = pd.read_csv(KAEUFE, dtype={"cik": str, "owner": str, "ticker": str})
    px_map = {p.name[:-7]: BT.load(p.name[:-7], KURSE) for p in KURSE.glob("*.csv.gz")}
    px_map = {t: p for t, p in px_map.items() if p is not None and len(p) > 260}
    spy = px_map.get("SPY")
    tick = sorted(t for t in px_map if t != "SPY")
    dh = BT.data_hash(tick, KURSE)
    first = min(p.index[0] for p in px_map.values())
    last = max(p.index[-1] for p in px_map.values())
    samp = set(stichprobe(ereignisse(k)))
    res = {"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "prereg": BT.PREREG,
           "daten": dh, "beginn": str(first.date()), "stand": str(last.date()), "oos_ab": str(BT.OOS_START.date()),
           "kaeufe": len(k), "stichprobe": len(samp), "mit_kursen": len(tick), "strategien": []}
    for sid, name, chef in (("B7", "insider_cluster", False), ("B7c", "insider_cluster_chef", True)):
        ev = ereignisse(k, chef=chef)
        ev = ev[ev["ticker"].isin(samp)]
        tr, st = trades_b7(ev, px_map)
        tis = [t for t in tr if t.entry_date < BT.OOS_START and t.exit_date < BT.OOS_START]
        toos = [t for t in tr if t.entry_date >= BT.OOS_START]
        m_is, m_oos = BT.metrics(tis, first, BT.OOS_START), BT.metrics(toos, BT.OOS_START, last)
        m_oos15 = BT.metrics(toos, BT.OOS_START, last, 1.5)
        pl = BT.placebo(toos, px_map, BT.OOS_START, last + pd.Timedelta(days=1)) if toos else np.array([np.nan])
        p95 = float(np.nanquantile(pl, 0.95)) if np.isfinite(pl).any() else float("nan")
        urteil, why = BT.verdict(m_oos, m_oos15, m_is, p95)
        ue_is, ue_oos = ueberrendite(tis, spy), ueberrendite(toos, spy)
        gross = {}
        for lab, sel in (("klein (< 50 Mio. $/Tag)", lambda t: t.turnover < 50e6), ("groß (≥ 50 Mio. $/Tag)", lambda t: t.turnover >= 50e6)):
            v = [t for t in toos if sel(t)]
            gross[lab] = {"trades": len(v), "avg": float(BT.net_returns(v).mean()) if v else None,
                          "ueber_spy": float(ueberrendite(v, spy).mean()) if v else None}
        res["strategien"].append({"id": sid, "name": name, "ereignisse": st, "is": m_is, "oos": m_oos, "oos_15": m_oos15,
                                  "placebo": {"mittel": float(np.nanmean(pl)), "p95": p95, "n": BT.N_PLACEBO, "seed": BT.SEED},
                                  "ueber_spy_is": float(ue_is.mean()) if len(ue_is) else None,
                                  "ueber_spy_oos": float(ue_oos.mean()) if len(ue_oos) else None,
                                  "nach_groesse_oos": gross, "urteil": urteil, "gruende": why})
        if log:
            BT.log_variant({"zeit": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "id": sid,
                            "strategie": name, "params": json.dumps({"min_kaeufer": 2, "fenster": 10, "min_usd": 10000,
                                                                     "chef": chef, "hold": 20}, sort_keys=True),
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
    L = ["# B7 – Insider-Cluster marktweit (historischer Test)", "",
         f"Stand {r['erstellt']} · Regeln vorab: `{r['prereg']}` (Nachtrag 10.12.2026) · Werkzeug `tools/desk_insider_test.py`", "",
         f"Daten: SEC Insider Transactions Data Sets ab 2016Q4 ({r['kaeufe']:,} Kaufzeilen Code P), Kurse Yahoo "
         f"{r['beginn']} bis {r['stand']} (Daten-Hash {r['daten']}). Stichprobe {r['stichprobe']} Kürzel (Seed 7), davon "
         f"{r['mit_kursen']} mit Kursen. IS bis 31.12.2021, OOS ab {r['oos_ab']}.".replace(",", "."), "",
         "| ID | Ereignisse | ohne Kurse | nicht handelbar | IS Trades | IS Ø netto | OOS Trades | OOS Ø netto | PF OOS | PF 1,5× | Placebo-95 % | Ø über SPY (OOS) | Urteil |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in r["strategien"]:
        e = s["ereignisse"]
        L.append(f"| {s['id']} `{s['name']}` | {e['ereignisse']} | {e['ohne_kurse']} | {e['nicht_handelbar']} | "
                 f"{s['is'].get('trades', 0)} | {p(s['is'].get('avg'))} | {s['oos'].get('trades', 0)} | {p(s['oos'].get('avg'))} | "
                 f"{f(s['oos'].get('pf'))} | {f(s['oos_15'].get('pf'))} | {p(s['placebo']['p95'])} | {p(s['ueber_spy_oos'])} | "
                 f"**{s['urteil']}** |")
    L.append("")
    for s in r["strategien"]:
        if s["gruende"]:
            L.append(f"- {s['id']}: " + "; ".join(s["gruende"]))
        g = s["nach_groesse_oos"]
        L.append(f"- {s['id']} OOS nach Größe: " + " · ".join(f"{k}: {v['trades']} Trades, Ø {p(v['avg'])}, über SPY {p(v['ueber_spy'])}"
                                                            for k, v in g.items()))
    L += ["", f"Gezählte Varianten insgesamt (alle Backtests): {r['varianten_gesamt']}.",
          "Grenzen (vorab benannt): Survivorship – gestrichene Kürzel fehlen bei Yahoo (Spalte „ohne Kurse“), Ergebnis dadurch "
          "eher zu gut; Kurse nicht dividendenbereinigt; Kürzel zur Meldezeit. Kein Einfluss auf die Annahme-Regel."]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("was", choices=["daten", "kurse", "lauf"])
    a = ap.parse_args(argv)
    print({"daten": daten, "kurse": kurse, "lauf": lambda: {k: v for k, v in lauf().items() if k != "strategien"}}[a.was]())


if __name__ == "__main__":
    main()
