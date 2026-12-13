"""Backtest-Labor Analyst-Desk – Regeln laut docs/desk/PREREG_2026-12-07_backtests.md (vor dem ersten Lauf festgelegt).

    python -m tools.desk_backtest --fetch        # 10 Jahre Tageskerzen aus Yahoo nach data/desk/history/ (nur neue Tage)
    python -m tools.desk_backtest                # alle registrierten Strategien testen → docs/desk/backtests.md + JSON

Ideen aus dem Bot-Repo smc-gamma-bot (backtest/strategies/mean_reversion.py K4, regime_hmm.py K61, turn_of_month.py K21,
metrics.py, validate.py): IS/OOS getrennt, Placebo mit zufälligen Einstiegstagen, Kosten 1,5×, Varianten-Zähler.
Ergebnis ist eine Basisrate für die Ideenarbeit – nie ein Handelssignal und keine Änderung der Annahme-Regel.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HIST = ROOT / "data" / "desk" / "history"
UNI = ROOT / "desk" / "universe.csv"
VARIANTS = ROOT / "desk" / "backtest_varianten.csv"
OUT_MD = ROOT / "docs" / "desk" / "backtests.md"
OUT_JSON = ROOT / "data" / "desk" / "backtests.json"
PREREG = "docs/desk/PREREG_2026-12-07_backtests.md"

OOS_START = pd.Timestamp("2022-01-01")
BENCH = {"US": "SPY", "US-ETF": "SPY", "XETRA": "EXS1.DE", "EU": "EXW1.DE", "EUROPA": "EXSA.DE", "ETF": "EXS1.DE"}
TOM_ETFS = ["SPY", "QQQ", "IWM", "EXS1.DE", "EXW1.DE", "SXR8.DE", "EUNL.DE"]
N_PLACEBO, SEED = 200, 7

# Kosten je Seite (Anteil). PREREG: Gebühr 0,99 € auf 1.000 € + halber Spread nach Liquidität + Slippage.
FEE_SIDE = 0.99 / 1000
SLIP_SIDE = 0.0005


def half_spread(turnover: float) -> float:
    if turnover >= 5e8:
        return 0.0005
    if turnover >= 5e7:
        return 0.0010
    return 0.0020


def cost_round(turnover: float, mult: float = 1.0) -> float:
    """Kosten je Runde (Kauf + Verkauf) als Anteil der Position."""
    return 2 * (FEE_SIDE + half_spread(turnover) + SLIP_SIDE) * mult


# ---------------------------------------------------------------- Indikatoren (kausal, nur Daten bis t)
def wilder_rsi(close: np.ndarray, n: int = 2) -> np.ndarray:
    """RSI nach Wilder (wie Bot K4). Erste n Werte NaN."""
    c = np.asarray(close, float)
    out = np.full(len(c), np.nan)
    if len(c) <= n:
        return out
    d = np.diff(c)
    up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    au, ad = up[:n].mean(), dn[:n].mean()
    for i in range(n, len(c)):
        if i > n:
            au = (au * (n - 1) + up[i - 1]) / n
            ad = (ad * (n - 1) + dn[i - 1]) / n
        out[i] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return out


def hmm_fit(x, iters: int = 60):
    """2-Zustands-Gauß-HMM, Baum-Welch skaliert – übernommen aus smc-gamma-bot backtest/regime_hmm.py (K61)."""
    x = np.asarray(x, float)
    mu = np.array([x.mean(), x.mean()])
    sd = np.array([x.std() * 0.7, x.std() * 1.5])
    A = np.array([[0.98, 0.02], [0.05, 0.95]])
    pi = np.array([0.5, 0.5])
    n = len(x)
    for _ in range(iters):
        B = np.exp(-0.5 * ((x[:, None] - mu) / sd) ** 2) / (sd * np.sqrt(2 * np.pi)) + 1e-300
        al = np.zeros((n, 2)); cs = np.zeros(n)
        al[0] = pi * B[0]; cs[0] = al[0].sum(); al[0] /= cs[0]
        for t in range(1, n):
            al[t] = (al[t - 1] @ A) * B[t]; cs[t] = al[t].sum(); al[t] /= cs[t]
        be = np.ones((n, 2))
        for t in range(n - 2, -1, -1):
            be[t] = (A @ (B[t + 1] * be[t + 1])) / cs[t + 1]
        g = al * be; g /= g.sum(1, keepdims=True)
        xi = np.zeros((2, 2))
        for t in range(n - 1):
            m_ = (al[t][:, None] * A) * (B[t + 1] * be[t + 1])[None, :] / cs[t + 1]
            xi += m_ / m_.sum()
        pi = g[0]; A = xi / xi.sum(1, keepdims=True)
        mu = (g * x[:, None]).sum(0) / g.sum(0)
        sd = np.sqrt((g * (x[:, None] - mu) ** 2).sum(0) / g.sum(0)) + 1e-9
    return pi, A, mu, sd


def hmm_filter_prob(x, pi, A, mu, sd):
    """Vorwärts-Filterung P(Zustand | Daten bis t) – kausal (Bot K61)."""
    B = np.exp(-0.5 * ((np.asarray(x)[:, None] - mu) / sd) ** 2) / (sd * np.sqrt(2 * np.pi)) + 1e-300
    al = np.zeros((len(x), 2))
    p = pi
    for t in range(len(x)):
        a_ = (p @ A if t else p) * B[t]
        al[t] = a_ / a_.sum()
        p = al[t]
    return al


def high_vol_prob(close: pd.Series, min_train: int = 500) -> pd.Series:
    """P(Hoch-Varianz) je Tag; Parameter je Kalenderjahr nur aus Daten bis Vorjahresende (walk-forward, Bot K61)."""
    c = close.to_numpy(float)
    r = np.r_[0.0, np.diff(np.log(c))]
    idx = close.index
    out = np.full(len(c), np.nan)
    for Y in sorted(set(idx.year)):
        tr = np.flatnonzero(idx.year < Y)
        te = np.flatnonzero(idx.year == Y)
        if len(tr) < min_train or not len(te):
            continue
        pi, A, mu, sd = hmm_fit(r[tr[-2500:]])
        hi = int(np.argmax(sd))
        al = hmm_filter_prob(r[: te[-1] + 1][-(len(te) + 2500):], pi, A, mu, sd)
        out[te] = al[-len(te):, hi]
    return pd.Series(out, index=idx)


# ---------------------------------------------------------------- Daten
def load(t: str, base: Path = HIST) -> pd.DataFrame | None:
    p = base / f"{t}.csv.gz"
    if not p.exists():
        return None
    d = pd.read_csv(p, parse_dates=["date"]).set_index("date").sort_index()
    return d[(d["close"] > 0) & (d["open"] > 0)]


def fetch_history(tickers: list[str] | None = None, rng: str = "10y", base: Path = HIST, pause: float = 0.4) -> dict:
    """Yahoo-Tageskerzen (wie desk_sources.fetch_prices); bestehende Tage werden nie überschrieben, nur neue angehängt."""
    import requests
    from tools import desk_sources as SRC
    base.mkdir(parents=True, exist_ok=True)
    uni = pd.read_csv(UNI)
    tickers = tickers or uni[uni["markt"].isin(["US", "US-ETF", "XETRA", "EU", "ETF"])]["ticker"].tolist()
    stat = {}
    for t in tickers:
        try:
            r = requests.get(SRC.YAHOO.format(sym=t, rng=rng), headers=SRC.UA, timeout=30)
            if r.status_code != 200:
                stat[t] = f"HTTP {r.status_code}"
                continue
            new = SRC.parse_yahoo(r.json())
            p = base / f"{t}.csv.gz"
            if p.exists():
                old = pd.read_csv(p)
                new = pd.concat([old, new[~new["date"].isin(old["date"].astype(str))]])
            new.sort_values("date").to_csv(p, index=False, compression={"method": "gzip", "mtime": 0})
            stat[t] = len(new)
        except Exception as e:  # Netzfehler je Wert melden, Lauf nicht abbrechen
            stat[t] = f"fehler {str(e)[:40]}"
        time.sleep(pause)
    return stat


def data_hash(tickers: list[str], base: Path = HIST) -> str:
    h = hashlib.sha256()
    for t in sorted(tickers):
        p = base / f"{t}.csv.gz"
        if p.exists():
            h.update(t.encode()); h.update(pd.read_csv(p).to_csv(index=False).encode())
    return h.hexdigest()[:12]


# ---------------------------------------------------------------- Trades
@dataclass
class Trade:
    ticker: str
    entry_date: pd.Timestamp
    exit_date: pd.Timestamp
    entry: float
    exit: float
    days: int
    turnover: float

    @property
    def gross(self) -> float:
        return self.exit / self.entry - 1


def _turnover(px: pd.DataFrame, i: int) -> float:
    w = px.iloc[max(0, i - 60):i]
    return float((w["close"] * w["volume"]).median()) if len(w) else 0.0


def trades_from_signals(t: str, px: pd.DataFrame, sig: np.ndarray, exit_fn, max_days: int) -> list[Trade]:
    """Signal am Schluss i → Einstieg Eröffnung i+1. exit_fn(j_entry, k) → True, wenn am Schluss k ausgestiegen wird
    (Ausstieg Eröffnung k+1); spätestens nach max_days Haltetagen. Keine Überlappung je Wert."""
    o, n = px["open"].to_numpy(float), len(px)
    out, i = [], 0
    while i < n - 1:
        if not sig[i]:
            i += 1
            continue
        j = i + 1
        k = j
        while k < n - 1 and k - j + 1 < max_days and not exit_fn(j, k):
            k += 1
        if k >= n - 1:            # Ausstieg läge hinter dem Datenende → Trade offen, nicht gezählt
            break
        out.append(Trade(t, px.index[j], px.index[k + 1], o[j], o[k + 1], k + 1 - j, _turnover(px, i)))
        i = k + 1
    return out


def strat_rsi2(t: str, px: pd.DataFrame, regime: pd.Series | None = None) -> list[Trade]:
    c = px["close"].to_numpy(float)
    rsi = wilder_rsi(c, 2)
    sma200 = px["close"].rolling(200).mean().to_numpy()
    sma5 = px["close"].rolling(5).mean().to_numpy()
    sig = (rsi < 10) & (c > sma200)
    if regime is not None:
        rg = regime.reindex(px.index).to_numpy(float)
        sig = sig & (rg < 0.5)            # NaN (zu wenig Trainingsdaten) → kein Signal
    return trades_from_signals(t, px, np.nan_to_num(sig, nan=0).astype(bool), lambda j, k: c[k] > sma5[k], 10)


def strat_hoch52(t: str, px: pd.DataFrame, bench: pd.DataFrame | None) -> list[Trade]:
    c = px["close"]
    hi = c.shift(1).rolling(252).max()
    r126 = c / c.shift(126) - 1
    if bench is not None:
        b = bench["close"].reindex(px.index).ffill()
        rel = r126 - (b / b.shift(126) - 1)
    else:
        rel = r126
    sig = ((c >= hi) & (rel > 0)).to_numpy()
    return trades_from_signals(t, px, sig, lambda j, k: False, 20)


def strat_tom(t: str, px: pd.DataFrame) -> list[Trade]:
    """Einstieg Eröffnung letzter Handelstag des Monats, Ausstieg Schluss 3. Handelstag des Folgemonats (K21, Tagesbasis).
    Monatsgrenzen aus den Handelstagen der Datei (Börsenkalender ist vorab bekannt)."""
    idx = px.index
    ym = idx.year * 12 + idx.month
    o, c = px["open"].to_numpy(float), px["close"].to_numpy(float)
    out = []
    for i in range(1, len(idx) - 3):
        if ym[i + 1] != ym[i]:                   # i = letzter Handelstag des Monats
            k = i + 3                            # 3. Handelstag des Folgemonats
            if k < len(idx) and ym[k] == ym[i + 1]:
                out.append(Trade(t, idx[i], idx[k], o[i], c[k], k - i + 1, _turnover(px, i)))
    return out


def strat_events(t: str, px: pd.DataFrame, events_utc, hold: int = 20) -> list[Trade]:
    """B5: Ereignis mit SEC-Annahmezeit (UTC). Einstieg Eröffnung des ersten Handelstags nach der Meldung (New York:
    vor 09:30 → derselbe Tag), Ausstieg Eröffnung `hold` Handelstage später; keine Überlappung je Wert."""
    o, idx = px["open"].to_numpy(float), px.index
    out, frei_ab = [], idx[0]
    for ts in sorted(pd.to_datetime(list(events_utc), utc=True)):
        ny = ts.tz_convert("America/New_York")
        d = pd.Timestamp(ny.date())
        j = int(idx.searchsorted(d, side="left" if (ny.hour, ny.minute) < (9, 30) else "right"))
        k = j + hold
        if k >= len(idx) or idx[j] < frei_ab:
            continue
        out.append(Trade(t, idx[j], idx[k], o[j], o[k], hold, _turnover(px, j)))
        frei_ab = idx[k]
    return out


def gpr_signals(gpr_path: Path = ROOT / "data" / "desk" / "geo" / "gpr_daily.csv", q: float = 0.9, win: int = 2520,
                lag_bd: int = 6) -> list[pd.Timestamp]:
    """B6: Tage, an denen das GPR-7-Tage-Mittel über das 90-%-Quantil der vorangehenden `win` Tage steigt (nur
    Vergangenheit), verschoben um `lag_bd` Handelstage (Veröffentlichungsverzug)."""
    g = pd.read_csv(gpr_path, parse_dates=["datum"]).set_index("datum")["gpr_ma7"].dropna()
    thr = g.shift(1).rolling(win, min_periods=win // 2).quantile(q)
    cross = (g >= thr) & (g.shift(1) < thr.shift(1))
    return [d + pd.offsets.BDay(lag_bd) for d in g.index[cross.fillna(False).to_numpy()]]


def strat_dates(t: str, px: pd.DataFrame, dates: list[pd.Timestamp], hold: int = 20) -> list[Trade]:
    o, idx = px["open"].to_numpy(float), px.index
    out, frei_ab = [], idx[0]
    for d in sorted(dates):
        j = int(idx.searchsorted(d, side="left"))
        k = j + hold
        if k >= len(idx) or idx[j] < frei_ab:
            continue
        out.append(Trade(t, idx[j], idx[k], o[j], o[k], hold, _turnover(px, j)))
        frei_ab = idx[k]
    return out


# ---------------------------------------------------------------- Kennzahlen
def net_returns(trades: list[Trade], mult: float = 1.0) -> np.ndarray:
    return np.array([tr.gross - cost_round(tr.turnover, mult) for tr in trades], float)


def pf(x: np.ndarray) -> float:
    g, l = x[x > 0].sum(), -x[x <= 0].sum()
    return float(g / l) if l > 0 else (float("inf") if g > 0 else float("nan"))


def daily_curve(trades: list[Trade], mult: float = 1.0, slots: int = 10) -> pd.Series:
    """Depotkurve: jede Position 1/slots des Kapitals; sind beim Einstieg mehr als `slots` Positionen offen, wird das
    Gewicht auf 1/(offene Positionen) verkleinert (Engagement nie über 100 %). Gewinn/Verlust am Ausstiegstag gebucht
    (geschlossene Trades, wie Bot metrics.py), Kosten abgezogen. Kontowert je Ausstiegstag (Start 1,0)."""
    if not trades:
        return pd.Series(dtype=float)
    ent = np.array([t.entry_date.value for t in trades])
    ex = np.array([t.exit_date.value for t in trades])
    es, xs = np.sort(ent), np.sort(ex)
    n_open = np.searchsorted(es, ent, side="right") - np.searchsorted(xs, ent, side="right")
    w = 1.0 / np.maximum(slots, n_open)
    d = pd.DataFrame({"exit": [t.exit_date for t in trades], "r": net_returns(trades, mult) * w})
    pnl = d.groupby("exit")["r"].sum()
    return 1 + pnl.sort_index().cumsum()


def max_dd(curve: pd.Series) -> float:
    if not len(curve):
        return 0.0
    eq = np.r_[1.0, curve.to_numpy(float)]
    peak = np.maximum.accumulate(eq)
    return float(((peak - eq) / peak).max())


def metrics(trades: list[Trade], start: pd.Timestamp, end: pd.Timestamp, mult: float = 1.0) -> dict:
    x = net_returns(trades, mult)
    n = len(x)
    if n == 0:
        return {"trades": 0}
    curve = daily_curve(trades, mult)
    years = max((end - start).days / 365.25, 1 / 365.25)
    total = float(curve.iloc[-1] - 1)
    rets = curve.diff().fillna(curve.iloc[0] - 1)
    win = x[x > 0]
    return {
        "trades": n,
        "treffer": float((x > 0).mean()),
        "avg": float(x.mean()),
        "median": float(np.median(x)),
        "pf": pf(x),
        "rendite": total,
        "rendite_pa": float((1 + total) ** (1 / years) - 1) if total > -1 else -1.0,
        "vol_trade": float(x.std(ddof=1)) if n > 1 else float("nan"),
        "max_dd": max_dd(curve),
        "groesster_anteil": float(win.max() / x.sum()) if len(win) and x.sum() > 0 else float("nan"),
        "haltetage": float(np.mean([t.days for t in trades])),
        "kosten_runde": float(np.mean([cost_round(t.turnover, mult) for t in trades])),
        "jahre": round(years, 2),
        "vol_pa": float(rets.std() * math.sqrt(len(rets) / years)) if len(rets) > 2 else float("nan"),
    }


def placebo(trades: list[Trade], px_map: dict, lo: pd.Timestamp, hi: pd.Timestamp, n: int = N_PLACEBO,
            seed: int = SEED) -> np.ndarray:
    """Ø Netto je Ziehung: gleiche Werte, gleiche Haltedauern, zufällige Einstiegstage im selben Zeitraum."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        xs = []
        for tr in trades:
            px = px_map[tr.ticker]
            pos = np.flatnonzero((px.index >= lo) & (px.index < hi))
            pos = pos[pos < len(px) - tr.days - 1]
            if not len(pos):
                continue
            j = int(rng.choice(pos))
            o = px["open"].to_numpy(float)
            xs.append(o[j + tr.days] / o[j] - 1 - cost_round(tr.turnover))
        out.append(np.mean(xs) if xs else np.nan)
    return np.array(out, float)


# ---------------------------------------------------------------- Lauf
@dataclass
class Strategy:
    id: str
    name: str
    herkunft: str
    regel: str
    universum: str
    params: dict = field(default_factory=dict)


STRATEGIES = [
    Strategy("B1", "rsi2_trend", "Bot K4/K36 (Connors RSI(2))",
             "RSI2 < 10 und Schluss > SMA200 → Kauf Eröffnung t+1; Ausstieg Schluss > SMA5 oder nach 10 Tagen",
             "Einzelaktien", {"rsi_th": 10, "sma": 200, "exit_sma": 5, "max_days": 10}),
    Strategy("B2", "rsi2_regime", "Bot K36 + K61 HMM-Regime",
             "wie B1, nur wenn der Markt-Maßstab im ruhigen Zustand ist (P(Hoch-Varianz) < 0,5, HMM walk-forward)",
             "Einzelaktien", {"rsi_th": 10, "sma": 200, "exit_sma": 5, "max_days": 10, "hmm_p": 0.5}),
    Strategy("B3", "tom", "Bot K21 Turn-of-Month",
             "Kauf Eröffnung letzter Handelstag des Monats, Verkauf Schluss 3. Handelstag des Folgemonats",
             "Index-ETFs", {"last_n": 1, "first_n": 3}),
    Strategy("B4", "hoch52", "Desk-Radar Momentum / 52-W-Hoch",
             "Schluss auf 252-Tage-Hoch und 126-Tage-Rendite über Maßstab → 20 Tage halten",
             "Einzelaktien", {"lookback": 252, "rs": 126, "hold": 20}),
    # PREREG-Nachtrag 07.12.2026 abends (Zusatzquellen)
    Strategy("B5", "prognose_hoch", "SEC 8-K Anlage 99 (tools/desk_8k)",
             "Pressemitteilung mit Prognose „angehoben“ → Kauf Eröffnung nach der Meldung, Verkauf Eröffnung 20 Tage später",
             "US-Einzelaktien", {"signal": "angehoben", "hold": 20}),
    Strategy("B5v", "prognose_alle", "SEC 8-K Anlage 99 – Vergleich",
             "jede Ergebnis-Pressemitteilung, gleiche Ausführung (Vergleich zu B5)",
             "US-Einzelaktien", {"signal": "alle", "hold": 20}),
    Strategy("B6", "gpr_spitze", "GPR-Index Caldara/Iacoviello",
             "7-T-Mittel kreuzt 90-%-Quantil der vorangehenden 2.520 Tage → Kauf t+6 Handelstage, 20 Tage halten",
             "Index-ETFs", {"q": 0.9, "win": 2520, "lag_bd": 6, "hold": 20}),
]


def universe() -> pd.DataFrame:
    return pd.read_csv(UNI)


def run_strategy(s: Strategy, px_map: dict, uni: pd.DataFrame, regimes: dict) -> list[Trade]:
    mk = uni.set_index("ticker")["markt"].to_dict()
    sec = uni.set_index("ticker")["sector"].to_dict()
    out = []
    if s.name == "tom":
        for t in TOM_ETFS:
            if t in px_map:
                out += strat_tom(t, px_map[t])
        return out
    if s.name == "gpr_spitze":
        dates = gpr_signals()
        for t in TOM_ETFS:
            if t in px_map:
                out += strat_dates(t, px_map[t], dates, s.params["hold"])
        return out
    if s.name in ("prognose_hoch", "prognose_alle"):
        from tools import desk_8k as K8
        if not K8.HIST_OUT.exists():
            return out
        pm = pd.read_csv(K8.HIST_OUT)
        if s.name == "prognose_hoch":
            pm = pm[pm["prognose"] == "angehoben"]
        for t, g in pm.groupby("ticker"):
            if t in px_map and mk.get(t) == "US" and sec.get(t) not in ("ETF", "Krypto"):
                out += strat_events(t, px_map[t], g["accepted_utc"], s.params["hold"])
        return out
    for t, px in px_map.items():
        if sec.get(t) in ("ETF", "Krypto") or mk.get(t) not in ("US", "XETRA", "EU"):
            continue
        b = BENCH.get(mk.get(t))
        if s.name == "rsi2_trend":
            out += strat_rsi2(t, px)
        elif s.name == "rsi2_regime":
            out += strat_rsi2(t, px, regimes.get(b))
        elif s.name == "hoch52":
            out += strat_hoch52(t, px, px_map.get(b))
    return out


def verdict(oos: dict, oos15: dict, is_: dict, p95: float) -> tuple[str, list[str]]:
    why = []
    if oos.get("trades", 0) < 40:
        why.append(f"nur {oos.get('trades', 0)} OOS-Trades (< 40)")
    if not oos15.get("pf", 0) > 1.1:
        why.append(f"PF OOS bei 1,5× Kosten {oos15.get('pf', float('nan')):.2f} (≤ 1,1)")
    if not oos.get("avg", -1) > p95:
        why.append(f"Ø OOS {oos.get('avg', float('nan')):+.2%} nicht über Placebo-95 % {p95:+.2%}")
    g = oos.get("groesster_anteil")
    if g is None or not (g == g) or g > 0.5:
        why.append("Nettogewinn ≤ 0 oder ein Trade > 50 % davon")
    if not (is_.get("avg", 0) > 0) == (oos.get("avg", 0) > 0):
        why.append("IS und OOS mit unterschiedlichem Vorzeichen")
    return ("bestanden" if not why else "nicht bestanden"), why


def log_variant(row: dict, path: Path = VARIANTS) -> int:
    """Hängt eine Zeile an (nie überschreiben). Gleiche Variante mit gleichen Daten wird nicht doppelt gezählt."""
    cols = ["zeit", "id", "strategie", "params", "daten", "n_is", "pf_is", "n_oos", "pf_oos", "pf_oos_15", "urteil"]
    old = pd.read_csv(path, dtype=str) if path.exists() else pd.DataFrame(columns=cols)
    dup = ((old["strategie"] == row["strategie"]) & (old["params"] == row["params"]) & (old["daten"] == row["daten"])).any()
    if not dup:
        pd.DataFrame([row])[cols].to_csv(path, mode="a", header=not path.exists(), index=False)
        old = pd.read_csv(path, dtype=str)
    return int(old[["strategie", "params"]].drop_duplicates().shape[0])


def run(base: Path = HIST, log: bool = True) -> dict:
    uni = universe()
    tick = [t for t in uni["ticker"] if (base / f"{t}.csv.gz").exists()]
    px_map = {t: load(t, base) for t in tick}
    px_map = {t: p for t, p in px_map.items() if p is not None and len(p) > 260}
    regimes = {b: high_vol_prob(px_map[b]["close"]) for b in set(BENCH.values()) if b in px_map}
    dh = data_hash(list(px_map), base)
    first = min(p.index[0] for p in px_map.values())
    last = max(p.index[-1] for p in px_map.values())
    res = {"erstellt": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "stand": str(last.date()), "beginn": str(first.date()), "oos_ab": str(OOS_START.date()), "daten": dh,
           "werte": len(px_map), "prereg": PREREG, "strategien": [], "quelle": "Yahoo Finance (Tageskerzen, 10 Jahre, "
           "um Splits bereinigt, nicht um Dividenden)"}
    n_var = 0
    for s in STRATEGIES:
        tr = run_strategy(s, px_map, uni, regimes)
        tis = [t for t in tr if t.entry_date < OOS_START and t.exit_date < OOS_START]
        toos = [t for t in tr if t.entry_date >= OOS_START]
        m_is = metrics(tis, first, OOS_START)
        m_oos = metrics(toos, OOS_START, last)
        m_oos15 = metrics(toos, OOS_START, last, 1.5)
        pl = placebo(toos, px_map, OOS_START, last + pd.Timedelta(days=1)) if toos else np.array([np.nan])
        p95 = float(np.nanquantile(pl, 0.95)) if np.isfinite(pl).any() else float("nan")
        urteil, why = verdict(m_oos, m_oos15, m_is, p95)
        by_year = {}
        for t in tr:
            y = str(t.exit_date.year)
            by_year.setdefault(y, []).append(t)
        jahre = {y: {"trades": len(v), "avg": float(net_returns(v).mean()), "treffer": float((net_returns(v) > 0).mean())}
                 for y, v in sorted(by_year.items())}
        letzte = [{"t": t.ticker, "ein": str(t.entry_date.date()), "aus": str(t.exit_date.date()),
                   "netto": round(float(t.gross - cost_round(t.turnover)), 4)} for t in sorted(tr, key=lambda z: z.entry_date)[-8:]]
        entry = {**asdict(s), "is": m_is, "oos": m_oos, "oos_15": m_oos15,
                 "placebo": {"mittel": float(np.nanmean(pl)), "p95": p95, "n": N_PLACEBO, "seed": SEED},
                 "urteil": urteil, "gruende": why, "jahre": jahre, "letzte_trades": letzte,
                 "werte_mit_trades": len({t.ticker for t in tr})}
        res["strategien"].append(entry)
        if log:
            n_var = log_variant({"zeit": pd.Timestamp.now(tz="Europe/Berlin").strftime("%Y-%m-%d %H:%M"), "id": s.id,
                                 "strategie": s.name, "params": json.dumps(s.params, sort_keys=True), "daten": dh,
                                 "n_is": m_is.get("trades", 0), "pf_is": round(m_is.get("pf", float("nan")), 3),
                                 "n_oos": m_oos.get("trades", 0), "pf_oos": round(m_oos.get("pf", float("nan")), 3),
                                 "pf_oos_15": round(m_oos15.get("pf", float("nan")), 3), "urteil": urteil})
    res["varianten_gesamt"] = n_var or (pd.read_csv(VARIANTS)[["strategie", "params"]].drop_duplicates().shape[0]
                                        if VARIANTS.exists() else 0)
    return res


def clean(o):
    """NaN/±inf → None (gültiges JSON für die App)."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    if isinstance(o, np.integer):
        return int(o)
    return o


def _p(x, pct=True, d=2, sign=True):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return (f"{x:+.{d}%}" if sign else f"{x:.{d}%}") if pct else f"{x:.{d}f}"


def report(res: dict) -> str:
    L = ["# Backtest-Labor (historische Tests, keine Prognose)", "",
         f"Stand Daten {res['stand']} · Beginn {res['beginn']} · OOS ab {res['oos_ab']} · {res['werte']} Werte · "
         f"Daten-Hash `{res['daten']}` · Regeln: `{res['prereg']}` · Quelle: {res['quelle']}.", "",
         f"**Bisher gezählte Varianten: {res['varianten_gesamt']}** (`desk/backtest_varianten.csv`). Je mehr Varianten, "
         "desto eher ist ein gutes Ergebnis Zufall.", "",
         "**Verzerrungen:** Survivorship-Bias (heutiges Universum, Pleiten fehlen → zu gute Ergebnisse, v. a. Momentum), "
         "Dividenden fehlen (Long leicht unterschätzt), Kosten modelliert, nicht gemessen; Positionen je 10 % des Kapitals, "
         "bei mehr als 10 offenen kleiner gewichtet; Gewinn am Ausstiegstag gebucht (Drawdown offener Positionen nicht enthalten).", "",
         "| ID | Strategie | Herkunft | IS Trades | IS Ø netto | IS PF | OOS Trades | OOS Treffer | OOS Ø netto | OOS PF | "
         "OOS PF 1,5× | OOS Rendite p. a. | OOS MaxDD | Placebo-95 % | Urteil |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in res["strategien"]:
        i, o, o15 = s["is"], s["oos"], s["oos_15"]
        L.append(f"| {s['id']} | {s['name']} | {s['herkunft']} | {i.get('trades', 0)} | {_p(i.get('avg'))} | "
                 f"{_p(i.get('pf'), False)} | {o.get('trades', 0)} | {_p(o.get('treffer'), True, 0, False)} | {_p(o.get('avg'))} | "
                 f"{_p(o.get('pf'), False)} | {_p(o15.get('pf'), False)} | {_p(o.get('rendite_pa'))} | "
                 f"{_p(o.get('max_dd'), True, 1, False)} | {_p(s['placebo']['p95'])} | **{s['urteil']}** |")
    L.append("")
    for s in res["strategien"]:
        L += [f"## {s['id']} {s['name']} – {s['urteil']}", "", f"Regel: {s['regel']} · Universum: {s['universum']} "
              f"({s['werte_mit_trades']} Werte mit Trades) · Parameter `{json.dumps(s['params'])}`", ""]
        if s["gruende"]:
            L.append("Gründe: " + "; ".join(s["gruende"]) + ".")
        L.append("")
        L.append("| Jahr | Trades | Ø netto | Treffer |")
        L.append("|---|---|---|---|")
        for y, v in s["jahre"].items():
            L.append(f"| {y} | {v['trades']} | {_p(v['avg'])} | {_p(v['treffer'], True, 0, False)} |")
        L.append("")
    L += ["Ein „bestanden“ bedeutet nur: Kandidat für das Schattenbuch (Vorwärtstest). Kein Handelssignal, keine "
          "Änderung der Annahme-Regel, kein Echtgeld.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="Historie aus Yahoo laden/erweitern")
    ap.add_argument("--tickers")
    ap.add_argument("--no-log", action="store_true", help="Varianten-Protokoll nicht anhängen (Tests)")
    a = ap.parse_args(argv)
    if a.fetch:
        st = fetch_history(a.tickers.split(",") if a.tickers else None)
        bad = {k: v for k, v in st.items() if not isinstance(v, int)}
        print(f"Historie: {len(st) - len(bad)} Werte ok, Probleme: {bad or 'keine'}")
        return
    res = run(log=not a.no_log)
    OUT_JSON.write_text(json.dumps(clean(res), ensure_ascii=False, indent=1, allow_nan=False))
    OUT_MD.write_text(report(res))
    for s in res["strategien"]:
        print(s["id"], s["name"], s["urteil"], "OOS", s["oos"].get("trades"), _p(s["oos"].get("avg")),
              "PF", _p(s["oos"].get("pf"), False), "|", "; ".join(s["gruende"]))
    print("→", OUT_MD.relative_to(ROOT))


if __name__ == "__main__":
    main()
