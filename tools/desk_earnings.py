"""Earnings-Vorlage für die Abendanalyse (seit 10.12.2026, Verbesserungsliste 10.12. Punkt 5).

Für jeden Universumswert mit einer Ergebnis-Meldung (SEC 8-K 2.02 oder 6-K) in den letzten Tagen eine Arbeitsvorlage:
Kennzahlen aus der gelesenen Pressemitteilung (`data/desk/pressemitteilungen.csv`, Textmuster – an der Quelle prüfen),
Kursreaktion in ATR (sobald Kurse des Reaktionstags vorliegen), Trend, Basisrate gegen Break-even (Radar-Vorschlag) und der
Watchlist-Bezug. Nur Information für das Team – keine Idee, keine Regel. Die Analyse selbst (FP&A-Raster, Red Team,
Freigabe) bleibt Aufgabe der Sitzung.

    python -m tools.desk_earnings            # Meldungen der letzten 3 Tage
    python -m tools.desk_earnings --tage 5
"""
from __future__ import annotations

import argparse
from pathlib import Path

import re

import numpy as np
import pandas as pd

from tools import desk_eval as E
from tools import desk_quant as Q

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"


def events(tage: int = 3, today=None, path: Path = DATA / "earnings_8k.csv",
           universe: Path = ROOT / "desk" / "universe.csv") -> pd.DataFrame:
    """Ergebnis-Meldungen der letzten `tage` Kalendertage (nur Universumswerte), neueste zuerst."""
    if not path.exists():
        return pd.DataFrame(columns=["ticker", "accepted_utc", "form", "url"])
    ev = pd.read_csv(path)
    ev = ev[ev["form"].isin(["8-K", "6-K"])].copy()
    uni = set(pd.read_csv(universe)["ticker"]) if universe.exists() else set(ev["ticker"])
    t = pd.to_datetime(ev["accepted_utc"], utc=True, format="mixed").dt.tz_localize(None)
    today = pd.Timestamp(today) if today is not None else pd.Timestamp.now(tz="UTC").tz_localize(None)
    ev = ev[(t >= today - pd.Timedelta(days=tage)) & (t <= today + pd.Timedelta(days=1)) & ev["ticker"].isin(uni)]
    return ev.sort_values("accepted_utc", ascending=False).drop_duplicates("ticker")


def card(tk: str, ev: pd.Series, prices: Path = DATA / "prices", releases: Path = DATA / "pressemitteilungen.csv",
         watchlist: Path = ROOT / "desk" / "watchlist.md") -> dict:
    """Vorlage für einen Wert: Pressemitteilung, Reaktion in ATR, Trend, Basisrate/Break-even, Watchlist-Bezug."""
    out = {"ticker": tk, "meldung_utc": ev["accepted_utc"], "url": ev["url"]}
    if releases.exists():
        pm = pd.read_csv(releases)
        r = pm[pm["url"] == ev["url"]]
        if len(r):
            r = r.iloc[-1]
            out.update({k: (None if pd.isna(r[k]) else r[k]) for k in ("umsatz_yoy", "eps", "eps_vorjahr", "prognose")})
            out["ex99_url"] = r.get("ex99_url")
    out.update(_konsens(tk, ev["accepted_utc"]))
    px = E.load_prices(prices / f"{tk}.csv")
    if px is None or len(px) < 30:
        out["hinweis"] = "keine ausreichenden Kurse"
        return out
    a = float(Q.atr(px.reset_index(drop=True)).iloc[-1])
    out["atr_pct"] = a / float(px["close"].iloc[-1])
    dates = px["date"].tolist()
    i = Q.reaction_day(ev["accepted_utc"], dates)
    if i is not None and i >= 1:
        c, o = px["close"].to_numpy(float), px["open"].to_numpy(float)
        out.update({"reaktionstag": str(dates[i]), "luecke": o[i] / c[i - 1] - 1, "tag0": c[i] / c[i - 1] - 1,
                    "tag0_atr": (c[i] - c[i - 1]) / a})
    else:
        out["reaktionstag"] = None       # Reaktionstag noch ohne Kurse (z. B. Meldung nach Schluss, Abendanalyse)
    f = Q.features(px)
    out.update({"schluss": f["schluss"], "datum": f["datum"],
                "ueber_sma50": bool(f["schluss"] > f["sma50"]) if np.isfinite(f["sma50"]) else None,
                "ueber_sma200": bool(f["schluss"] > f["sma200"]) if np.isfinite(f["sma200"]) else None})
    lv = Q.suggest_levels(px)
    out.update({k: lv.get(k) for k in ("stop_pct", "target_pct", "p_basis", "breakeven_p")})
    if watchlist.exists():
        aktiv = watchlist.read_text(encoding="utf-8").split("## Archiv")[0]       # archivierte Einträge zählen nicht
        out["watchlist"] = any(l.startswith(f"| **{tk}**") for l in aktiv.splitlines())
    return out


def _konsens(tk: str, accepted_utc: str, termine: Path = DATA / "termine.csv", fh: Path = DATA / "finnhub" / "ueberraschungen.csv") -> dict:
    """Konsens zum Termin (Finnhub/AV in termine.csv, ±3 Tage um die Meldung) und – falls Finnhub schon nachgezogen hat – Ist und
    Überraschung des passenden Quartals (Periode ±45 Tage um die Meldung). Sekundärquelle (seit 12.12.2026)."""
    out: dict = {}
    d = pd.Timestamp(accepted_utc).tz_convert(None) if pd.Timestamp(accepted_utc).tzinfo else pd.Timestamp(accepted_utc)
    if termine.exists():
        t = pd.read_csv(termine)
        t = t[(t["ticker"] == tk) & (pd.to_datetime(t["datum"]).sub(d.normalize()).dt.days.abs() <= 3)]
        if len(t):
            r = t.iloc[-1]
            if pd.notna(r["eps_konsens"]):
                out["konsens_eps"] = float(r["eps_konsens"])
            m = re.search(r"Umsatz-Konsens ([\d.]+) Mrd", str(r["quelle"]))
            if m:
                out["konsens_umsatz_mrd"] = float(m.group(1))
            out["konsens_quelle"] = str(r["quelle"]).split(",")[0]
    if fh.exists():
        f = pd.read_csv(fh)
        # Finnhub benennt Quartale nach Kalenderquartal (ORCL Q1 GJ27 gemeldet 10.09. = Periode 30.09.) → Periode ±45 Tage um die Meldung
        f = f[(f["ticker"] == tk) & ((pd.to_datetime(f["period"]) - d).dt.days.abs() <= 45)]
        if len(f) and pd.notna(f.iloc[-1]["actual"]):
            r = f.sort_values("period").iloc[-1]
            out.update(fh_ist=float(r["actual"]), fh_schaetzung=float(r["estimate"]), fh_ueberraschung_pct=float(r["surprisePercent"]))
    return out


def _pct(x, d=1):
    return "–" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{d}%}"


def markdown(cards: list[dict]) -> str:
    if not cards:
        return "_Keine Ergebnis-Meldungen von Universumswerten im Zeitraum._"
    lines = ["| Wert | Meldung (UTC) | Umsatz J/J | EPS (Vorjahr) | EPS Ist / Konsens (Finnhub) | Prognose | Reaktion | Trend 50T/200T | Basisrate / Break-even | Watchlist |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for c in cards:
        rk = ("noch keine Kurse" if not c.get("reaktionstag") else
              f"{c['reaktionstag']}: Lücke {_pct(c['luecke'])}, Tag {_pct(c['tag0'])} = {c['tag0_atr']:+.1f} ATR")
        tr = "/".join("–" if c.get(k) is None else ("über" if c[k] else "unter") for k in ("ueber_sma50", "ueber_sma200"))
        u = c.get("umsatz_yoy")
        eps = "–" if c.get("eps") is None else f"{c['eps']} ({c.get('eps_vorjahr') if c.get('eps_vorjahr') is not None else '–'})"
        br = ("–" if c.get("p_basis") is None else f"{c['p_basis']:.3f} / {c['breakeven_p']:.3f}")
        ko = (f"{c['fh_ist']:.2f} / {c['fh_schaetzung']:.2f} ({c['fh_ueberraschung_pct']:+.1f} %)" if c.get("fh_ist") is not None else
              (f"– / {c['konsens_eps']:.2f}" + (f", Umsatz {c['konsens_umsatz_mrd']:.2f} Mrd." if c.get("konsens_umsatz_mrd") else "")) if c.get("konsens_eps") is not None else "–")
        lines.append(f"| {c['ticker']} | {str(c['meldung_utc'])[:16]} | {'–' if u is None else f'{u:+.1f} %'} | {eps} | {ko} | "
                     f"{c.get('prognose') or '–'} | {rk} | {tr} | {br} | {'ja' if c.get('watchlist') else 'nein'} |")
    lines.append("")
    lines.append("Quelle: SEC 8-K/6-K (Links in `data/desk/earnings_8k.csv`), Textmuster-Auslesung → Kennzahlen an der Primärquelle prüfen; "
                 "Kurse Yahoo; Basisrate/Break-even = Radar-Vorschlag (2 ATR / 1,67×, 20 Tage). Keine Idee, nur Vorlage.")
    return "\n".join(lines)


def report(tage: int = 3, today=None) -> str:
    ev = events(tage, today)
    return markdown([card(r["ticker"], r) for _, r in ev.iterrows()])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tage", type=int, default=3)
    a = ap.parse_args(argv)
    print(report(a.tage))


if __name__ == "__main__":
    main()
