"""B9-Vorwärtsmessung (Nutzer-Zustimmung 12.12.2026, QUESTIONS): Drift nach starker positiver Zahlen-Reaktion.

Gleiche Signalregel wie der historische Test B9 (`tools/desk_pead_test.ereignisse`, PREREG-Nachtrag 12.12.2026):
SEC 8-K mit Item 2.02 eines aktiven US-Universumswerts → Reaktionstag i (`desk_quant.reaction_day`); Signal, wenn die
Überrendite gegen SPY am Tag i ≥ 2 × ATR(14)-Anteil vom Vortag ist. Einstieg Eröffnung i+1, 20 Handelstage.

Nur Messung – keine Desk-Idee, keine Regel, Annahme-Regel unverändert:
- Ist Tag i der letzte vorliegende Kurstag (Einstieg i+1 liegt noch in der Zukunft), hängt `eintragen()` **einen**
  Schatteneintrag `X-…` an `desk/shadow.csv` an (Stop/Ziel aus `suggest_levels`, Kategorie earnings, Überzeugung 1) und
  protokolliert das Signal in `data/desk/b9_signale.csv` (nur anhängen).
- Liegt i+1 schon in der Vergangenheit (Lauf ausgefallen, Kurse fehlten), wird das Signal als „verpasst“ protokolliert –
  nie nachträglich eingetragen.
- `auswertung()` rechnet die reine B9-Regel (Eröffnung i+1 bis Schluss i+20, ohne Stop/Ziel, 0,4 % Kosten) gegen SPY;
  Urteil nach 40 Fällen mit den PREREG-Kriterien (QUESTIONS 12.12.).

    python -m tools.desk_b9            # Signale prüfen (ohne Eintrag) und Auswertung zeigen
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd

from tools import desk_eval as E
from tools import desk_quant as Q

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "desk"
PRICES = DATA / "prices"
EV = DATA / "earnings_8k.csv"
LOG = DATA / "b9_signale.csv"
SHADOW = ROOT / "desk" / "shadow.csv"
UNI = ROOT / "desk" / "universe.csv"
K = 2.0
HOLD = 20
START = "2026-12-12"   # Messung gilt für Reaktionstage ab der Nutzer-Zustimmung (früher: nur historischer Test)
LOG_COLS = ["erkannt_utc", "ticker", "meldung_utc", "reaktionstag", "ar", "atr_anteil", "schwelle", "status", "shadow_id", "url"]


def _load(p: Path) -> pd.DataFrame | None:
    """Kursdatei mit Datumsindex (wie desk_backtest.load, aber aus data/desk/prices)."""
    d = E.load_prices(p)
    if d is None or not len(d):
        return None
    d = d.assign(date=pd.to_datetime(d["date"])).set_index("date").sort_index()
    return d[(d["close"] > 0) & (d["open"] > 0)]


def _us_aktiv(uni: Path = UNI) -> set:
    u = pd.read_csv(uni)
    return set(u[(u["markt"] == "US") & (u["status"] == "aktiv")]["ticker"])


def signale(tage: int = 10, ev_path: Path = EV, prices: Path = PRICES, uni: Path = UNI, start: str = START) -> list[dict]:
    """Alle B9-Signale mit Reaktionstag in den letzten `tage` Kurstagen von SPY. `offen` = Einstieg i+1 noch nicht da."""
    if not ev_path.exists():
        return []
    spy = _load(prices / "SPY.csv")
    if spy is None or len(spy) < 30:
        return []
    sret = spy["close"].pct_change()
    grenze = spy.index[-tage] if len(spy) > tage else spy.index[0]
    ev = pd.read_csv(ev_path)
    ev = ev[(ev["form"] == "8-K") & ev["items"].astype(str).str.contains("2.02") & ev["ticker"].isin(_us_aktiv(uni))]
    ev = ev[pd.to_datetime(ev["accepted_utc"], utc=True) >= pd.Timestamp(grenze).tz_localize("UTC") - pd.Timedelta(days=4)]
    out = []
    for r in ev.itertuples():
        px = _load(prices / f"{r.ticker}.csv")
        if px is None or len(px) < 30:
            continue
        dates = [d.date() for d in px.index]
        i = Q.reaction_day(r.accepted_utc, dates)
        if i is None or i < 20:
            continue
        d = px.index[i]
        if d < grenze or d < pd.Timestamp(start) or d not in sret.index or not np.isfinite(sret.loc[d]):
            continue
        a = Q.atr(px.reset_index()).iloc[i - 1]
        c = px["close"].to_numpy(float)
        sig = float(a / c[i - 1])
        ar = float(c[i] / c[i - 1] - 1 - sret.loc[d])
        if not np.isfinite(sig) or ar < K * sig:
            continue
        out.append({"ticker": r.ticker, "meldung_utc": r.accepted_utc, "reaktionstag": str(d.date()), "ar": round(ar, 4),
                    "atr_anteil": round(sig, 4), "schwelle": round(K * sig, 4), "offen": i == len(px) - 1, "url": r.url,
                    "levels": Q.suggest_levels(px.iloc[: i + 1].reset_index())})
    return out


def _gesehen(log: Path = LOG) -> set:
    if not log.exists():
        return set()
    g = pd.read_csv(log)
    return set(zip(g["ticker"], g["reaktionstag"]))


def _next_id(shadow: Path, now: pd.Timestamp) -> str:
    day = now.tz_convert("Europe/Berlin").strftime("%Y%m%d")
    ids = pd.read_csv(shadow)["id"].tolist() if shadow.exists() else []
    n = max([int(x.split("-")[-1]) for x in ids if x.startswith(f"X-{day}-")] or [0]) + 1
    return f"X-{day}-{n}"


def _append(path: Path, row: dict, cols: list[str]) -> None:
    new = not path.exists() or not path.stat().st_size
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in cols})


def eintragen(now: pd.Timestamp | None = None, shadow: Path = SHADOW, log: Path = LOG, uni: Path = UNI, **kw) -> dict:
    """Neue Signale protokollieren; offene (Einstieg noch möglich) als Schatteneintrag anhängen. Gibt eine Übersicht zurück."""
    now = now or pd.Timestamp.now(tz="UTC")
    names = pd.read_csv(uni).set_index("ticker")["name"].to_dict()
    seen = _gesehen(log)
    res = {"neu_eingetragen": [], "verpasst": [], "schon_bekannt": 0}
    for s in signale(uni=uni, **kw):
        if (s["ticker"], s["reaktionstag"]) in seen:
            res["schon_bekannt"] += 1
            continue
        row = {"erkannt_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), **{k: s[k] for k in ("ticker", "meldung_utc", "reaktionstag",
               "ar", "atr_anteil", "schwelle", "url")}}
        lv = s["levels"]
        if s["offen"] and lv:
            sid = _next_id(shadow, now)
            _append(shadow, {"id": sid, "published_utc": row["erkannt_utc"], "ticker": s["ticker"], "name": names.get(s["ticker"], s["ticker"]),
                             "direction": "long", "stop_pct": lv["stop_pct"], "target_pct": lv["target_pct"], "max_days": HOLD,
                             "conviction": 1, "category": "earnings",
                             "thesis": f"B9-Vorwaertsmessung (nur Messung, keine Idee): Zahlen-Reaktion {s['reaktionstag']} "
                                       f"{s['ar']:+.1%} ueber SPY >= 2 x ATR ({s['schwelle']:.1%}); Einstieg naechste Eroeffnung, 20 HT",
                             "sources": f"SEC 8-K 2.02 {s['url']}; Yahoo-Kurse; tools/desk_b9.py"},
                    ["id", "published_utc", "ticker", "name", "direction", "stop_pct", "target_pct", "max_days", "conviction",
                     "category", "thesis", "sources"])
            row.update(status="eingetragen", shadow_id=sid)
            res["neu_eingetragen"].append(f"{sid} {s['ticker']} AR {s['ar']:+.1%}")
        else:
            row.update(status="verpasst" if lv else "keine Stufen")
            res["verpasst"].append(f"{s['ticker']} {s['reaktionstag']} AR {s['ar']:+.1%}")
        _append(log, row, LOG_COLS)
        seen.add((s["ticker"], s["reaktionstag"]))
    return res


def auswertung(log: Path = LOG, prices: Path = PRICES) -> dict:
    """Reine B9-Regel für eingetragene Signale: Eröffnung i+1 → Schluss i+20, netto 0,4 %, gegen SPY gleicher Zeitraum."""
    if not log.exists():
        return {"faelle": 0, "abgeschlossen": 0}
    g = pd.read_csv(log)
    g = g[g["status"] == "eingetragen"]
    spy = _load(prices / "SPY.csv")
    fert, offen = [], 0
    for r in g.itertuples():
        px = _load(prices / f"{r.ticker}.csv")
        if px is None:
            offen += 1
            continue
        i = int(np.searchsorted(px.index, pd.Timestamp(r.reaktionstag)))
        if i + HOLD >= len(px):
            offen += 1
            continue
        e, x = px.index[i + 1], px.index[i + HOLD]
        ret = float(px["close"].iloc[i + HOLD] / px["open"].iloc[i + 1] - 1 - E.COST)
        sr = float(spy.loc[x, "close"] / spy.loc[e, "open"] - 1) if spy is not None and e in spy.index and x in spy.index else np.nan
        fert.append({"ticker": r.ticker, "einstieg": str(e.date()), "ausstieg": str(x.date()), "netto": ret, "ueber_spy": ret - sr})
    out = {"faelle": len(g), "abgeschlossen": len(fert), "laufend": offen, "urteil_ab": 40}
    if fert:
        n = np.array([f["netto"] for f in fert])
        u = np.array([f["ueber_spy"] for f in fert])
        out.update(avg_netto=float(n.mean()), treffer=float((n > 0).mean()), avg_ueber_spy=float(np.nanmean(u)))
    return out


if __name__ == "__main__":
    print(json.dumps({"signale": [{k: v for k, v in s.items() if k != "levels"} for s in signale()],
                      "auswertung": auswertung()}, indent=1, default=str))
