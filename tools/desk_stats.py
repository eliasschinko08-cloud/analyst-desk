"""Vertiefte Auswertung (06.12.2026) – ergänzt tools/desk_eval.py, ändert keine Regel und nicht die Annahme-Regel.

    python -m tools.desk_stats [--out docs/desk/statistik.md]

Für jedes Buch (Desk-Ideen, Schattenbuch, Radar-Protokoll):
1. Verlauf je abgeschlossener Idee: MAE (größter Zwischenverlust) und MFE (größter Zwischengewinn) ab Einstieg, Anteil des
   Stop-Abstands, der „verbraucht“ wurde → zeigt, ob Stops zu eng/zu weit und Ziele zu nah/zu fern sind.
2. Ergebnis-Zerlegung: Beta der Aktie gegen SPY aus 120 Handelstagen **vor** dem Einstieg; Marktanteil = Beta × SPY-Rendite
   im Haltezeitraum, Alpha = Netto-Rendite − Marktanteil. Trennt „Markt lief“ von „Auswahl war gut“.
3. Statistische Sicherheit: Bootstrap-Bandbreite (90 %) des Ø der Überrendite, Wahrscheinlichkeit Ø > 0, und wie viele Ideen
   nötig wären, um 0,5 % Ø-Überrendite (Schwelle der Annahme-Regel) mit 95 % Sicherheit / 80 % Trennschärfe nachzuweisen.
4. Nach Marktlage: Ergebnisse nach Quant-Ampel am Einstiegstag (aus desk/regime_log.csv, ab 06.12.2026 täglich geführt).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_eval as E

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data" / "desk" / "prices"
UNI = ROOT / "desk" / "universe.csv"
REGIME_LOG = ROOT / "desk" / "regime_log.csv"
BOOKS = {"Desk-Ideen": ROOT / "desk" / "signals.csv", "Schattenbuch": ROOT / "desk" / "shadow.csv",
         "Radar-Protokoll": ROOT / "desk" / "radar_log.csv"}
ANNAHME_UEBERRENDITE = 0.005


def _idx(px: pd.DataFrame, d) -> int:
    return int(np.searchsorted(px["date"].to_numpy(), pd.Timestamp(str(d)).date()))


def excursions(res: pd.DataFrame, sig: pd.DataFrame, prices: Path = PRICES) -> pd.DataFrame:
    """MAE/MFE je abgeschlossener Idee (auf Tageskerzen, ab Einstiegs-Eröffnung bis Ausstiegstag einschließlich)."""
    rows = []
    s = sig.set_index("id")
    for _, r in res[res["status"] == "closed"].iterrows():
        px = E.load_prices(prices / f"{r['ticker']}.csv")
        if px is None:
            continue
        i, j = _idx(px, r["entry"]), _idx(px, r["exit"])
        seg = px.iloc[i:j + 1]
        e = float(px["open"].iloc[i])
        stop = float(s.loc[r["id"], "stop_pct"])
        tgt = float(s.loc[r["id"], "target_pct"])
        mae, mfe = float(seg["low"].min() / e - 1), float(seg["high"].max() / e - 1)
        rows.append({"id": r["id"], "ticker": r["ticker"], "grund": r["reason"], "net": r["net"], "mae": mae, "mfe": mfe,
                     "stop_verbraucht": -mae / stop if stop else np.nan, "ziel_erreicht_anteil": mfe / tgt if tgt else np.nan,
                     "tage": j - i + 1})
    return pd.DataFrame(rows)


def beta(px: pd.DataFrame, spy: pd.DataFrame, before, n: int = 120) -> float:
    a = px[px["date"] < before].tail(n + 1).set_index("date")["close"].pct_change()
    b = spy.set_index("date")["close"].pct_change()
    j = pd.concat([a, b], axis=1, join="inner").dropna()
    if len(j) < 40:
        return float("nan")
    return float(np.cov(j.iloc[:, 0], j.iloc[:, 1])[0, 1] / j.iloc[:, 1].var())


def attribution(res: pd.DataFrame, prices: Path = PRICES) -> pd.DataFrame:
    spy = E.load_prices(prices / "SPY.csv")
    rows = []
    for _, r in res[(res["status"] == "closed") & (res["markt"] == "US")].iterrows():
        px = E.load_prices(prices / f"{r['ticker']}.csv")
        if px is None or spy is None:
            continue
        b = beta(px, spy, pd.Timestamp(str(r["entry"])).date())
        mkt = b * r["spy"] if np.isfinite(b) and np.isfinite(r["spy"]) else np.nan
        rows.append({"id": r["id"], "ticker": r["ticker"], "beta": b, "spy": r["spy"], "markt_anteil": mkt,
                     "net": r["net"], "alpha": r["net"] - mkt if np.isfinite(mkt) else np.nan})
    return pd.DataFrame(rows)


def bootstrap(x: np.ndarray, n: int = 5000, seed: int = 3) -> dict:
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    out = {"n": len(x)}
    if len(x) < 3:
        return out
    rng = np.random.default_rng(seed)
    m = rng.choice(x, (n, len(x))).mean(axis=1)
    out.update({"mittel": float(x.mean()), "ci90_unten": float(np.quantile(m, 0.05)), "ci90_oben": float(np.quantile(m, 0.95)),
                "p_mittel_gt_0": float((m > 0).mean())})
    return out


def needed_n(sd: float, effect: float = ANNAHME_UEBERRENDITE, z_a: float = 1.645, z_b: float = 0.8416) -> int:
    """Einseitiger Test: n = ((z_α + z_β)·σ / Effekt)². Zeigt, wie viele Ideen der Nachweis von 0,5 % braucht."""
    return int(np.ceil(((z_a + z_b) * sd / effect) ** 2)) if sd > 0 else 0


def regime_at(dates: pd.Series, path: Path = REGIME_LOG) -> pd.Series:
    if not path.exists():
        return pd.Series([None] * len(dates), index=dates.index)
    r = pd.read_csv(path).sort_values("datum")
    keys = r["datum"].astype(str).tolist()
    vals = r["ampel"].tolist()
    out = []
    for d in dates.astype(str):
        k = int(np.searchsorted(keys, d, side="right")) - 1   # letzte Ampel am oder vor dem Einstiegstag
        out.append(vals[k] if k >= 0 else None)
    return pd.Series(out, index=dates.index)


def log_regime(regime: dict, path: Path = REGIME_LOG, today: str | None = None) -> bool:
    """Hängt die Quant-Ampel des Tages an desk/regime_log.csv an (einmal je Tag, nur anhängen)."""
    today = today or pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d")
    if path.exists() and today in set(pd.read_csv(path)["datum"].astype(str)):
        return False
    pts = {p["name"]: p["wert"] for p in regime.get("punkte", [])}
    row = {"datum": today, "ampel": regime.get("ampel", ""), "vix": pts.get("VIX"), "hy": pts.get("HY-Aufschlag"),
           "kurve": pts.get("Zinskurve"), "rendite10": pts.get("10J-Rendite"), "dollar": pts.get("US-Dollar"),
           "spy": pts.get("SPY-Trend")}
    pd.DataFrame([row]).to_csv(path, mode="a", header=not path.exists(), index=False)
    return True


def book_stats(name: str, path: Path, prices: Path = PRICES) -> dict:
    if not path.exists() or not len(pd.read_csv(path)):
        return {"buch": name, "eintraege": 0}
    res, summ = E.run(path, prices, universe=UNI)
    sig = pd.read_csv(path)
    cl = res[res["status"] == "closed"]
    ex = excursions(res, sig, prices)
    at = attribution(res, prices)
    bs = bootstrap(cl["excess"].to_numpy(float)) if len(cl) else {"n": 0}
    sd = float(np.nanstd(cl["excess"], ddof=1)) if len(cl) > 4 else 0.06      # Annahme 6 % bis genug Fälle da sind
    reg = pd.DataFrame()
    if len(cl):
        cl = cl.assign(ampel=regime_at(cl["entry"]))
        reg = cl.dropna(subset=["ampel"]).groupby("ampel")["net"].agg(["count", "mean"]).reset_index() if cl["ampel"].notna().any() else reg
    return {"buch": name, "eintraege": len(res), "abgeschlossen": len(cl), "summary": summ, "bootstrap": bs,
            "sd_annahme": len(cl) <= 4, "sd": sd, "noetig_n": needed_n(sd), "verlauf": ex, "zerlegung": at, "nach_ampel": reg}


FEATURES = ["score", "sue", "umsatz_yoy", "op_marge", "aktien_yoy", "r_3m", "rs_3m", "abst_hoch", "rsi14", "ins_kauf_usd"]


def feature_ic(snap: Path = ROOT / "data" / "desk" / "snapshots", prices: Path = PRICES, horizon: int = 20) -> pd.DataFrame:
    """Merkmals-Labor: Rangkorrelation (Spearman) je Schnappschuss-Tag zwischen Merkmal und Überrendite gegenüber SPY
    der folgenden `horizon` Handelstage (Einstieg Schlusskurs des ersten Handelstags nach dem Schnappschuss).
    Nur reife Tage (Zukunft vollständig bekannt). Ø IC und Anteil positiver Tage je Merkmal."""
    fs = sorted(snap.glob("*.csv"))
    spy = E.load_prices(prices / "SPY.csv")
    if not fs or spy is None:
        return pd.DataFrame()
    cache, rows = {}, []
    for f in fs:
        d = pd.read_csv(f)
        day = pd.Timestamp(f.stem).date()
        i0 = int(np.searchsorted(spy["date"].to_numpy(), day, side="right"))
        if i0 + horizon >= len(spy):
            continue                                              # noch nicht reif
        d0, d1 = spy["date"].iloc[i0], spy["date"].iloc[i0 + horizon]
        rs = spy["close"].iloc[i0 + horizon] / spy["close"].iloc[i0] - 1
        fwd = {}
        for t in d["ticker"]:
            if t not in cache:
                cache[t] = E.load_prices(prices / f"{t}.csv")
            px = cache[t]
            if px is None:
                continue
            a = px[px["date"] == d0]["close"]
            b = px[px["date"] == d1]["close"]
            if len(a) and len(b):
                fwd[t] = float(b.iloc[0] / a.iloc[0] - 1 - rs)
        d["fwd"] = d["ticker"].map(fwd)
        for k in FEATURES:
            if k not in d:
                continue
            x = d[[k, "fwd"]].apply(pd.to_numeric, errors="coerce").dropna()
            if len(x) >= 8 and x[k].nunique() > 2:
                rows.append({"datum": f.stem, "merkmal": k, "n": len(x), "ic": float(x[k].rank().corr(x["fwd"].rank()))})
    if not rows:
        return pd.DataFrame()
    r = pd.DataFrame(rows)
    return (r.groupby("merkmal").agg(tage=("ic", "size"), n_mittel=("n", "mean"), ic_mittel=("ic", "mean"),
                                     anteil_positiv=("ic", lambda v: float((v > 0).mean()))).reset_index()
            .sort_values("ic_mittel", ascending=False))


def _f(x, pct=True):
    return "–" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:+.2%}" if pct else f"{x:.2f}")


def report() -> str:
    L = ["# Vertiefte Auswertung (Verlauf, Zerlegung, statistische Sicherheit, Marktlage)", "",
         f"Stand: {pd.Timestamp.now(tz='Europe/Berlin'):%d.%m.%Y %H:%M} · Ergänzt `docs/desk/auswertung.md`; die Annahme-Regel "
         "bleibt allein maßgeblich.", ""]
    for name, p in BOOKS.items():
        b = book_stats(name, p)
        L += [f"## {name}", ""]
        if not b["eintraege"]:
            L += ["Noch keine Einträge.", ""]
            continue
        bs = b["bootstrap"]
        L += [f"- Einträge {b['eintraege']}, abgeschlossen {b['abgeschlossen']}",
              f"- Ø Überrendite {_f(bs.get('mittel'))}, 90-%-Bandbreite {_f(bs.get('ci90_unten'))} … {_f(bs.get('ci90_oben'))}, "
              f"P(Ø > 0) {bs.get('p_mittel_gt_0', float('nan')):.0%}" if bs.get("n", 0) >= 3 else
              "- Bootstrap ab 3 abgeschlossenen Fällen",
              f"- Für den Nachweis von +0,5 % Ø-Überrendite (95 % Sicherheit, 80 % Trennschärfe) nötig: **≈ {b['noetig_n']} Ideen** "
              f"(Streuung {b['sd']:.1%}{', Annahme bis 5 Fälle vorliegen' if b['sd_annahme'] else ''}).", ""]
        if len(b["verlauf"]):
            v = b["verlauf"]
            L += ["Verlauf (MAE/MFE):", "", v.to_markdown(index=False, floatfmt=".3f"), "",
                  f"Ø verbrauchter Stop-Abstand {v['stop_verbraucht'].mean():.0%}; Ø erreichter Ziel-Anteil "
                  f"{v['ziel_erreicht_anteil'].mean():.0%}.", ""]
        if len(b["zerlegung"]):
            z = b["zerlegung"]
            L += ["Zerlegung Markt/Alpha:", "", z.to_markdown(index=False, floatfmt=".3f"), "",
                  f"Ø Alpha {_f(z['alpha'].mean())} · Ø Marktanteil {_f(z['markt_anteil'].mean())}", ""]
        if len(b["nach_ampel"]):
            L += ["Nach Quant-Ampel am Einstiegstag:", "", b["nach_ampel"].to_markdown(index=False, floatfmt=".4f"), ""]
    # 19.12.2026 (Nutzer, Punkt 5): Kennzahlen der Papierdepot-Kurve mit quantstats
    try:
        from tools import desk_kennzahlen as K, desk_paper as P
        L += K.markdown(K.kennzahlen(P.simulate_book()["verlauf"]))
    except Exception as e:   # Paket fehlt oder keine Kurve → Auswertung läuft ohne diesen Teil
        L += ["## Papierdepot gegen SPY (quantstats)", "", f"Nicht berechnet: {type(e).__name__}.", ""]
    ic = feature_ic()
    nsnap = len(list((ROOT / "data" / "desk" / "snapshots").glob("*.csv")))
    L += ["## Merkmals-Labor (Schnappschüsse → Überrendite 20 Handelstage)", ""]
    if len(ic):
        L += [ic.to_markdown(index=False, floatfmt=".3f"), "",
              "IC = Rangkorrelation Merkmal ↔ spätere Überrendite gegenüber SPY; über 0,05 im Mittel und überwiegend positiv "
              "gilt als brauchbar. Wenige Tage oder Ticker = Zufall möglich.", ""]
    else:
        L += [f"{nsnap} Schnappschuss-Tage gespeichert, noch keiner reif (braucht 20 Handelstage Zukunft und Kurse für "
              "≥ 8 Ticker). Erste Auswertung frühestens Anfang Januar 2027.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    t = report()
    print(t)
    if a.out:
        Path(a.out).write_text(t + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
