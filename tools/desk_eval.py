"""Auswertung Analyst-Desk (docs/desk/KONZEPT.md) – Vorwärtstest der veröffentlichten Ideen.

    python -m tools.desk_eval [--signals desk/signals.csv] [--prices data/desk/prices] [--out docs/desk/auswertung.md]

Kursdateien: data/desk/prices/<TICKER>.csv mit date,open,high,low,close (Tageskerzen der Heimatbörse), dazu die
Vergleichsmaßstäbe je Markt (MARKETS: US → SPY.csv, XETRA → EXS1.DE.csv, EU → EXW1.DE.csv). Markt je Ticker aus
desk/universe.csv (fehlt er dort: US). Nicht-US-Regeln: KONZEPT-Nachtrag 05.12.2026 10:57.
Regeln (fest): Einstieg = Eröffnung des Veröffentlichungstags, wenn vor 09:25 New York veröffentlicht, sonst nächster
Handelstag; Stop/Ziel auf Tageskerzen (Lücke → Eröffnung, beides am selben Tag → Stop), sonst Schluss nach max_days.
Kosten 0,40 % je Runde (Scalable FREE, 1.000 € Positionsgröße). Placebo: 20 Zufallseinstiege derselben Aktie in den
250 Handelstagen vor dem Signal (ohne Überlappung), gleiche Regeln.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
COST = 0.004


@dataclass(frozen=True)
class Market:
    tz: str              # Zeitzone der Heimatbörse
    cutoff: tuple        # (Stunde, Minute) Veröffentlichung spätestens → Einstieg zur Eröffnung desselben Tages
    bench: str | None    # Vergleichsmaßstab (Kursdatei), None = keiner
    cost: float          # Kosten je Runde (Anteil)


# KONZEPT 05.12.2026: US (Grundregel) und Nachtrag 10:57 (Nicht-US). Änderungen nur per datiertem Nachtrag.
MARKETS = {
    "US": Market("America/New_York", (9, 25), "SPY", COST),
    "XETRA": Market("Europe/Berlin", (8, 55), "EXS1.DE", COST),
    "EU": Market("Europe/Berlin", (8, 55), "EXW1.DE", COST),
    "KRYPTO-ETP": Market("Europe/Berlin", (8, 55), None, 0.02),
    # Nachtrag 13.12.2026: Europa außerhalb Euro (London, Zürich, Kopenhagen, Stockholm, Oslo öffnen 09:00 Berlin)
    "EUROPA": Market("Europe/Berlin", (8, 55), "EXSA.DE", COST),
}
N_PLACEBO = 20


@dataclass
class Outcome:
    status: str            # closed | open | no_data
    entry_date: object = None
    exit_date: object = None
    reason: str = ""
    net: float = float("nan")
    spy: float = float("nan")


def load_prices(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    d = pd.read_csv(path)
    d["date"] = pd.to_datetime(d["date"]).dt.date
    return d.sort_values("date").drop_duplicates("date").reset_index(drop=True)


def entry_day(published_utc: str, markt: str = "US") -> object:
    """Erster zulässiger Einstiegstag (Kalenderdatum der Heimatbörse)."""
    m = MARKETS[markt]
    t = pd.Timestamp(published_utc)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    ny = t.tz_convert(m.tz)
    d = ny.date()
    if ny.hour * 60 + ny.minute >= m.cutoff[0] * 60 + m.cutoff[1]:
        d = (pd.Timestamp(d) + pd.Timedelta(days=1)).date()
    return d


# Short-Ideen (KONZEPT-Nachtrag 13.12.2026): gespiegelt gewertet; Kosten vorsichtig doppelt, weil Scalable Aktien nicht
# direkt leerverkaufen kann (Umsetzung nur über Derivate/Short-Produkte, deren Kosten noch nicht geprüft sind).
SHORT_KOSTEN_FAKTOR = 2.0


def is_short(sig) -> bool:
    return str(sig.get("direction", "long") if hasattr(sig, "get") else "long").strip().lower() == "short"


def cost_for(markt: str, short: bool = False) -> float:
    return MARKETS[markt].cost * (SHORT_KOSTEN_FAKTOR if short else 1.0)


def simulate(px: pd.DataFrame, start_idx: int, stop_pct: float, target_pct: float, max_days: int, short: bool = False):
    """Gibt (exit_idx, grund, Brutto-Rendite) oder None (noch offen) zurück. short=True: Stop über, Ziel unter dem
    Einstieg, Rendite = fallender Kurs positiv (bei gleichem Tag zählt wie bei Long zuerst der Stop – vorsichtig)."""
    o, h, l, c = (px[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    e = o[start_idx]
    last = start_idx + max_days - 1
    if short:
        stop, tgt = e * (1 + stop_pct), e * (1 - target_pct)
        for i in range(start_idx, min(last + 1, len(px))):
            if i > start_idx and o[i] >= stop:
                return i, "stop_gap", -(o[i] / e - 1)
            if i > start_idx and o[i] <= tgt:
                return i, "ziel_gap", -(o[i] / e - 1)
            if h[i] >= stop:
                return i, "stop", -stop_pct
            if l[i] <= tgt:
                return i, "ziel", target_pct
        if last < len(px):
            return last, "zeit", -(c[last] / e - 1)
        return None
    stop, tgt = e * (1 - stop_pct), e * (1 + target_pct)
    for i in range(start_idx, min(last + 1, len(px))):
        if i > start_idx and o[i] <= stop:
            return i, "stop_gap", o[i] / e - 1
        if i > start_idx and o[i] >= tgt:
            return i, "ziel_gap", o[i] / e - 1
        if l[i] <= stop:
            return i, "stop", stop / e - 1
        if h[i] >= tgt:
            return i, "ziel", tgt / e - 1
    if last < len(px):
        return last, "zeit", c[last] / e - 1
    return None


def evaluate_signal(sig: pd.Series, px: pd.DataFrame | None, spy: pd.DataFrame | None, markt: str = "US") -> Outcome:
    m = MARKETS[markt]
    if px is None or (spy is None and m.bench is not None):
        return Outcome("no_data")
    d0 = entry_day(sig["published_utc"], markt)
    idx = np.searchsorted(px["date"].to_numpy(), d0)
    if idx >= len(px):
        return Outcome("open")
    sh = is_short(sig)
    r = simulate(px, int(idx), float(sig["stop_pct"]), float(sig["target_pct"]), int(sig["max_days"]), short=sh)
    if r is None:
        return Outcome("open", px["date"][idx])
    j, why, gross = r
    ed, xd = px["date"][idx], px["date"][j]
    spy_ret = float("nan")
    if spy is not None:
        s = spy.set_index("date")
        try:
            spy_ret = s.loc[xd, "close"] / s.loc[ed, "open"] - 1  # Maßstab von Einstiegs-Eröffnung bis Ausstiegstag-Schluss
        except KeyError:
            pass
    return Outcome("closed", ed, xd, why, gross - cost_for(markt, sh), spy_ret)


def placebo(sig: pd.Series, px: pd.DataFrame, rng: np.random.Generator, markt: str = "US") -> list[float]:
    sh = is_short(sig)
    cost = cost_for(markt, sh)
    d0 = entry_day(sig["published_utc"], markt)
    idx = int(np.searchsorted(px["date"].to_numpy(), d0))
    md = int(sig["max_days"])
    lo, hi = max(0, idx - 250), idx - md
    if hi - lo < N_PLACEBO:
        return []
    out = []
    for k in rng.choice(np.arange(lo, hi), N_PLACEBO, replace=False):
        r = simulate(px, int(k), float(sig["stop_pct"]), float(sig["target_pct"]), md, short=sh)
        if r is not None:
            out.append(r[2] - cost)
    return out


def pf(x: np.ndarray) -> float:
    w, l = x[x > 0].sum(), -x[x < 0].sum()
    return float(w / l) if l > 0 else float("inf") if w > 0 else float("nan")


def market_map(universe: Path | None) -> dict:
    if universe is None or not Path(universe).exists():
        return {}
    u = pd.read_csv(universe)
    return dict(zip(u["ticker"], u["markt"])) if "markt" in u else {}


def run(signals: Path, prices: Path, seed: int = 7, universe: Path | None = None) -> tuple[pd.DataFrame, dict]:
    sig = pd.read_csv(signals)
    sig = sig[sig["direction"].str.lower().isin(["long", "short"])]
    mk = market_map(universe)
    bench = {k: load_prices(prices / f"{m.bench}.csv") if m.bench else None for k, m in MARKETS.items()}
    rng = np.random.default_rng(seed)
    rows, plac = [], []
    for _, s in sig.iterrows():
        markt = mk.get(s["ticker"], "US")
        if markt not in MARKETS:          # z. B. US-ETF (nur Vergleichsmaßstab) → wie US auswerten
            markt = "US"
        px = load_prices(prices / f"{s['ticker']}.csv")
        o = evaluate_signal(s, px, bench[markt], markt)
        sh = is_short(s)
        # Überrendite: Long = Netto − SPY; Short = Netto − (−SPY), d. h. gegen eine gleich große Short-Position im Markt
        rows.append({"id": s["id"], "ticker": s["ticker"], "markt": markt, "category": s["category"],
                     "direction": "short" if sh else "long",
                     "conviction": s["conviction"], "status": o.status, "entry": o.entry_date, "exit": o.exit_date,
                     "reason": o.reason, "net": o.net, "spy": o.spy, "excess": o.net + o.spy if sh else o.net - o.spy,
                     "cost": cost_for(markt, sh)})
        if o.status == "closed":
            p = placebo(s, px, rng, markt)
            if p:
                plac.append(np.mean(p))
    res = pd.DataFrame(rows)
    cl = res[res["status"] == "closed"] if len(res) else res
    summ = {"ideen": len(res), "abgeschlossen": len(cl), "offen": int((res["status"] == "open").sum()) if len(res) else 0,
            "ohne_kurse": int((res["status"] == "no_data").sum()) if len(res) else 0}
    if len(cl):
        x, ex = cl["net"].to_numpy(float), cl["excess"].dropna().to_numpy(float)
        summ.update({"treffer": float((x > 0).mean()), "pf": pf(x), "avg_net": float(x.mean()),
                     "avg_excess": float(ex.mean()) if len(ex) else float("nan"),
                     "t_excess": float(ex.mean() / (ex.std(ddof=1) / np.sqrt(len(ex)))) if len(ex) > 2 and ex.std(ddof=1) > 0 else float("nan")})
        if plac:
            pm = np.array(plac)
            # Rang: Anteil von 1.000 Zufalls-Mittelwerten (aus den Placebo-Mitteln je Idee gezogen) unter dem echten Mittel
            sims = np.array([rng.choice(pm, len(pm)).mean() for _ in range(1000)])
            summ["placebo_avg"] = float(pm.mean())
            summ["placebo_rang"] = float((sims < x[: len(pm)].mean()).mean())
        # Getrennt nach Richtung (nur Anzeige; die Annahme-Regel gilt für alle Ideen zusammen)
        for d in ("long", "short"):
            cd = cl[cl["direction"] == d] if "direction" in cl else cl.iloc[0:0]
            if len(cd):
                xd = cd["excess"].dropna().to_numpy(float)
                summ[f"{d}_n"] = int(len(cd))
                summ[f"{d}_avg_excess"] = float(xd.mean()) if len(xd) else float("nan")
                summ[f"{d}_treffer"] = float((cd["net"].to_numpy(float) > 0).mean())
    return res, summ


def verdict(s: dict) -> str:
    n = s.get("abgeschlossen", 0)
    if n < 40:
        return f"Zu früh für ein Urteil ({n}/40 abgeschlossene Ideen, Mindestdauer 8 Wochen)."
    ok = s.get("avg_excess", -1) > 0.005 and s.get("pf", 0) >= 1.3 and s.get("placebo_rang", 0) >= 0.9
    if ok:
        return "BESTANDEN nach Vorab-Regel – Vorschlag Echtgeld klein, Nutzer entscheidet."
    if s.get("avg_excess", 0) <= 0:
        return "NICHT BESTANDEN – Ø Überrendite ≤ 0 → Abbruch/Umbau besprechen."
    return "Offen – weiter beobachten bis 80 Ideen."


CAPITAL = 10_000.0          # Nutzer 05.12.2026 10:33: Budget 10.000 €
RISK_PER_IDEA = 0.0075      # 0,75 % des Kapitals bis zum Stop
MAX_POS = 0.15              # höchstens 15 % des Kapitals je Idee
FEE_EUR = 0.99              # je Order (FREE-Tarif)


def position_eur(stop_pct: float, capital: float = CAPITAL) -> float:
    return min(capital * RISK_PER_IDEA / max(stop_pct, 1e-6), capital * MAX_POS)


def portfolio(res: pd.DataFrame, sig: pd.DataFrame) -> dict:
    """Depot-Simulation 10.000 € mit Risiko-Positionsgröße (feste Startgröße, keine Zinseszins-Anpassung).
    Kosten: 2 × 0,99 € + 0,10 % Spread je Seite (die prozentuale Pauschale aus COST wird durch die echte Gebühr ersetzt)."""
    cl = res[res["status"] == "closed"].merge(sig[["id", "stop_pct"]], on="id")
    if not len(cl):
        return {}
    size = cl["stop_pct"].astype(float).map(position_eur)
    gross = cl["net"].astype(float) + (cl["cost"].astype(float) if "cost" in cl else COST)
    pnl = size * (gross - 0.002) - 2 * FEE_EUR
    order = np.argsort(pd.to_datetime(cl["exit"]).to_numpy())
    eq = CAPITAL + np.cumsum(pnl.to_numpy()[order])
    peak = np.maximum.accumulate(np.r_[CAPITAL, eq])[1:]
    return {"depot_start": CAPITAL, "depot_ende": float(eq[-1]), "gewinn_eur": float(pnl.sum()),
            "max_drawdown_pct": float(((eq - peak) / peak).min()), "o_positionsgroesse_eur": float(size.mean())}


def brier(res: pd.DataFrame, forecasts: Path) -> dict:
    """Kalibrierung: p_target (Wahrscheinlichkeit „Ziel vor Stop/Zeitablauf“) gegen Treffer (Ausstieg am Ziel)."""
    if not forecasts.exists() or not len(res):
        return {}
    f = pd.read_csv(forecasts)
    m = res[res["status"] == "closed"].merge(f, on="id", how="inner")
    if not len(m):
        return {"prognosen": len(f)}
    hit = m["reason"].astype(str).str.startswith("ziel").astype(float)
    p = m["p_target"].astype(float)
    return {"prognosen": len(f), "brier": float(((p - hit) ** 2).mean()), "p_mittel": float(p.mean()),
            "zielquote": float(hit.mean()), "brier_naiv": float(((hit.mean() - hit) ** 2).mean())}


def mark_to_market(signals: Path, prices: Path, universe: Path | None = None) -> pd.DataFrame:
    """Offene und wartende Ideen zum letzten verfügbaren Schlusskurs (nur Anzeige – die Auswertung bleibt bei run()).
    Spalten: id, ticker, status (offen | wartet | ohne_kurse), entry, entry_px, last_date, last_close, unreal_net
    (nach Kosten), stop_px, ziel_px, zum_stop/zum_ziel (Abstand vom letzten Schluss in %), tage (Handelstage seit
    Einstieg inkl. Einstiegstag), rest (verbleibende Handelstage bis Zeitausstieg)."""
    sig = pd.read_csv(signals)
    sig = sig[sig["direction"].str.lower().isin(["long", "short"])]
    mk = market_map(universe)
    rows = []
    for _, s in sig.iterrows():
        markt = mk.get(s["ticker"], "US")
        markt = markt if markt in MARKETS else "US"
        px = load_prices(prices / f"{s['ticker']}.csv")
        base = {"id": s["id"], "ticker": s["ticker"]}
        if px is None:
            rows.append({**base, "status": "ohne_kurse"})
            continue
        d0 = entry_day(s["published_utc"], markt)
        idx = int(np.searchsorted(px["date"].to_numpy(), d0))
        if idx >= len(px):
            # frühester Einstieg = nächster Werktag (Feiertage nicht berücksichtigt)
            rows.append({**base, "status": "wartet", "entry": str(pd.offsets.BDay().rollforward(pd.Timestamp(d0)).date())})
            continue
        sh = is_short(s)
        if simulate(px, idx, float(s["stop_pct"]), float(s["target_pct"]), int(s["max_days"]), short=sh) is not None:
            continue  # abgeschlossen → steht in der Auswertung
        e, c = float(px["open"][idx]), float(px["close"].iloc[-1])
        n = len(px) - idx
        if sh:
            stop, tgt = e * (1 + float(s["stop_pct"])), e * (1 - float(s["target_pct"]))
            un, zs, zz = -(c / e - 1) - cost_for(markt, True), stop / c - 1, c / tgt - 1
        else:
            stop, tgt = e * (1 - float(s["stop_pct"])), e * (1 + float(s["target_pct"]))
            un, zs, zz = c / e - 1 - cost_for(markt), c / stop - 1, tgt / c - 1
        rows.append({**base, "status": "offen", "direction": "short" if sh else "long", "entry": str(px["date"][idx]), "entry_px": e,
                     "last_date": str(px["date"].iloc[-1]), "last_close": c,
                     "unreal_net": un, "stop_px": stop, "ziel_px": tgt,
                     "zum_stop": zs, "zum_ziel": zz, "tage": n, "rest": int(s["max_days"]) - n,
                     **_atr_abstand(px, c, stop, tgt, int(s["max_days"]) - n, short=sh)})
    return pd.DataFrame(rows)


def _atr_abstand(px: pd.DataFrame, c: float, stop: float, tgt: float, rest: int, short: bool = False) -> dict:
    """Abstand zu Stop/Ziel in ATR(14) und ein Hinweis (12.12.2026, Verbesserungsliste Punkt 3; nur Anzeige)."""
    h, l, cl = (px[k].to_numpy(float) for k in ("high", "low", "close"))
    tr = np.maximum(h[1:] - l[1:], np.maximum(abs(h[1:] - cl[:-1]), abs(l[1:] - cl[:-1])))
    a = float(pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().iloc[-1]) if len(tr) >= 14 else float("nan")
    if not np.isfinite(a) or a <= 0:
        return {"atr": None, "stop_atr": None, "ziel_atr": None, "hinweis": ""}
    sa, za = ((stop - c) / a, (c - tgt) / a) if short else ((c - stop) / a, (tgt - c) / a)
    hw = [x for x, ok in (("nahe Stop (< 1 ATR)", sa < 1), ("nahe Ziel (< 1 ATR)", za < 1), ("Zeitausstieg in ≤ 3 Tagen", rest <= 3)) if ok]
    return {"atr": a, "stop_atr": round(sa, 2), "ziel_atr": round(za, 2), "hinweis": " · ".join(hw)}


PM_DIR = ROOT / "desk" / "postmortem"


def postmortem_drafts(res: pd.DataFrame, sig: pd.DataFrame, out_dir: Path = PM_DIR) -> list[Path]:
    """Legt für jede abgeschlossene Idee ohne Post-Mortem eine Vorlage mit den Fakten an (überschreibt nie)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    made = []
    cl = res[res["status"] == "closed"].merge(sig, on=["id", "ticker"], how="left", suffixes=("", "_sig"))
    for _, r in cl.iterrows():
        p = out_dir / f"{r['id']}.md"
        if p.exists():
            continue
        f = lambda v: "–" if pd.isna(v) else f"{v:+.2%}"
        p.write_text("\n".join([
            f"# Post-Mortem {r['id']} – {r['ticker']}", "",
            "*Vorlage automatisch angelegt (tools/desk_eval.py --postmortem); Fakten aus der Auswertung, Bewertung von Hand.*", "",
            "## Fakten", "",
            f"- Veröffentlicht: {r.get('published_utc', '–')} · Kategorie: {r.get('category', '–')} · Überzeugung: {r.get('conviction', '–')}",
            f"- Regeln: Stop {float(r['stop_pct']):.0%}, Ziel {float(r['target_pct']):.0%}, max. {int(r['max_days'])} Tage",
            f"- Einstieg {r['entry']} · Ausstieg {r['exit']} ({r['reason']})",
            f"- Ergebnis netto {f(r['net'])} · Vergleichsmaßstab {f(r['spy'])} · Überrendite {f(r['excess'])}",
            f"- These (aus signals.csv): {r.get('thesis', '–')}", "",
            "## Was ist passiert? (Kursverlauf, Nachrichten, Markt – mit Quellen)", "", "- ", "",
            "## Lag die These richtig? (richtig / falsch / Glück / Pech – begründet)", "", "- ", "",
            "## Hätte Red Team / Risiko das sehen können?", "", "- ", "",
            "## Lernpunkt (höchstens einer; Regeländerung nur als datierter KONZEPT-Nachtrag)", "", "- ", ""]),
            encoding="utf-8")
        made.append(p)
    return made


def section(title: str, res: pd.DataFrame, s: dict) -> list[str]:
    lines = [f"## {title}", ""]
    lines += [f"- {k}: {v:.4f}" if isinstance(v, float) else f"- {k}: {v}" for k, v in s.items()]
    if len(res):
        lines += ["", res.to_markdown(index=False)]
    return lines + [""]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--signals", default=str(ROOT / "desk" / "signals.csv"))
    ap.add_argument("--prices", default=str(ROOT / "data" / "desk" / "prices"))
    ap.add_argument("--shadow", default=str(ROOT / "desk" / "shadow.csv"))
    ap.add_argument("--forecasts", default=str(ROOT / "desk" / "forecasts.csv"))
    ap.add_argument("--out")
    ap.add_argument("--postmortem", action="store_true", help="Vorlagen für abgeschlossene Ideen ohne Post-Mortem anlegen")
    a = ap.parse_args(argv)
    ap_uni = ROOT / "desk" / "universe.csv"
    res, s = run(Path(a.signals), Path(a.prices), universe=ap_uni)
    lines = ["# Analyst-Desk – Auswertung", "", f"Stand: {pd.Timestamp.now(tz='Europe/Berlin'):%d.%m.%Y %H:%M}", ""]
    lines += [f"- {k}: {v:.4f}" if isinstance(v, float) else f"- {k}: {v}" for k, v in s.items()]
    lines += ["", f"**Urteil:** {verdict(s)}", ""]
    if len(res):
        lines += [res.to_markdown(index=False)]
        for col in ("markt", "category", "conviction"):
            cl = res[res["status"] == "closed"]
            if len(cl):
                g = cl.groupby(col)["net"].agg(["count", "mean"])
                lines += ["", f"Nach {col}:", "", g.to_markdown()]
    mtm = mark_to_market(Path(a.signals), Path(a.prices), ap_uni)
    if len(mtm):
        lines += ["", "## Offene Ideen zum letzten Schluss (Anzeige, nicht Teil der Annahme-Regel)", "", mtm.to_markdown(index=False, floatfmt=".4f")]
    if a.postmortem:
        for p in postmortem_drafts(res, pd.read_csv(a.signals)):
            print(f"Post-Mortem-Vorlage angelegt: {p.relative_to(ROOT)}")
    pf_ = portfolio(res, pd.read_csv(a.signals))
    if pf_:
        lines += ["", "## Depot-Simulation 10.000 € (0,75 % Risiko je Idee, max. 15 % je Position)", ""]
        lines += [f"- {k}: {v:,.2f}" for k, v in pf_.items()]
    b = brier(res, Path(a.forecasts))
    if b:
        lines += ["", "## Kalibrierung (Brier-Score; kleiner = besser, Vergleich: naive Prognose = Zielquote)", ""]
        lines += [f"- {k}: {v:.4f}" if isinstance(v, float) else f"- {k}: {v}" for k, v in b.items()]
    if Path(a.shadow).exists():
        sres, ss = run(Path(a.shadow), Path(a.prices), universe=ap_uni)
        lines += ["", *section("Schattenbuch (verworfene Kandidaten – zeigt, ob die Auswahl Wert hat)", sres, ss)]
        if s.get("avg_net") is not None and ss.get("avg_net") is not None:
            lines += [f"Ideen minus Schatten (Ø netto): {s['avg_net'] - ss['avg_net']:+.4f}"]
    rlog = Path(a.signals).parent / "radar_log.csv"
    if rlog.exists():
        rres, rs = run(rlog, Path(a.prices), universe=ap_uni)
        lines += ["", *section("Radar-Protokoll (Quant-Vorauswahl ohne Analysten – zählt nicht für die Annahme-Regel)", rres, rs)]
        if s.get("avg_net") is not None and rs.get("avg_net") is not None:
            lines += [f"Ideen minus Radar (Ø netto): {s['avg_net'] - rs['avg_net']:+.4f}"]
    try:   # FOMC-/CPI-Folgetag-Messung (Nutzer 12.12.2026, nur Messung)
        from tools import desk_makrotage as MT
        lines += ["", *MT.markdown(MT.messung(prices=Path(a.prices)))]
    except Exception as ex:   # Messung darf die Auswertung nie blockieren
        lines += ["", f"FOMC-/CPI-Folgetag-Messung: Fehler {ex}"]
    try:   # B9-Vorwärtsmessung (Nutzer 12.12.2026, nur Messung)
        from tools import desk_b9 as B9
        b = B9.auswertung(prices=Path(a.prices))
        lines += ["", "## B9-Vorwärtsmessung (Zahlen-Reaktion ≥ 2 ATR, nur Messung, Urteil nach 40 Fällen)", "",
                  f"Fälle {b['faelle']} · abgeschlossen {b['abgeschlossen']}"
                  + (f" · Ø netto {b['avg_netto']:+.2%} · Treffer {b['treffer']:.0%} · Ø über SPY {b['avg_ueber_spy']:+.2%}" if b.get("abgeschlossen") else "")]
    except Exception as ex:
        lines += ["", f"B9-Vorwärtsmessung: Fehler {ex}"]
    txt = "\n".join(lines)
    print(txt)
    if a.out:
        Path(a.out).write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
