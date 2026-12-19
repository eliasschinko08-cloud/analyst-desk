"""Quant-Werkbank des Desks (06.12.2026): Faktoren, Basisraten-Prognose, Stop/Ziel-Vorschlag, Kandidaten-Radar,
Makro-Regime und Insider-Cluster.

    python -m tools.desk_quant                 # Übersicht auf der Konsole
    python -m tools.desk_quant --out docs/desk/quant.md

Wichtig (KONZEPT): Alles hier ist **Information für das Analystenteam**, keine Idee und keine Regeländerung. Ideen entstehen
nur über den Team-Prozess mit Risiko-Freigabe; die Annahme-Regel bleibt unverändert. Die Basisrate ist der Vergleichswert
für die eigene Prognose (`desk/forecasts.csv`): Sie beantwortet „Wie oft hätte diese Aktie mit genau diesem Stop/Ziel/
Zeitlimit in der Vergangenheit das Ziel zuerst erreicht?“ – nur mit Kursen **vor** dem Einstiegstag (kein Blick in die Zukunft).
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_eval as E
from tools import desk_sources as SRC

ROOT = Path(__file__).resolve().parents[1]
PRICES = ROOT / "data" / "desk" / "prices"
MIN_HIST = 20          # Mindest-Kurstage für Radar und Einschätzung (KONZEPT-Nachtrag 19.12.2026 (1), vorher 30/60)
MIN_EMP = 250         # ab so vielen (überlappenden) historischen Fällen zählt nur die Empirie; darunter Mischung mit Simulation
N_SIM = 4000
EMP_MAX = 0.5         # Obergrenze für das Gewicht der Empirie (seit 06.12.2026 spät)


# ------------------------------------------------------------------ Faktoren
def atr(px: pd.DataFrame, n: int = 14) -> pd.Series:
    h, l, c = px["high"], px["low"], px["close"]
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def _ret(c: pd.Series, n: int) -> float:
    return float(c.iloc[-1] / c.iloc[-1 - n] - 1) if len(c) > n else float("nan")


def features(px: pd.DataFrame, bench: pd.DataFrame | None = None) -> dict:
    """Kennzahlen zum letzten Schlusskurs. Fehlende Historie → NaN (z. B. 200-Tage-Linie bei nur 100 Tagen)."""
    c = px["close"].astype(float).reset_index(drop=True)
    n = len(c)
    f = {"tage": n, "datum": str(px["date"].iloc[-1]), "schluss": float(c.iloc[-1])}
    for k, d in (("r_1w", 5), ("r_1m", 21), ("r_3m", 63), ("r_6m", 126), ("r_12m", 252)):
        f[k] = _ret(c, d)
    f["sma50"] = float(c.tail(50).mean()) if n >= 50 else float("nan")
    f["sma200"] = float(c.tail(200).mean()) if n >= 200 else float("nan")
    f["ueber_sma50"] = bool(c.iloc[-1] > f["sma50"]) if n >= 50 else None
    f["ueber_sma200"] = bool(c.iloc[-1] > f["sma200"]) if n >= 200 else None
    win = px.tail(252)
    f["hoch_fenster_tage"] = len(win)
    f["abst_hoch"] = float(c.iloc[-1] / win["high"].max() - 1)   # 52W-Hoch, falls ≥ 252 Tage, sonst Fensterhoch
    f["abst_tief"] = float(c.iloc[-1] / win["low"].min() - 1)
    a = atr(px.reset_index(drop=True))
    f["atr_pct"] = float(a.iloc[-1] / c.iloc[-1]) if n > 15 else float("nan")
    lr = np.log(c).diff().dropna()
    f["vol_20d"] = float(lr.tail(20).std() * np.sqrt(252)) if len(lr) >= 20 else float("nan")
    if "volume" in px and px["volume"].notna().tail(20).all() and n >= 20:
        dv = (px["close"] * px["volume"]).tail(20)
        f["umsatz_usd_20d"] = float(dv.mean())
        f["vol_ratio"] = float(px["volume"].iloc[-1] / px["volume"].tail(20).mean())
    else:
        f["umsatz_usd_20d"], f["vol_ratio"] = float("nan"), float("nan")
    # RSI(14)
    d = c.diff()
    up, dn = d.clip(lower=0).rolling(14).mean(), (-d.clip(upper=0)).rolling(14).mean()
    f["rsi14"] = float(100 - 100 / (1 + up.iloc[-1] / dn.iloc[-1])) if n > 15 and dn.iloc[-1] > 0 else float("nan")
    if bench is not None and len(bench):
        b = bench.set_index(bench["date"].astype(str))["close"]
        common = [x for x in px["date"].astype(str) if x in b.index]
        if len(common) > 63:
            s = px.set_index(px["date"].astype(str))["close"].loc[common]
            bb = b.loc[common]
            f["rs_3m"] = float((s.iloc[-1] / s.iloc[-64]) / (bb.iloc[-1] / bb.iloc[-64]) - 1)
        else:
            f["rs_3m"] = float("nan")
    f.update(trend_vorlage(px))
    return f


def trend_vorlage(px: pd.DataFrame) -> dict:
    """Trend-Vorlage nach Mark Minervini (veröffentlichtes Verfahren, wie in vielen offenen Screenern, z. B.
    github.com/RyanJHamby/stock-screener): 7 Kursbedingungen hier, die 8. (RS-Rang ≥ 70) ergänzt radar() über das
    Universum. Short = gespiegelt („Stufe 4“). Nur Anzeige (13.12.2026) – geht in keine Punkte und keine Regel ein."""
    c = px["close"].astype(float).reset_index(drop=True)
    if len(c) < 222:
        return {"tv_long": None, "tv_short": None, "tv_long_teile": "", "tv_short_teile": ""}
    s50, s150, s200 = c.tail(50).mean(), c.tail(150).mean(), c.tail(200).mean()
    s200_vor = c.iloc[-221:-21].mean()             # 200-Tage-Linie vor einem Monat (21 Handelstage)
    w = px.tail(252)
    hi, lo, x = float(w["high"].max()), float(w["low"].min()), float(c.iloc[-1])
    lang = [("Kurs > 150T und 200T", x > s150 and x > s200), ("150T > 200T", s150 > s200), ("200T steigt (1 M)", s200 > s200_vor),
            ("50T > 150T und 200T", s50 > s150 and s50 > s200), ("Kurs > 50T", x > s50), ("≥ 30 % über 52-W-Tief", x >= lo * 1.3),
            ("≤ 25 % unter 52-W-Hoch", x >= hi * 0.75)]
    kurz = [("Kurs < 150T und 200T", x < s150 and x < s200), ("150T < 200T", s150 < s200), ("200T fällt (1 M)", s200 < s200_vor),
            ("50T < 150T und 200T", s50 < s150 and s50 < s200), ("Kurs < 50T", x < s50), ("≥ 30 % unter 52-W-Hoch", x <= hi * 0.7),
            ("≤ 25 % über 52-W-Tief", x <= lo * 1.25)]
    return {"tv_long": sum(ok for _, ok in lang), "tv_short": sum(ok for _, ok in kurz),
            "tv_long_teile": " · ".join(t for t, ok in lang if ok), "tv_short_teile": " · ".join(t for t, ok in kurz if ok)}


# ------------------------------------------------------------------ Basisrate
def base_rate(px: pd.DataFrame, stop_pct: float, target_pct: float, max_days: int, before=None,
              seed: int = 11, short: bool = False) -> dict:
    """Wahrscheinlichkeit „Ziel vor Stop/Zeitablauf“ aus der eigenen Kursgeschichte (nur Tage vor `before`).

    Empirisch: jeder historische Einstiegstag mit vollständigem Zeitfenster, gleiche Regeln wie die Auswertung
    (desk_eval.simulate). Bei < MIN_EMP Fällen zusätzlich/ersatzweise Simulation ohne Drift mit der realisierten Tages-
    volatilität (Bootstrap der eigenen Tagesrenditen, Hoch/Tief über die Tagesspanne angenähert)."""
    p = px.copy()
    p["date"] = pd.to_datetime(p["date"]).dt.date
    if before is not None:
        p = p[p["date"] < pd.Timestamp(before).date()]
    p = p.reset_index(drop=True)
    out = {"n_emp": 0, "p_emp": float("nan"), "p_sim": float("nan"), "p_basis": float("nan"), "methode": "keine Daten",
           "avg_net_emp": float("nan")}
    if len(p) < 30:
        return out
    hits, nets = [], []
    for i in range(0, len(p) - max_days):
        r = E.simulate(p, i, stop_pct, target_pct, max_days, short=short)
        if r is not None:
            hits.append(r[1].startswith("ziel"))
            nets.append(r[2] - E.COST * (E.SHORT_KOSTEN_FAKTOR if short else 1.0))
    out["n_emp"] = len(hits)
    if hits:
        out["p_emp"] = float(np.mean(hits))
        out["avg_net_emp"] = float(np.mean(nets))
    # Simulation (Bootstrap der Tagesrenditen, Drift entfernt; Intraday-Spanne über Hoch/Tief relativ zum Schluss)
    c = p["close"].to_numpy(float)
    lr = np.diff(np.log(c))
    lr = lr - lr.mean()
    hi = np.log(p["high"].to_numpy(float)[1:] / c[1:])
    lo = np.log(p["low"].to_numpy(float)[1:] / c[1:])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(lr), size=(N_SIM, max_days))
    path = np.cumsum(lr[idx], axis=1)
    if short:   # Short: Ziel unten, Stop oben – gespiegelt
        hit_up = (path + lo[idx]) <= np.log(1 - target_pct)
        hit_dn = (path + hi[idx]) >= np.log(1 + stop_pct)
    else:
        up, dn = np.log(1 + target_pct), np.log(1 - stop_pct)
        hit_up = (path + hi[idx]) >= up
        hit_dn = (path + lo[idx]) <= dn
    first_up = np.where(hit_up.any(1), hit_up.argmax(1), max_days + 1)
    first_dn = np.where(hit_dn.any(1), hit_dn.argmax(1), max_days + 1)
    out["p_sim"] = float(np.mean(first_up < first_dn))      # gleicher Tag → Stop (wie Auswertung)
    # Überlappende Fenster sind stark abhängig (80 Fälle aus 100 Tagen ≈ 4 unabhängige 20-Tage-Fenster) und tragen
    # den Trend des Ausschnitts in sich. Darum Gewicht der Empirie = n/MIN_EMP, Rest = driftfreie Simulation.
    # 06.12.2026 spät (mit 2 Jahren Yahoo-Kursen): auch viele überlappende Fenster stammen aus EINEM Marktabschnitt und
    # tragen dessen Trend (z. B. SAP 2025/26). Darum höchstens 50 % Empirie, mindestens 50 % driftfreie Simulation.
    w = EMP_MAX * min(1.0, out["n_emp"] / MIN_EMP)
    out["gewicht_emp"] = w
    out["p_basis"] = float(w * out["p_emp"] + (1 - w) * out["p_sim"]) if out["n_emp"] else out["p_sim"]
    out["methode"] = (f"{w:.0%} empirisch ({out['n_emp']} Fälle) + {1 - w:.0%} Simulation ohne Drift")
    return out


def suggest_levels(px: pd.DataFrame, atr_mult: float = 2.0, rr: float = 1.67, max_days: int = 20) -> dict:
    """Stop = 2 ATR (README: 1,5–2,5 ATR), Ziel = 1,67 × Stop (≥ 1,5 × Stop), 20 Tage – mit Basisrate und Break-even."""
    a = atr(px.reset_index(drop=True)).iloc[-1] / px["close"].iloc[-1]
    if not np.isfinite(a):
        return {}
    stop = float(np.clip(round(atr_mult * a, 3), 0.03, 0.15))
    tgt = float(round(stop * rr, 3))
    br = base_rate(px, stop, tgt, max_days)
    # Break-even-Trefferquote: p·Ziel − (1−p)·Stop − Kosten = 0 (Zeitausstiege vereinfacht ≈ 0)
    be = (stop + E.COST) / (tgt + stop)
    # Short-Seite (13.12.2026): gleiche Abstände gespiegelt, Kosten × SHORT_KOSTEN_FAKTOR
    bs = base_rate(px, stop, tgt, max_days, short=True)
    bes = (stop + E.COST * E.SHORT_KOSTEN_FAKTOR) / (tgt + stop)
    return {"stop_pct": stop, "target_pct": tgt, "max_days": max_days, "p_basis": br["p_basis"],
            "methode": br["methode"], "breakeven_p": float(be),
            "p_emp": br["p_emp"], "p_sim": br["p_sim"], "short_p_emp": bs["p_emp"],   # 18.12.2026: Teile der Basisrate für die App
            "short_p_basis": bs["p_basis"], "short_methode": bs["methode"], "short_breakeven_p": float(bes)}


# ------------------------------------------------------------------ Kalender/Watchlist
def earnings_dates(path: Path = ROOT / "desk" / "kalender.md") -> dict:
    out = {}
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(?:≈\s*)?(?:\w\w\s)?(\d{2})\.(\d{2})\.(\d{4})\s*\|[^|]*\|\s*([A-Z][A-Z0-9.\-]*)\s*\|", line)
        if m:
            out.setdefault(m.group(4), f"{m.group(3)}-{m.group(2)}-{m.group(1)}")
    return out


# ------------------------------------------------------------------ Insider
SAMMEL_MIN = 5   # 18.12.2026: ab so vielen Käufern mit gleichem Tag und Preis gilt ein Kauf als Programm (KONZEPT-Nachtrag 18.12. (1))

def insider_summary(path: Path = ROOT / "data" / "desk" / "insider" / "form4.csv", days: int = 90,
                    asof=None) -> pd.DataFrame:
    """Je Ticker: Open-Market-Käufe (Code P) und Verkäufe (S) der letzten `days` Tage, Cluster-Kennzeichen
    nach desk/research/insider.md (≥ 2 verschiedene Insider kaufen binnen 10 Tagen; oder CEO/CFO-Kauf)."""
    cols = ["ticker", "kaeufe", "kaeufer", "kauf_usd", "verkaeufe", "verkauf_usd", "cluster", "ceo_cfo_kauf", "letzter_kauf"]
    if not path.exists():
        return pd.DataFrame(columns=cols)
    d = pd.read_csv(path)
    asof = pd.Timestamp(asof) if asof is not None else pd.Timestamp.now().normalize()
    d["filed_d"] = pd.to_datetime(d["filed"])
    d = d[d["filed_d"] >= asof - pd.Timedelta(days=days)]
    rows = []
    for t, g in d.groupby("ticker"):
        buy = g[(g["code"] == "P") & (g["ad"] == "A")]
        # 18.12.2026: Sammelkäufe (≥ SAMMEL_MIN Insider am selben Tag zum selben Preis, z. B. TSMC-Mitarbeiterprogramm) sind kein Signal
        if len(buy) and "price" in buy:
            n_gl = buy.groupby(["trade_date", "price"])["insider"].transform("nunique")
            buy = buy[n_gl < SAMMEL_MIN]
        sell = g[g["code"] == "S"]
        cluster = False
        if len(buy):
            bd = buy.assign(td=pd.to_datetime(buy["trade_date"], errors="coerce")).dropna(subset=["td"])
            for _, r in bd.iterrows():
                w = bd[(bd["td"] >= r["td"]) & (bd["td"] <= r["td"] + pd.Timedelta(days=10))]
                if w["insider"].nunique() >= 2:
                    cluster = True
                    break
        role = buy["role"].fillna("").str.contains(r"CEO|Chief Executive|CFO|Chief Financial", case=False)
        rows.append({"ticker": t, "kaeufe": len(buy), "kaeufer": buy["insider"].nunique(),
                     "kauf_usd": float(buy["value_usd"].sum()), "verkaeufe": len(sell),
                     "verkauf_usd": float(sell["value_usd"].sum()), "cluster": cluster,
                     "ceo_cfo_kauf": bool(role.any()), "letzter_kauf": buy["filed"].max() if len(buy) else ""})
    res = pd.DataFrame(rows, columns=cols)
    k = path.parent / "kaeufer.csv"
    if k.exists() and len(res):
        kk = pd.read_csv(k)
        opp = kk.groupby("ticker")["einstufung"].apply(lambda x: (x == "opportunistisch").any())
        res["opportunistisch"] = res["ticker"].map(opp).fillna(True).astype(bool)
    elif len(res):
        res["opportunistisch"] = True
    return res


# ------------------------------------------------------------------ Makro-Regime
def macro_regime(base: Path = ROOT / "data" / "desk" / "macro", spy: pd.DataFrame | None = None) -> dict:
    """Quant-Ampel aus freien Makrodaten (FRED) + SPY-Trend. Jeder Punkt einzeln begründet; Ampel = Zählung.
    Anzeige für das Makro-Team, ersetzt nicht dessen Urteil (Journal-Ampel bleibt maßgeblich)."""
    pts = []

    def ago(series, days=30):   # Wert vor 30 Kalendertagen (gleich wie die App-Karten)
        x = series[series.index <= series.index[-1] - pd.Timedelta(days=days)]
        return float(x.iloc[-1]) if len(x) else float(series.iloc[0])

    def last(sid):
        s = SRC.load_macro(sid, base)
        return (s.dropna(), float(s.dropna().iloc[-1]), str(s.dropna().index[-1].date())) if s is not None and len(s.dropna()) else (None, None, None)

    s, v, d = last("VIXCLS")
    if v is not None:
        pts.append(("VIX", v, d, "grün" if v < 18 else "gelb" if v < 25 else "rot", f"VIX {v:.1f} (< 18 ruhig, ≥ 25 Stress)"))
    s, v, d = last("BAMLH0A0HYM2")
    if v is not None:
        chg = v - ago(s)
        pts.append(("HY-Aufschlag", v, d, "grün" if v < 3.5 and chg < 0.3 else "gelb" if v < 5 and chg < 0.75 else "rot",
                    f"HY-Aufschlag {v:.2f} %, 1 Monat {chg:+.2f} Pp."))
    s, v, d = last("T10Y2Y")
    if v is not None:
        pts.append(("Zinskurve", v, d, "grün" if v > 0.25 else "gelb" if v > -0.25 else "rot", f"10J–2J {v:+.2f} Pp."))
    s, v, d = last("DGS10")
    if v is not None:
        chg = v - ago(s)
        pts.append(("10J-Rendite", v, d, "grün" if chg < 0.15 else "gelb" if chg < 0.4 else "rot",
                    f"10J {v:.2f} %, 1 Monat {chg:+.2f} Pp. (schneller Anstieg belastet Aktien)"))
    s, v, d = last("DTWEXBGS")
    if v is not None and len(s) > 22:
        chg = v / ago(s) - 1
        pts.append(("US-Dollar", v, d, "grün" if chg < 0.01 else "gelb" if chg < 0.03 else "rot", f"Dollar 1 Monat {chg:+.1%}"))
    if spy is not None and len(spy) >= 200:
        c = spy["close"].astype(float)
        s50, s200 = c.tail(50).mean(), c.tail(200).mean()
        col = "grün" if c.iloc[-1] > s200 and s50 > s200 else "gelb" if c.iloc[-1] > s200 or s50 > s200 else "rot"
        pts.append(("SPY-Trend", float(c.iloc[-1]), str(spy["date"].iloc[-1]), col,
                    f"SPY {c.iloc[-1]:.2f} vs. 50T {s50:.2f} / 200T {s200:.2f}"))
    n = {k: sum(1 for p in pts if p[3] == k) for k in ("grün", "gelb", "rot")}
    amp = "–" if not pts else "rot" if n["rot"] >= 2 else "grün" if n["grün"] >= len(pts) - 1 and n["rot"] == 0 else "gelb"
    return {"ampel": amp, "zaehlung": n,
            "punkte": [{"name": a, "wert": b, "datum": c, "farbe": e, "text": f} for a, b, c, e, f in pts]}


def macro_series(base: Path = ROOT / "data" / "desk" / "macro", days: int = 400) -> dict:
    out = {}
    for sid, (name, unit, grp) in SRC.FRED.items():
        s = SRC.load_macro(sid, base)
        if s is None or not len(s):
            continue
        s = s[s.index >= s.index.max() - pd.Timedelta(days=days)]
        out[sid] = {"name": name, "einheit": unit, "gruppe": grp,
                    "punkte": [[str(i.date()), round(float(v), 4)] for i, v in s.items()]}
    return out


# ------------------------------------------------------------------ Radar
def radar(prices: Path = PRICES, universe: Path = ROOT / "desk" / "universe.csv") -> pd.DataFrame:
    """Rangliste aller Werte mit Kursen. Punkte (je 0–1, nur vorhandene zählen): relative Stärke 3M, Nähe zum Hoch,
    Trend (über 50T/200T), Insider-Kauf/Cluster. Sperren: Zahlen in den nächsten 20 Handelstagen, Benchmark, zu wenig Daten."""
    uni = pd.read_csv(universe).set_index("ticker")
    spy = E.load_prices(prices / "SPY.csv")
    bench = {m: E.load_prices(prices / f"{v.bench}.csv") for m, v in E.MARKETS.items() if v.bench}   # Maßstab je Markt
    ins = insider_summary().set_index("ticker")
    earn = earnings_dates()
    est = next_earnings_estimate()
    from tools import desk_termine as TM          # Alpha-Vantage-Kalender (seit 07.12.2026, vor der Schätzung)
    nas = TM.upcoming()
    zweifel = termin_zweifel()      # 17.12.2026: Quellen widersprechen → gesperrt bis bestätigt
    today = pd.Timestamp.now().normalize()
    rows = []
    for p in sorted(prices.glob("*.csv")):
        t = p.stem
        if t not in uni.index or uni.loc[t, "status"] != "aktiv":
            continue
        px = E.load_prices(p)
        if px is None or len(px) < MIN_HIST:   # Nachtrag 19.12.2026 (1): Börsengänge ab 20 Handelstagen
            continue
        mk = uni.loc[t, "markt"]
        f = features(px, bench.get(mk) if bench.get(mk) is not None else spy)   # RS gegen den Maßstab der eigenen Börse
        sc, parts = [], []
        if np.isfinite(f.get("rs_3m", np.nan)):
            sc.append(float(np.clip(0.5 + f["rs_3m"] / 0.4, 0, 1)))
            parts.append(f"RS 3M {f['rs_3m']:+.0%}")
        sc.append(float(np.clip(1 + f["abst_hoch"] / 0.3, 0, 1)))
        parts.append(f"{f['abst_hoch']:+.0%} vom Hoch ({f['hoch_fenster_tage']} T)")
        tr = [x for x in (f["ueber_sma50"], f["ueber_sma200"]) if x is not None]
        if tr:
            sc.append(float(np.mean(tr)))
            parts.append("Trend " + "/".join(("über" if x else "unter") + l for x, l in
                                             zip((f["ueber_sma50"], f["ueber_sma200"]), (" 50T", " 200T")) if x is not None))
        ib = ins.loc[t] if t in ins.index else None
        if ib is not None and ib["kaeufe"] > 0:
            opp = ib.get("opportunistisch", True)
            sc.append((1.0 if ib["cluster"] or ib["ceo_cfo_kauf"] else 0.6) * (1.0 if opp else 0.5))
            parts.append(f"Insider-Käufe {int(ib['kaeufe'])} ({ib['kauf_usd']/1e3:,.0f} Tsd. $)" + (" – Cluster" if ib["cluster"] else "") + ("" if opp else " – Routine-Käufer"))
        score = float(np.mean(sc))
        # Short-Punkte (13.12.2026): Spiegel der Long-Merkmale – schwache relative Stärke, nahe am 52-W-Tief, Trend unter
        # 50T/200T. Insider-Verkäufe zählen nicht (meist Steuern/Diversifikation, kein Signal).
        ss, sp_ = [], []
        if np.isfinite(f.get("rs_3m", np.nan)):
            ss.append(float(np.clip(0.5 - f["rs_3m"] / 0.4, 0, 1)))
            sp_.append(f"RS 3M {f['rs_3m']:+.0%}")
        if np.isfinite(f.get("abst_tief", np.nan)):
            ss.append(float(np.clip(1 - f["abst_tief"] / 0.3, 0, 1)))
            sp_.append(f"{f['abst_tief']:+.0%} über dem Tief")
        if tr:
            ss.append(float(1 - np.mean(tr)))
            sp_.append("Trend " + "/".join(("über" if x else "unter") + l for x, l in
                                           zip((f["ueber_sma50"], f["ueber_sma200"]), (" 50T", " 200T")) if x is not None))
        score_short = float(np.mean(ss)) if ss else float("nan")
        sperre = ""
        ed = earn.get(t)
        if ed and today <= pd.Timestamp(ed) <= today + pd.offsets.BDay(20):
            sperre = f"Zahlen {ed}"
        elif t in zweifel and not (ed and pd.Timestamp(ed) >= today):
            sperre = f"Zahlentermin zweifelhaft ({zweifel[t]}) – erst bestätigen"
        elif not ed and nas.get(t) and pd.Timestamp(nas[t]["datum"]) <= today + pd.offsets.BDay(20):
            sperre = f"Zahlen {nas[t]['datum']} ({nas[t]['zeit']}, {str(nas[t].get('quelle') or 'Kalender').split(',')[0]})"   # Quelle statt fest „Alpha Vantage“ (17.12.2026)
        elif not ed and not nas.get(t) and est.get(t) and today - pd.Timedelta(days=7) <= pd.Timestamp(est[t]) <= today + pd.offsets.BDay(21):
            sperre = f"Zahlen ≈ {est[t]} (geschätzt aus SEC 8-K)"
        elif mk not in ("US", "KRYPTO-ETP") and not (ed and pd.Timestamp(ed) >= today) \
                and not (nas.get(t) and pd.Timestamp(nas[t]["datum"]) >= today):   # Krypto-ETP ohne Zahlen (12.12.2026); ADR-Termin zählt seit 17.12.2026
            sperre = "Zahlentermin unbekannt (keine SEC-Meldungen) – erst im Kalender eintragen"   # seit 06.12.2026 spät
        lv = suggest_levels(px)
        rows.append({"ticker": t, "name": uni.loc[t, "name"], "sektor": uni.loc[t, "sector"], "markt": uni.loc[t, "markt"],
                     "score": round(score, 3), "begruendung": " · ".join(parts), "sperre": sperre, **f,
                     "score_short": round(score_short, 3) if np.isfinite(score_short) else None, "begruendung_short": " · ".join(sp_),
                     **{f"vorschlag_{k}": v for k, v in lv.items()}})
    r = pd.DataFrame(rows)
    if not len(r):
        return r
    # Trend-Vorlage, 8. Bedingung: RS-Rang im Universum (Perzentil der RS 3M) ≥ 70 bzw. für Short ≤ 30
    if "rs_3m" in r and "tv_long" in r:
        rk = r["rs_3m"].rank(pct=True) * 100
        r["rs_rang"] = rk.round(0)
        hl, hs = r["tv_long"].notna(), r["tv_short"].notna()
        r.loc[hl, "tv_long"] = r.loc[hl, "tv_long"] + (rk[hl] >= 70).astype(int)
        r.loc[hs, "tv_short"] = r.loc[hs, "tv_short"] + (rk[hs] <= 30).astype(int)
    # Branchenstärke (Research-Checkliste: zweites Muster): Median-RS 3M des Sektors, nur wenn ≥ 2 Werte mit Kursen
    if "rs_3m" in r:
        g = r.groupby("sektor")["rs_3m"]
        r["sektor_rs"] = g.transform("median").where(g.transform("count") >= 2)
        has = r["sektor_rs"].notna()
        if has.any():
            sp = np.clip(0.5 + r.loc[has, "sektor_rs"] / 0.4, 0, 1)
            n = r.loc[has, "begruendung"].str.count("·") + 1
            r.loc[has, "score"] = ((r.loc[has, "score"] * n + sp) / (n + 1)).round(3)
            r.loc[has, "begruendung"] += " · Sektor RS " + r.loc[has, "sektor_rs"].map(lambda x: f"{x:+.0%}")
            if "score_short" in r:   # Short: schwacher Sektor zählt als zusätzlicher Punkt
                hs = has & r["score_short"].notna()
                ns = r.loc[hs, "begruendung_short"].str.count("·") + 1
                r.loc[hs, "score_short"] = ((r.loc[hs, "score_short"] * ns + (1 - sp[hs[has]])) / (ns + 1)).round(3)
                r.loc[hs, "begruendung_short"] += " · Sektor RS " + r.loc[hs, "sektor_rs"].map(lambda x: f"{x:+.0%}")
    return r.sort_values("score", ascending=False).reset_index(drop=True)


# ------------------------------------------------------------------ Radar-Protokoll (Vorwärtstest des Radars)
RADAR_LOG = ROOT / "desk" / "radar_log.csv"
RADAR_N, RADAR_MIN_SCORE, RADAR_MIN_DAYS = 5, 0.6, 60


def radar_snapshot(path: Path = RADAR_LOG, prices: Path = PRICES, now=None, n: int = RADAR_N) -> list[str]:
    """Hängt die besten freien Radar-Werte des Tages an desk/radar_log.csv an (gleiches Schema wie signals.csv,
    Kategorie „other“, ID R-JJJJMMTT-k, Stop/Ziel/20 Tage = Radar-Vorschlag). Nur anhängen; höchstens ein Lauf je Tag;
    ein Ticker nicht doppelt, solange er im Protokoll noch offen sein kann. Misst, ob das Radar allein Wert hat –
    getrennt von den Desk-Ideen, zählt nicht für die Annahme-Regel."""
    now = pd.Timestamp(now) if now is not None else pd.Timestamp.now(tz="UTC")
    now = now.tz_localize("UTC") if now.tzinfo is None else now.tz_convert("UTC")
    day = now.tz_convert("Europe/Berlin").strftime("%Y%m%d")
    old = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["id"])
    if old["id"].astype(str).str.startswith(f"R-{day}-").any():
        return []
    alive = set()
    if len(old):
        t = pd.to_datetime(old["published_utc"], utc=True)
        alive = set(old.loc[t + pd.to_timedelta(old["max_days"] * 1.45, unit="D") > now, "ticker"])
    r = radar(prices)
    if not len(r):
        return []
    r = r[(r["sperre"] == "") & (r["score"] >= RADAR_MIN_SCORE) & (r["tage"] >= RADAR_MIN_DAYS)
          & (~r["ticker"].isin(alive)) & r["vorschlag_stop_pct"].notna()].head(n)
    rows = []
    for k, (_, x) in enumerate(r.iterrows(), 1):
        stop = float(x["vorschlag_stop_pct"])
        rows.append({"id": f"R-{day}-{k}", "published_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "ticker": x["ticker"],
                     "name": x["name"], "direction": "long", "stop_pct": round(stop, 3),
                     "target_pct": round(float(x["vorschlag_target_pct"]), 3), "max_days": 20, "conviction": 1,
                     "category": "other",
                     "thesis": f"Radar Punkte {x['score']:.3f}; Basisrate {x['vorschlag_p_basis']:.3f}; {x['begruendung']}",
                     "sources": "tools/desk_quant.radar (Kurse Alpha Vantage, SEC Form 4)"})
    if rows:
        new = pd.DataFrame(rows)
        if path.exists() and path.stat().st_size:
            with path.open("a", encoding="utf-8", newline="") as f:
                new.to_csv(f, header=False, index=False)
        else:
            new.to_csv(path, index=False)
    return [x["id"] for x in rows]


# ------------------------------------------------------------------ Prognose-Labor
def forecast_lab(signals: Path = ROOT / "desk" / "signals.csv", forecasts: Path = ROOT / "desk" / "forecasts.csv",
                 prices: Path = PRICES, universe: Path = ROOT / "desk" / "universe.csv") -> pd.DataFrame:
    """Je Idee: Analysten-Prognose p_target gegen die Basisrate (nur Kurse vor dem Einstieg) und – wenn abgeschlossen –
    Brier-Beitrag beider. Zeigt, ob die Analyse über das hinausgeht, was die Volatilität der Aktie ohnehin hergibt."""
    sig = pd.read_csv(signals)
    fc = pd.read_csv(forecasts) if forecasts.exists() else pd.DataFrame(columns=["id", "p_target"])
    res, _ = E.run(signals, prices, universe=universe)
    res = res.set_index("id") if len(res) else res
    mk = E.market_map(universe)
    rows = []
    for _, s in sig.iterrows():
        px = E.load_prices(prices / f"{s['ticker']}.csv")
        markt = mk.get(s["ticker"], "US")
        markt = markt if markt in E.MARKETS else "US"
        d0 = E.entry_day(s["published_utc"], markt)
        br = base_rate(px, float(s["stop_pct"]), float(s["target_pct"]), int(s["max_days"]), before=d0) if px is not None else {}
        p = fc.loc[fc["id"] == s["id"], "p_target"]
        pa = float(p.iloc[0]) if len(p) else float("nan")
        row = {"id": s["id"], "ticker": s["ticker"], "p_analyst": pa, "p_basis": br.get("p_basis", float("nan")),
               "methode": br.get("methode", "keine Kurse"), "be_p": (float(s["stop_pct"]) + E.COST) /
               (float(s["stop_pct"]) + float(s["target_pct"])), "status": "", "ziel": None,
               "brier_analyst": float("nan"), "brier_basis": float("nan")}
        if len(res) and s["id"] in res.index:
            x = res.loc[s["id"]]
            row["status"] = x["status"]
            if x["status"] == "closed":
                y = 1.0 if str(x["reason"]).startswith("ziel") else 0.0
                row["ziel"] = y
                row["brier_analyst"] = (pa - y) ** 2 if np.isfinite(pa) else float("nan")
                row["brier_basis"] = (row["p_basis"] - y) ** 2 if np.isfinite(row["p_basis"]) else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ Earnings-Reaktion (SEC 8-K Item 2.02)
def reaction_day(accepted_utc: str, dates: list) -> int | None:
    """Index des ersten Handelstags, an dem der Markt auf die Meldung reagieren konnte: vor 09:30 New York → derselbe
    Tag, sonst der nächste Handelstag (während der Sitzung gemeldet: konservativ der nächste Tag)."""
    t = pd.Timestamp(accepted_utc).tz_convert("America/New_York")
    d = t.date() if t.hour * 60 + t.minute < 9 * 60 + 30 else (t + pd.Timedelta(days=1)).date()
    i = int(np.searchsorted(np.array(dates), d))
    return i if i < len(dates) else None


def earnings_reactions(path: Path = ROOT / "data" / "desk" / "earnings_8k.csv", prices: Path = PRICES) -> pd.DataFrame:
    """Je Ergebnis-Meldung mit Kursen: Lücke (Eröffnung vs. Vortagsschluss), Tag-0 (Schluss vs. Vortagsschluss),
    Volumen-Faktor (Tag 0 / Ø 20 Tage davor), Drift Tag 1–5 und 1–20 (ab Schluss Tag 0) und Überrendite gegen SPY.
    Messung, kein Signal; Grundlage für die eigene PEAD-Prüfung bei Großwerten (desk/research/pead.md)."""
    cols = ["ticker", "meldung_utc", "reaktionstag", "luecke", "tag0", "vol_faktor", "drift_5", "drift_20", "spy_5",
            "ueber_5", "url"]
    if not path.exists():
        return pd.DataFrame(columns=cols)
    ev = pd.read_csv(path)
    ev = ev[ev["form"] == "8-K"]
    spy = E.load_prices(prices / "SPY.csv")
    sidx = spy.set_index("date")["close"] if spy is not None else None
    rows = []
    for tk, g in ev.groupby("ticker"):
        px = E.load_prices(prices / f"{tk}.csv")
        if px is None or len(px) < 25:
            continue
        dates = px["date"].tolist()
        c, o = px["close"].to_numpy(float), px["open"].to_numpy(float)
        v = px["volume"].to_numpy(float) if "volume" in px else None
        for _, e in g.iterrows():
            i = reaction_day(e["accepted_utc"], dates)
            if i is None or i < 21 or pd.Timestamp(e["accepted_utc"]).date() < dates[0]:
                continue
            r = {"ticker": tk, "meldung_utc": e["accepted_utc"], "reaktionstag": str(dates[i]),
                 "luecke": o[i] / c[i - 1] - 1, "tag0": c[i] / c[i - 1] - 1,
                 "vol_faktor": float(v[i] / np.nanmean(v[i - 20:i])) if v is not None and np.isfinite(v[i - 20:i + 1]).all() else np.nan,
                 "drift_5": c[i + 5] / c[i] - 1 if i + 5 < len(c) else np.nan,
                 "drift_20": c[i + 20] / c[i] - 1 if i + 20 < len(c) else np.nan, "spy_5": np.nan, "url": e["url"]}
            if sidx is not None and i + 5 < len(c):
                try:
                    r["spy_5"] = sidx.loc[dates[i + 5]] / sidx.loc[dates[i]] - 1
                except KeyError:
                    pass
            r["ueber_5"] = r["drift_5"] - r["spy_5"]
            rows.append(r)
    return pd.DataFrame(rows, columns=cols).sort_values("reaktionstag", ascending=False) if rows else pd.DataFrame(columns=cols)


def termin_zweifel(path=None) -> dict:
    """desk/termin_zweifel.csv: Werte, bei denen sich Terminquellen widersprechen (17.12.2026). Sperre, bis ein bestätigter
    Termin in desk/kalender.md steht."""
    p = path or (ROOT / "desk" / "termin_zweifel.csv")
    if not Path(p).exists():
        return {}
    d = pd.read_csv(p)
    return dict(zip(d["ticker"], d["grund"].astype(str)))


def next_earnings(today=None) -> dict:
    """Nächster Zahlentermin je Ticker mit Herkunft: desk/kalender.md (bestätigt) > Alpha-Vantage-Kalender > Schätzung aus 8-K.
    {ticker: {"datum": "JJJJ-MM-TT", "quelle": "Desk-Kalender (bestätigt)"|"Alpha-Vantage-Kalender"|"geschätzt (SEC 8-K)", "zeit": …}} (07.12.2026)."""
    from tools import desk_termine as TM
    td = (pd.Timestamp(today) if today is not None else pd.Timestamp.now()).normalize()
    out = {t: {"datum": d, "quelle": "geschätzt (SEC 8-K)", "zeit": ""} for t, d in next_earnings_estimate(today=today).items()}
    up = TM.upcoming(today=today)
    for t, v in up.items():
        q = str(v.get("quelle") or "Alpha Vantage")
        name = "Finnhub über ADR (sekundär)" if q.startswith("Finnhub (ADR") else "Finnhub-Kalender" if q.startswith("Finnhub") else "Nasdaq-Kalender" if q.startswith("Nasdaq") else "Alpha-Vantage-Kalender"
        out[t] = {"datum": v["datum"], "quelle": name, "zeit": v["zeit"], "eps_konsens": v["eps_konsens"],
                  "konsens_quelle": q}   # seit 12.12.2026: Herkunft genau (Finnhub inkl. Umsatz-Konsens)
    for t, d in earnings_dates().items():
        if pd.Timestamp(d) >= td:
            k = up.get(t) or {}
            same = k.get("datum") == d
            out[t] = {"datum": d, "quelle": "Desk-Kalender (bestätigt)", "zeit": "",   # Uhrzeit steht im Kalender (Anbieter lag bei JPM falsch)
                      **({"eps_konsens": k.get("eps_konsens"), "konsens_quelle": k.get("quelle")} if k.get("eps_konsens") is not None else {}),
                      **({} if same or not k else {"abweichung": f"{str(k.get('quelle') or 'Kalender').split(',')[0]}: {k.get('datum')}"})}
    # Abgleich zweier Quellen (19.12.2026): Anbieter-/Desk-Termin gegen die eigene Schätzung aus SEC-8-K-Abständen.
    # ≤ 3 Tage Abstand = übereinstimmend; mehr = abweichend (Termin vor einer Idee beim Unternehmen prüfen).
    est = next_earnings_estimate(today=today)
    for t, v in out.items():
        e = est.get(t)
        if not e or str(v.get("quelle", "")).startswith("geschätzt"):
            continue
        dd = (pd.Timestamp(v["datum"]) - pd.Timestamp(e)).days
        if abs(dd) > 45:      # anderes Quartal – kein sinnvoller Vergleich
            continue
        v.update({"schaetzung_sec": e, "abstand_tage": int(dd), "abgleich": "übereinstimmend" if abs(dd) <= 3 else "abweichend"})
    return out


def next_earnings_estimate(path: Path = ROOT / "data" / "desk" / "earnings_8k.csv", today=None) -> dict:
    """Geschätzter nächster Ergebnistermin = letzte 8-K-2.02-Meldung + Abstand der beiden letzten Meldungen
    (Fallback 91 Tage). Nur ein Hinweis (Status „geschätzt“) – vor einer Idee beim Unternehmen bestätigen."""
    if not path.exists():
        return {}
    ev = pd.read_csv(path)
    ev = ev[ev["form"].isin(["8-K", "6-K"])].copy()   # 6-K seit 08.12.2026: SAP/FME/Qiagen (Europa über SEC)
    rd = ev.get("items", pd.Series("", index=ev.index)).astype(str).str.extract(r"veröffentlicht (\d{4}-\d{2}-\d{2})")[0]
    ev["accepted_utc"] = rd.where(rd.notna(), ev["accepted_utc"])          # echtes Veröffentlichungsdatum, wenn bekannt
    today = pd.Timestamp(today) if today is not None else pd.Timestamp.now()
    out = {}
    for tk, g in ev.groupby("ticker"):
        t = pd.to_datetime(g["accepted_utc"], utc=True, format="mixed").dt.tz_localize(None).sort_values().reset_index(drop=True)
        last = t.iloc[-1]
        # 1. Wahl: Termin desselben Quartals im Vorjahr + 52 Wochen (Q4-Berichte kommen später als der Quartalsabstand)
        prev = t[(t > last - pd.Timedelta(days=365) + pd.Timedelta(days=45)) & (t < last - pd.Timedelta(days=365) + pd.Timedelta(days=140))]
        if len(prev):
            nxt = prev.iloc[-1] + pd.Timedelta(days=364)   # letzte im Fenster (z. B. TSLA meldet Auslieferungen vorab per 2.02)
        else:
            gaps = t.diff().dt.days.dropna()
            gaps = gaps[gaps.between(60, 120)].tail(4)
            nxt = last + pd.Timedelta(days=int(gaps.median()) if len(gaps) else 91)
        while nxt < today - pd.Timedelta(days=7):
            nxt += pd.Timedelta(days=91)
        out[tk] = nxt.strftime("%Y-%m-%d")
    return out


# ------------------------------------------------------------------ Kalibrierung
def calibration(lab: pd.DataFrame, bins=(0, .2, .3, .4, .5, .6, 1.0)) -> pd.DataFrame:
    """Prognose-Bänder gegen tatsächliche Zielquote, getrennt für Analysten (p_analyst) und Basisrate (p_basis).
    Nur abgeschlossene Fälle (Spalte ziel 0/1)."""
    cl = lab[lab["ziel"].notna()] if len(lab) and "ziel" in lab else pd.DataFrame()
    rows = []
    for col, who in (("p_analyst", "Analysten"), ("p_basis", "Basisrate")):
        if not len(cl) or col not in cl:
            continue
        x = cl[cl[col].notna()]
        b = pd.cut(x[col], list(bins), include_lowest=True)
        for k, g in x.groupby(b, observed=True):
            rows.append({"quelle": who, "band": f"{k.left:.0%}–{k.right:.0%}", "n": len(g),
                         "prognose": float(g[col].mean()), "trefferquote": float(g["ziel"].astype(float).mean())})
    return pd.DataFrame(rows, columns=["quelle", "band", "n", "prognose", "trefferquote"])


def fundamentals(path: Path = ROOT / "data" / "desk" / "fundamentals.csv") -> pd.DataFrame:
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def report() -> str:
    spy = E.load_prices(PRICES / "SPY.csv")
    mr = macro_regime(spy=spy)
    L = ["# Quant-Werkbank (Information für das Team – keine Ideen, keine Regeländerung)", "",
         f"Stand: {pd.Timestamp.now(tz='Europe/Berlin'):%d.%m.%Y %H:%M}", "",
         f"## Makro-Regime (FRED + SPY): **{mr['ampel']}**", ""]
    L += [f"- {p['farbe']}: {p['text']} (Stand {p['datum']})" for p in mr["punkte"]]
    r = radar()
    L += ["", "## Kandidaten-Radar (Quant-Vorauswahl für die Analysten)", ""]
    if len(r):
        cols = ["ticker", "score", "sperre", "begruendung", "vorschlag_stop_pct", "vorschlag_target_pct", "vorschlag_p_basis",
                "vorschlag_breakeven_p", "tage"]
        L += [r[[c for c in cols if c in r]].to_markdown(index=False, floatfmt=".3f")]
    fl = forecast_lab()
    L += ["", "## Prognose-Labor (Analyst vs. Basisrate)", "", fl.to_markdown(index=False, floatfmt=".3f") if len(fl) else "–"]
    ins = insider_summary()
    if len(ins):
        L += ["", "## Insider (SEC Form 4, 90 Tage; Käufe = Code P)", "",
              ins.sort_values(["cluster", "kauf_usd"], ascending=False).to_markdown(index=False, floatfmt=",.0f")]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    txt = report()
    print(txt)
    if a.out:
        Path(a.out).write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
